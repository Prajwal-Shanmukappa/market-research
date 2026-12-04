// controllers/chatController.js
// Handles all AI chat interactions via the Gemini API

const { GEMINI_API_URL, SYSTEM_PROMPT } = require('../config/gemini');

/**
 * POST /api/chat
 * Body: { message: string }
 * Returns: { reply: string }
 */
async function chat(req, res) {
  const { message } = req.body;

  if (!message || typeof message !== 'string' || message.trim() === '') {
    return res.status(400).json({ error: 'message is required and must be a non-empty string.' });
  }

  try {
    const { default: fetch } = await import('node-fetch');

    const response = await fetch(GEMINI_API_URL, {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({
        system_instruction: { parts: [{ text: SYSTEM_PROMPT }] },
        contents: [{ role: 'user', parts: [{ text: message.trim() }] }]
      })
    });

    if (!response.ok) {
      const errBody = await response.json().catch(() => ({}));
      const errMsg  = errBody?.error?.message || `Gemini API error: HTTP ${response.status}`;
      console.error('[chatController] Gemini error:', errMsg);
      return res.status(502).json({ error: errMsg });
    }

    const data  = await response.json();
    const reply = data?.candidates?.[0]?.content?.parts?.[0]?.text || 'No response received.';

    return res.json({ reply });

  } catch (err) {
    console.error('[chatController] Unexpected error:', err.message);
    return res.status(500).json({ error: 'Internal server error. Please try again.' });
  }
}

module.exports = { chat };
