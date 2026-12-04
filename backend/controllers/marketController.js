// controllers/marketController.js
// Returns static market data used by the dashboard, forecasts, and snapshots tabs

/**
 * GET /api/market/kpis
 * Returns the 4 KPI tiles shown on the dashboard
 */
function getKPIs(req, res) {
  res.json([
    { label: 'Market Sentiment Score', value: '78', unit: '/100', change: '+4.2 pts this week', direction: 'up' },
    { label: 'Sources Monitored',      value: '342', unit: '',     change: '+18 added today',   direction: 'up' },
    { label: 'Competitor Signals',     value: '27',  unit: '',     change: '3 high-priority',   direction: 'down' },
    { label: 'Demand Forecast',        value: '+14', unit: '%',    change: 'Q1 2027 projection', direction: 'up'  }
  ]);
}

/**
 * GET /api/market/sentiment
 * Returns NLP sentiment breakdown
 */
function getSentiment(req, res) {
  res.json({
    score: 78,
    breakdown: [
      { label: 'Positive', value: 63, color: '#42be65' },
      { label: 'Neutral',  value: 22, color: '#f1c21b' },
      { label: 'Negative', value: 15, color: '#fa4d56' }
    ],
    keywords: ['AI adoption', 'Mobile-first', 'Cloud shift', 'Automation', 'Cost pressure']
  });
}

/**
 * GET /api/market/forecasts
 * Returns demand forecast data for all segments
 */
function getForecasts(req, res) {
  res.json({
    confidence: '±3.5% at 90%',
    model: 'IBM Granite Predictive',
    quarterly: [
      { quarter: 'Q1 2027', growth: '+14%', note: 'Overall market growth' },
      { quarter: 'Q2 2027', growth: '+17%', note: 'SMB expansion peak'    },
      { quarter: 'Q3 2027', growth: '+19%', note: 'AI platform maturity'  },
      { quarter: 'Q4 2027', growth: '+22%', note: 'Year-end acceleration' }
    ],
    segments: [
      { label: 'AI/ML Tools',    growth: 28, color: '#0f62fe' },
      { label: 'Security',       growth: 20, color: '#42be65' },
      { label: 'SaaS Platforms', growth: 18, color: '#be95ff' },
      { label: 'Analytics',      growth: 15, color: '#f1c21b' },
      { label: 'Cloud Infra',    growth: 12, color: '#ff7eb6' },
      { label: 'IoT',            growth:  9, color: '#8b9bb4' }
    ]
  });
}

/**
 * GET /api/market/competitors
 * Returns competitor intelligence data
 */
function getCompetitors(req, res) {
  res.json([
    { name: 'Competitor A', segment: 'Enterprise SaaS', category: 'AI/ML',    innovation: 85, pricing: 70, sentiment: 72, threat: 'High',   lastSignal: '2h ago'  },
    { name: 'Competitor B', segment: 'Mid-Market',      category: 'Cloud',    innovation: 62, pricing: 88, sentiment: 58, threat: 'Medium', lastSignal: '1d ago'  },
    { name: 'Competitor C', segment: 'SMB Focus',       category: 'Analytics',innovation: 55, pricing: 92, sentiment: 81, threat: 'Medium', lastSignal: '3d ago'  },
    { name: 'Competitor D', segment: 'Enterprise',      category: 'Platform', innovation: 78, pricing: 45, sentiment: 64, threat: 'Low',    lastSignal: '1w ago'  }
  ]);
}

/**
 * GET /api/market/alerts
 * Returns active predictive alerts
 */
function getAlerts(req, res) {
  res.json([
    { type: 'danger',  title: 'Competitor A – Aggressive Pricing Move',      detail: 'Slashed enterprise tier by 23%. Social buzz +310% in 48h. Estimated churn risk: 8–12% of price-sensitive accounts.', time: '2 hours ago',  sources: 'TechCrunch, Twitter, G2 Reviews' },
    { type: 'warning', title: 'Rising Demand – AI Automation Segment',       detail: 'Search volume for "AI workflow automation" up 44% week-over-week. 3 major analyst reports flagged as top 2027 growth area.',   time: '5 hours ago',  sources: 'Google Trends, Gartner, Forrester' },
    { type: 'info',    title: 'New Industry Report – McKinsey Q4 2026',      detail: '94-page market report on enterprise SaaS. Key finding: mid-market grows 2.3× faster than enterprise.',                           time: '1 day ago',    sources: 'McKinsey.com' },
    { type: 'success', title: 'Positive Sentiment Spike – Your Brand',       detail: 'Brand sentiment jumped to 78/100 (+4.2 pts). Drivers: improved support response time and new integration features.',              time: '2 days ago',   sources: 'Reddit, Trustpilot, LinkedIn' },
    { type: 'warning', title: 'Market Saturation Signal – Cloud Storage',    detail: 'Cloud storage showing saturation patterns. Forecast model predicts margin compression 6–9% by Q2 2027.',                           time: '3 days ago',   sources: 'IDC, AWS pricing data' }
  ]);
}

/**
 * GET /api/market/snapshots
 * Returns historical market snapshot cards
 */
function getSnapshots(req, res) {
  res.json([
    { period: 'Dec 2026 – Week 1', title: 'AI Automation Surge',      summary: 'Enterprise AI adoption reached 61%. Demand for workflow automation tools up 44% week-over-week.',           tags: ['+44% WoW', 'AI/ML']     },
    { period: 'Nov 2026 – Week 4', title: 'Competitor Pricing Shift', summary: 'Competitor A slashed enterprise tier by 23%. Social buzz spiked 310% in 48 hrs.',                           tags: ['High Risk', 'Pricing']   },
    { period: 'Nov 2026 – Week 2', title: 'Mid-Market Opportunity',   summary: 'SMB segment identified as $4.2B whitespace. Mid-market grows 2.3× faster than enterprise.',                 tags: ['Opportunity', 'SMB']     },
    { period: 'Oct 2026 – Week 3', title: 'Sentiment Recovery',       summary: 'Brand sentiment jumped from 73 to 78/100 (+4.2 pts) driven by improved support SLA and new integrations.',  tags: ['+4.2 pts', 'Sentiment']  },
    { period: 'Oct 2026 – Week 1', title: 'Cloud Saturation Signal',  summary: 'Cloud storage showing saturation patterns. IDC forecast: margin compression of 6–9% by Q2 2027.',           tags: ['Watch', 'Cloud']         },
    { period: 'Sep 2026 – Week 4', title: 'Security Budget Surge',    summary: 'Cybersecurity allocations up 31% YoY. Regulatory compliance driving 68% of enterprise security decisions.',  tags: ['+31% YoY', 'Security']   }
  ]);
}

module.exports = { getKPIs, getSentiment, getForecasts, getCompetitors, getAlerts, getSnapshots };
