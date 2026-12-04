// middleware/errorHandler.js
// Global error handler — catches anything thrown in route handlers

function errorHandler(err, req, res, next) {
  console.error('[errorHandler]', err.stack || err.message);
  const status  = err.status || 500;
  const message = err.message || 'Internal Server Error';
  res.status(status).json({ error: message });
}

module.exports = errorHandler;
