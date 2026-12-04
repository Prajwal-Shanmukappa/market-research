// routes/market.js
// /api/market/* routes — serve dashboard, forecast, competitor and alert data

const express = require('express');
const router  = express.Router();
const {
  getKPIs,
  getSentiment,
  getForecasts,
  getCompetitors,
  getAlerts,
  getSnapshots
} = require('../controllers/marketController');

router.get('/kpis',        getKPIs);
router.get('/sentiment',   getSentiment);
router.get('/forecasts',   getForecasts);
router.get('/competitors', getCompetitors);
router.get('/alerts',      getAlerts);
router.get('/snapshots',   getSnapshots);

module.exports = router;
