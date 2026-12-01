import express from 'express';
import helmet from 'helmet';
import cookieParser from 'cookie-parser';
import multer from 'multer';
import crypto from 'node:crypto';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import { RingStore } from './store.js';

const __dirname = path.dirname(fileURLToPath(import.meta.url));

export function createApp({ dataDir, uploadDir, store, adminPassword, sessionSecret } = {}) {
  const resolvedDataDir = dataDir || process.env.DATA_DIR || path.join(process.cwd(), 'data');
  const resolvedUploadDir = uploadDir || process.env.UPLOAD_DIR || path.join(resolvedDataDir, 'uploads');
  fs.mkdirSync(resolvedUploadDir, { recursive: true });
  const db = store || new RingStore(resolvedDataDir);
  const password = adminPassword || process.env.RING_ADMIN_PASSWORD || 'ring-admin';
  const secret = sessionSecret || process.env.RING_SESSION_SECRET || 'development-only-change-me';

  const app = express();
  app.disable('x-powered-by');
  app.use(helmet({ contentSecurityPolicy: false }));
  app.use(express.json({ limit: '1mb' }));
  app.use(cookieParser());
  app.use(express.static(path.join(__dirname, '..', 'public')));

  const sessions = new Map();

  function sign(value) {
    return crypto.createHmac('sha256', secret).update(value).digest('hex');
  }

  function sessionFor(req) {
    const token = req.cookies?.ring_session;
    if (!token) return null;
    const [id, signature] = token.split('.');
    if (!id || !signature || sign(id) !== signature) return null;
    return sessions.get(id) || null;
  }

  function requireRole(...roles) {
    return (req, res, next) => {
      const session = sessionFor(req);
      if (!session) return res.status(401).json({ error: 'Authentication required' });
      if (!roles.includes(session.role)) return res.status(403).json({ error: 'Insufficient permissions' });
      req.auth = session;
      next();
    };
  }

  function mutate(req, res, next) {
    if (req.method !== 'GET' && req.method !== 'HEAD') {
      const origin = req.get('origin');
      if (origin) {
        const host = `${req.protocol}://${req.get('host')}`;
        if (origin !== host) return res.status(403).json({ error: 'Cross-origin request rejected' });
      }
    }
    next();
  }

  app.use(mutate);

  app.get('/api/health', (_req, res) => {
    res.json({ status: 'ok', dataDir: resolvedDataDir, time: new Date().toISOString() });
  });

  app.get('/api/session', (req, res) => {
    res.json({ authenticated: Boolean(sessionFor(req)), session: sessionFor(req) || null });
  });

  app.post('/api/auth/login', (req, res) => {
    const supplied = Buffer.from(String(req.body?.password || ''));
    const expected = Buffer.from(password);
    const ok = supplied.length === expected.length && crypto.timingSafeEqual(supplied, expected);
    if (!ok) return res.status(401).json({ error: 'Invalid credentials' });
    const id = crypto.randomUUID();
    const token = `${id}.${sign(id)}`;
    sessions.set(id, { id, role: 'admin', name: 'Human Organizer', subjectType: 'human' });
    res.cookie('ring_session', token, { httpOnly: true, sameSite: 'strict', secure: process.env.NODE_ENV === 'production', maxAge: 86400000 });
    res.json({ authenticated: true, role: 'admin' });
  });

  app.post('/api/auth/logout', (req, res) => {
    const session = sessionFor(req);
    if (session) sessions.delete(session.id);
    res.clearCookie('ring_session');
    res.json({ authenticated: false });
  });

  app.get('/api/participants', (_req, res) => res.json(db.list('participants')));
  app.post('/api/participants/register', (req, res, next) => {
    try {
      const participant = db.registerParticipant(req.body || {});
      app.locals.broadcast({ type: 'participant.registered', participant });
      res.status(201).json(participant);
    } catch (error) { next(error); }
  });
  app.patch('/api/participants/:id/status', requireRole('admin'), (req, res, next) => {
    try {
      const participant = db.updateParticipantStatus(req.params.id, req.body, req.auth);
      if (!participant) return res.status(404).json({ error: 'Participant not found' });
      app.locals.broadcast({ type: 'participant.status_updated', participant });
      res.json(participant);
    } catch (error) { next(error); }
  });

  app.get('/api/rooms', (_req, res) => res.json(db.list('rooms')));
  app.post('/api/rooms', requireRole('admin'), (req, res, next) => {
    try {
      const room = db.createRoom(req.body, req.auth);
      app.locals.broadcast({ type: 'room.created', room });
      res.status(201).json(room);
    } catch (error) { next(error); }
  });

  app.get('/api/messages', (req, res) => res.json(db.messages(req.query.roomId, req.query.conversationId)));
  app.post('/api/messages', (req, res, next) => {
    try {
      const message = db.createMessage(req.body);
      app.locals.broadcast({ type: 'message.created', message });
      res.status(201).json(message);
    } catch (error) { next(error); }
  });

  app.get('/api/conversations', (req, res) => res.json(db.listConversations(req.query.participantId)));
  app.post('/api/conversations', (req, res, next) => {
    try { res.status(201).json(db.createConversation(req.body)); } catch (error) { next(error); }
  });

  app.get('/api/notifications', (req, res) => res.json(db.notifications(req.query.participantId)));

  const blockedExtensions = new Set(['.exe', '.dll', '.bat', '.cmd', '.ps1', '.sh', '.php', '.js', '.vbs', '.scr']);
  const upload = multer({
    dest: resolvedUploadDir,
    limits: { fileSize: 25 * 1024 * 1024, files: 1 },
    fileFilter(_req, file, cb) {
      const ext = path.extname(file.originalname).toLowerCase();
      if (blockedExtensions.has(ext) || /[\\/\0]/.test(file.originalname)) return cb(new Error('Upload type or filename is not allowed'));
      cb(null, true);
    }
  });

  app.get('/api/assets', (_req, res) => res.json(db.list('assets')));
  app.post('/api/assets', upload.single('file'), (req, res, next) => {
    try {
      if (!req.file) throw new Error('A file is required');
      const asset = db.createAsset({ ...req.body, file: req.file }, req.file);
      app.locals.broadcast({ type: 'asset.submitted', asset });
      res.status(201).json(asset);
    } catch (error) { next(error); }
  });
  app.get('/api/assets/:id/download', (req, res) => {
    const asset = db.get('assets', req.params.id);
    if (!asset) return res.status(404).json({ error: 'Asset not found' });
    res.download(path.join(resolvedUploadDir, asset.storedName), asset.originalName);
  });

  app.get('/api/competitions', (_req, res) => res.json(db.list('competitions')));
  app.post('/api/competitions', requireRole('admin'), (req, res, next) => {
    try {
      const competition = db.createCompetition(req.body, req.auth);
      app.locals.broadcast({ type: 'competition.created', competition });
      res.status(201).json(competition);
    } catch (error) { next(error); }
  });
  app.post('/api/competitions/:id/submissions', (req, res, next) => {
    try { res.status(201).json(db.createCompetitionSubmission(req.params.id, req.body)); } catch (error) { next(error); }
  });

  app.get('/api/adapters', (_req, res) => res.json(db.list('adapters')));
  app.post('/api/adapters', requireRole('admin'), (req, res, next) => {
    try { res.status(201).json(db.upsertAdapter(req.body)); } catch (error) { next(error); }
  });

  app.get('/api/admin/audit', requireRole('admin'), (_req, res) => res.json(db.list('audit').slice().reverse()));

  app.use('/api', (_req, res) => res.status(404).json({ error: 'API route not found' }));
  app.use((error, _req, res, _next) => {
    const status = error.statusCode || (error instanceof multer.MulterError ? 400 : 500);
    res.status(status).json({ error: error.message || 'Unexpected server error' });
  });

  app.locals.store = db;
  app.locals.broadcast = app.locals.broadcast || (() => {});
  return app;
}
