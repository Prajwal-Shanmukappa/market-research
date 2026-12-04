# Intelligent Market Research Assistant

An AI-powered market research platform built with **Python Flask** + **Streamlit**, powered by **IBM watsonx.ai** (Granite 3.3).

## Features
- Live market sentiment tracking and KPI dashboard
- AI chat assistant (IBM Granite 3.3 via watsonx.ai REST API)
- Competitor intelligence with radar charts and threat scoring
- Demand forecasting with segment-level projections (Q1-Q4 2027)
- Predictive alerts for market signals and competitor moves
- Data source fusion (342 sources: news, social, analyst reports, reviews)
- Multimodal input (text, chart, voice, document)
- Streamlit rich UI + Flask HTML/JS frontend

## Tech Stack
| Layer | Technology |
|---|---|
| AI Model | IBM Granite 3.3 (ibm/granite-3-3-8b-instruct) |
| AI Platform | IBM watsonx.ai REST API |
| Backend | Python Flask 3.0 |
| Frontend | HTML/CSS/JS + Streamlit |
| Auth | IBM Cloud IAM token exchange |

## Quick Start

### 1. Install dependencies
```bash
cd market-research
pip install -r requirements.txt
```

### 2. Run Flask (HTML frontend + API)
```bash
python app.py
# Open http://localhost:5000
```

### 3. Run Streamlit UI
```bash
streamlit run streamlit_app.py
# Open http://localhost:8501
```

### 4. Run both together
```bash
python run.py both
```

## Configuration
Credentials are pre-configured in `app.py`. To override, set environment variables:
```
WATSONX_API_KEY=your_key
WATSONX_PROJECT_ID=your_project_id
WATSONX_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL=ibm/granite-3-3-8b-instruct
```

## Project Structure
```
market-research/
├── app.py               # Flask API backend (WatsonX-powered)
├── streamlit_app.py     # Streamlit rich UI
├── watsonx_client.py    # Reusable WatsonX REST client
├── run.py               # Unified launcher
├── requirements.txt     # Python dependencies
├── index.html           # Main HTML frontend
└── style.css            # Dark theme CSS
```

## IBM watsonx.ai Setup
If you see a WML instance error, associate Watson Machine Learning with your project:
1. Go to https://dataplatform.cloud.ibm.com
2. Open your project → Manage → Services & integrations
3. Click Associate service → select Watson Machine Learning → Associate

---
Built with IBM watsonx.ai · IBM Granite 3.3
