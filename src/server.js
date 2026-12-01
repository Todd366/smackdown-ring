import http from 'node:http';
import { WebSocketServer, WebSocket } from 'ws';
import { createApp } from './app.js';

const port = Number(process.env.PORT || 3000);
const app = createApp();
const server = http.createServer(app);
const wss = new WebSocketServer({ server, path: '/ws' });

wss.on('connection', socket => {
  socket.send(JSON.stringify({ type:'connected', message:'Smackdown Ring live connection established.' }));
  socket.on('message', raw => {
    try {
      const data = JSON.parse(raw.toString());
      if (data.type === 'ping') socket.send(JSON.stringify({type:'pong'}));
    } catch { socket.send(JSON.stringify({type:'error',message:'Invalid WebSocket message'})); }
  });
});

app.locals.broadcast = event => {
  const payload = JSON.stringify(event);
  for (const client of wss.clients) if (client.readyState === WebSocket.OPEN) client.send(payload);
};

server.listen(port, '0.0.0.0', () => {
  console.log(`Smackdown Ring listening on http://localhost:${port}`);
});
