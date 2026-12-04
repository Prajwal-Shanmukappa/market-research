// config/gemini.js
// Centralised Gemini API configuration loaded from .env

const GEMINI_API_KEY = process.env.GEMINI_API_KEY;
const GEMINI_MODEL   = process.env.GEMINI_MODEL || 'gemini-2.0-flash-lite';
const GEMINI_API_URL = `https://generativelanguage.googleapis.com/v1beta/models/${GEMINI_MODEL}:generateContent?key=${GEMINI_API_KEY}`;

const SYSTEM_PROMPT =
  'You are an Intelligent Market Research Assistant. ' +
  'Analyze market trends, competitor activity, customer sentiment, and demand forecasts. ' +
  'Be concise, data-driven, and professional. Format responses clearly.';

module.exports = { GEMINI_API_KEY, GEMINI_MODEL, GEMINI_API_URL, SYSTEM_PROMPT };
