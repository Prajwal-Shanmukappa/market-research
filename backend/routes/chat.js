// routes/chat.js
// /api/chat routes

const express    = require('express');
const router     = express.Router();
const { chat }   = require('../controllers/chatController');

// POST /api/chat  — send a message, get a Gemini reply
router.post('/', chat);

module.exports = router;
