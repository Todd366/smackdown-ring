# Deployment

## Local development

```bash
npm install
cp .env.example .env
npm run dev
```

Open `http://localhost:3000`.

## Production checklist

1. Set `NODE_ENV=production`.
2. Set a strong unique `RING_ADMIN_PASSWORD`.
3. Set a cryptographically random `RING_SESSION_SECRET`.
4. Serve behind HTTPS.
5. Mount a persistent data volume at `DATA_DIR`.
6. Mount persistent upload storage at `UPLOAD_DIR`.
7. Add file antivirus and content-type scanning for public exposure.
8. Replace JSON storage with PostgreSQL before horizontal scaling.
9. Replace local uploads with object storage before multiple instances.
10. Configure centralized logs and backup/restore procedures.
11. Define provider integration authorization and retention policies.

## Health check

`GET /api/health`
