// server.js
// Entry point — Express server for the Market Research Assistant backend

require('dotenv').config();

const express       = require('express');
const cors          = require('cors');
const requestLogger = require('./middleware/requestLogger');
const errorHandler  = require('./middleware/errorHandler');
const chatRoutes    = require('./routes/chat');
const marketRoutes  = require('./routes/market');

const app  = express();
const PORT = process.env.PORT || 3001;

// ── Middleware ────────────────────────────────────────────────────────────────
app.use(cors({
  origin: process.env.FRONTEND_ORIGIN || '*',
  methods: ['GET', 'POST'],
  allowedHeaders: ['Content-Type']
}));
app.use(express.json());
app.use(requestLogger);

// ── Routes ────────────────────────────────────────────────────────────────────
app.use('/api/chat',   chatRoutes);
app.use('/api/market', marketRoutes);

// Health-check
app.get('/api/health', (req, res) => {
  res.json({
    status: 'ok',
    model: process.env.GEMINI_MODEL || 'gemini-2.0-flash-lite',
    timestamp: new Date().toISOString()
  });
});

// ── Error handler (must be last) ──────────────────────────────────────────────
app.use(errorHandler);

// ── Start ─────────────────────────────────────────────────────────────────────
app.listen(PORT, () => {
  console.log(`✅  Market Research API running at http://localhost:${PORT}`);
  console.log(`    Model : ${process.env.GEMINI_MODEL || 'gemini-2.0-flash-lite'}`);
  console.log(`    CORS  : ${process.env.FRONTEND_ORIGIN || '*'}`);
});
