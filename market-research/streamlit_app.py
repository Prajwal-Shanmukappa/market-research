"""
streamlit_app.py — Intelligent Market Research Assistant
Streamlit UI powered by IBM watsonx.ai (Granite models)

Run:  streamlit run streamlit_app.py
"""

import os
import time
import requests
import streamlit as st
from dotenv import load_dotenv

load_dotenv()

# ── Configuration ─────────────────────────────────────────────────────────────
WATSONX_API_KEY    = os.getenv("WATSONX_API_KEY",    "lYer_GOWwKdDMmeEUbO6CUfc_G7U7k7hY0_nGaCURFwg")
WATSONX_PROJECT_ID = os.getenv("WATSONX_PROJECT_ID", "b731dbce-c267-49c6-8f3f-7f41de2a4c5e")
WATSONX_URL        = os.getenv("WATSONX_URL",        "https://us-south.ml.cloud.ibm.com")
WATSONX_MODEL      = os.getenv("WATSONX_MODEL",      "ibm/granite-3-3-8b-instruct")
IAM_TOKEN_URL      = "https://iam.cloud.ibm.com/identity/token"

SYSTEM_PROMPT = (
    "You are an Intelligent Market Research Assistant powered by IBM watsonx.ai. "
    "You specialize in analyzing market trends, competitor activity, customer sentiment, "
    "and demand forecasting. Provide concise, data-driven, and professional insights. "
    "Format responses with clear structure using line breaks and bullet points where helpful. "
    "Always ground your analysis in real market dynamics and business strategy."
)

# ── Page config ───────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Intelligent Market Research Assistant",
    page_icon="📊",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
/* Global */
[data-testid="stAppViewContainer"] {
    background: #0a0d14;
    color: #e2e8f0;
}
[data-testid="stSidebar"] {
    background: #111827 !important;
    border-right: 1px solid #1f2d45;
}
[data-testid="stSidebar"] * { color: #e2e8f0 !important; }
[data-testid="stHeader"] { background: transparent; }

/* Metric cards */
[data-testid="metric-container"] {
    background: #111827;
    border: 1px solid #1f2d45;
    border-radius: 10px;
    padding: 15px;
}

/* Chat bubbles */
.user-bubble {
    background: #0f62fe;
    color: white;
    padding: 10px 14px;
    border-radius: 12px 12px 2px 12px;
    margin: 6px 0;
    max-width: 80%;
    margin-left: auto;
    font-size: 13px;
    line-height: 1.55;
}
.ai-bubble {
    background: #1a2235;
    color: #e2e8f0;
    padding: 10px 14px;
    border-radius: 12px 12px 12px 2px;
    margin: 6px 0;
    max-width: 85%;
    font-size: 13px;
    line-height: 1.55;
    border: 1px solid #1f2d45;
}
.chat-label-ai {
    font-size: 10px;
    color: #8b9bb4;
    margin-bottom: 2px;
}
.chat-label-user {
    font-size: 10px;
    color: #8b9bb4;
    margin-bottom: 2px;
    text-align: right;
}

/* Section headers */
.section-header {
    font-size: 13px;
    font-weight: 700;
    color: #e2e8f0;
    margin-bottom: 10px;
    padding-bottom: 5px;
    border-bottom: 1px solid #1f2d45;
}

/* KPI card */
.kpi-card {
    background: #111827;
    border: 1px solid #1f2d45;
    border-radius: 10px;
    padding: 15px 17px;
}
.kpi-label {
    font-size: 10px;
    color: #8b9bb4;
    text-transform: uppercase;
    letter-spacing: .06em;
    margin-bottom: 5px;
}
.kpi-value {
    font-size: 26px;
    font-weight: 700;
    color: #e2e8f0;
    line-height: 1;
}
.kpi-change-up   { font-size: 11px; color: #42be65; margin-top: 5px; }
.kpi-change-down { font-size: 11px; color: #fa4d56; margin-top: 5px; }

/* Alert items */
.alert-high   { border-left: 3px solid #fa4d56; background: #111827; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.alert-medium { border-left: 3px solid #f1c21b; background: #111827; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.alert-low    { border-left: 3px solid #42be65; background: #111827; border-radius: 8px; padding: 12px; margin-bottom: 10px; }
.alert-info   { border-left: 3px solid #0f62fe; background: #111827; border-radius: 8px; padding: 12px; margin-bottom: 10px; }

/* IBM badge */
.ibm-badge {
    display: inline-flex;
    align-items: center;
    gap: 5px;
    background: rgba(15,98,254,.15);
    border: 1px solid rgba(15,98,254,.3);
    border-radius: 4px;
    padding: 3px 10px;
    font-size: 11px;
    color: #0f62fe;
    font-weight: 600;
}

/* Stbutton override */
.stButton > button {
    background: #0f62fe;
    color: white;
    border: none;
    border-radius: 7px;
    font-size: 12px;
    font-weight: 600;
    padding: 8px 16px;
}
.stButton > button:hover {
    background: #0353e9;
    color: white;
}
.stTextInput input, .stTextArea textarea {
    background: #1a2235 !important;
    color: #e2e8f0 !important;
    border: 1px solid #1f2d45 !important;
    border-radius: 7px !important;
}
.stTextInput input:focus, .stTextArea textarea:focus {
    border-color: #0f62fe !important;
    box-shadow: none !important;
}
</style>
""", unsafe_allow_html=True)


# ── WatsonX helpers ───────────────────────────────────────────────────────────
@st.cache_data(ttl=3500)
def get_iam_token(api_key: str) -> str:
    """Exchange IBM Cloud API key for a Bearer token (cached ~1 hour)."""
    resp = requests.post(
        IAM_TOKEN_URL,
        headers={"Content-Type": "application/x-www-form-urlencoded"},
        data={"grant_type": "urn:ibm:params:oauth:grant-type:apikey", "apikey": api_key},
        timeout=20,
    )
    resp.raise_for_status()
    return resp.json()["access_token"]


def call_watsonx(prompt: str, history: list[dict] | None = None) -> str:
    """Send a prompt (with optional chat history) to WatsonX and return reply."""
    try:
        token = get_iam_token(WATSONX_API_KEY)
    except Exception as e:
        return f"❌ Failed to authenticate with IBM Cloud IAM: {e}"

    url = f"{WATSONX_URL}/ml/v1/text/chat?version=2024-05-31"
    messages = [{"role": "system", "content": SYSTEM_PROMPT}]

    if history:
        for turn in history[-8:]:  # keep last 8 turns for context
            messages.append({"role": turn["role"], "content": turn["content"]})

    messages.append({"role": "user", "content": prompt})

    payload = {
        "model_id":   WATSONX_MODEL,
        "project_id": WATSONX_PROJECT_ID,
        "messages":   messages,
        "parameters": {
            "max_new_tokens": 1024,
            "temperature":    0.7,
            "top_p":          0.9,
        },
    }

    try:
        resp = requests.post(
            url,
            headers={
                "Authorization": f"Bearer {token}",
                "Content-Type":  "application/json",
                "Accept":        "application/json",
            },
            json=payload,
            timeout=60,
        )
        resp.raise_for_status()
        data    = resp.json()
        choices = data.get("choices", [])
        if choices:
            return choices[0].get("message", {}).get("content", "No response received.")
        return "No response received from WatsonX."

    except requests.exceptions.HTTPError as e:
        try:
            err = e.response.json()
            msg = err.get("errors", [{}])[0].get("message") or str(e)
        except Exception:
            msg = str(e)
        return f"❌ WatsonX API error: {msg}"

    except requests.exceptions.Timeout:
        return "❌ Request to IBM watsonx.ai timed out. Please try again."

    except Exception as e:
        return f"❌ Unexpected error: {e}"


# ── Sidebar ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("""
    <div style="display:flex;align-items:center;gap:10px;padding:8px 0 16px 0;border-bottom:1px solid #1f2d45;">
        <div style="width:34px;height:34px;background:#0f62fe;border-radius:8px;display:flex;align-items:center;justify-content:center;font-weight:800;font-size:13px;color:#fff;flex-shrink:0;">MR</div>
        <div>
            <div style="font-size:13px;font-weight:700;">Market Research</div>
            <div style="font-size:10px;color:#8b9bb4;">Intelligent Assistant</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    page = st.radio(
        "Navigation",
        ["📊 Dashboard", "🤖 AI Assistant", "🔔 Alerts", "🏢 Competitors", "📡 Sources", "📸 Snapshots", "📈 Forecasts"],
        label_visibility="collapsed",
    )

    st.markdown("---")
    st.markdown("""
    <div style="font-size:11px;color:#8b9bb4;">
        <div class="ibm-badge" style="display:inline-block;background:rgba(15,98,254,.15);border:1px solid rgba(15,98,254,.3);border-radius:4px;padding:3px 10px;font-size:10px;color:#0f62fe;font-weight:600;">
            ⚡ IBM watsonx.ai
        </div>
        <div style="margin-top:8px;">Model: IBM Granite 3.3</div>
        <div style="margin-top:3px;">Project: b731dbce...</div>
    </div>
    """, unsafe_allow_html=True)

    with st.expander("⚙️ Settings", expanded=False):
        st.text_input("WatsonX API Key", value=WATSONX_API_KEY[:12] + "...", disabled=True)
        st.text_input("Project ID", value=WATSONX_PROJECT_ID[:16] + "...", disabled=True)
        st.selectbox("Model", ["ibm/granite-3-3-8b-instruct", "ibm/granite-3-8b-instruct", "ibm/granite-13b-chat-v2"], index=0)

    st.markdown("---")
    st.markdown("""
    <div style="font-size:10px;color:#8b9bb4;text-align:center;">
        <div style="margin-bottom:4px;">● Live Feed Active</div>
        IBM Granite Models · watsonx.ai
    </div>
    """, unsafe_allow_html=True)


# ── Helper: bar chart in HTML ─────────────────────────────────────────────────
def render_bar(label: str, pct: int, color: str, value_str: str):
    st.markdown(f"""
    <div style="display:flex;align-items:center;gap:10px;margin-bottom:9px;">
        <div style="width:95px;font-size:12px;color:#8b9bb4;">{label}</div>
        <div style="flex:1;height:16px;background:#1a2235;border-radius:4px;overflow:hidden;">
            <div style="width:{pct}%;height:100%;background:{color};border-radius:4px;transition:width .4s;"></div>
        </div>
        <span style="font-size:12px;font-weight:700;color:{color};width:38px;text-align:right;">{value_str}</span>
    </div>
    """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: DASHBOARD
# ══════════════════════════════════════════════════════════════════════════════
if page == "📊 Dashboard":
    st.markdown("## 📊 Market Pulse Dashboard")
    st.caption("🔵 IBM watsonx.ai · IBM Granite 3.3 · Live Feed Active")

    # KPIs
    col1, col2, col3, col4 = st.columns(4)
    with col1:
        st.markdown("""<div class="kpi-card">
            <div class="kpi-label">Market Sentiment Score</div>
            <div class="kpi-value">78<span style="font-size:14px;color:#8b9bb4;">/100</span></div>
            <div class="kpi-change-up">▲ +4.2 pts this week</div>
        </div>""", unsafe_allow_html=True)
    with col2:
        st.markdown("""<div class="kpi-card">
            <div class="kpi-label">Sources Monitored</div>
            <div class="kpi-value">342</div>
            <div class="kpi-change-up">▲ +18 added today</div>
        </div>""", unsafe_allow_html=True)
    with col3:
        st.markdown("""<div class="kpi-card">
            <div class="kpi-label">Competitor Signals</div>
            <div class="kpi-value">27</div>
            <div class="kpi-change-down">▼ 3 high-priority</div>
        </div>""", unsafe_allow_html=True)
    with col4:
        st.markdown("""<div class="kpi-card">
            <div class="kpi-label">Demand Forecast</div>
            <div class="kpi-value">+14<span style="font-size:14px;color:#8b9bb4;">%</span></div>
            <div class="kpi-change-up">▲ Q1 2027 projection</div>
        </div>""", unsafe_allow_html=True)

    st.markdown("<div style='height:20px'></div>", unsafe_allow_html=True)

    # Row 2
    left, right = st.columns(2)

    with left:
        st.markdown("""
        <div style="background:#111827;border:1px solid #1f2d45;border-radius:10px;padding:16px;">
            <div class="section-header">📈 Market Demand Trends</div>
            <svg viewBox="0 0 460 155" width="100%">
                <defs>
                    <linearGradient id="gA" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#0f62fe" stop-opacity=".35"/>
                        <stop offset="100%" stop-color="#0f62fe" stop-opacity="0"/>
                    </linearGradient>
                    <linearGradient id="gB" x1="0" y1="0" x2="0" y2="1">
                        <stop offset="0%" stop-color="#42be65" stop-opacity=".28"/>
                        <stop offset="100%" stop-color="#42be65" stop-opacity="0"/>
                    </linearGradient>
                </defs>
                <line x1="38" y1="18" x2="448" y2="18" stroke="#1f2d45" stroke-width="1"/>
                <line x1="38" y1="45" x2="448" y2="45" stroke="#1f2d45" stroke-width="1"/>
                <line x1="38" y1="72" x2="448" y2="72" stroke="#1f2d45" stroke-width="1"/>
                <line x1="38" y1="99" x2="448" y2="99" stroke="#1f2d45" stroke-width="1"/>
                <line x1="38" y1="126" x2="448" y2="126" stroke="#1f2d45" stroke-width="1"/>
                <text x="33" y="21" fill="#8b9bb4" font-size="8" text-anchor="end">100</text>
                <text x="33" y="48" fill="#8b9bb4" font-size="8" text-anchor="end">75</text>
                <text x="33" y="75" fill="#8b9bb4" font-size="8" text-anchor="end">50</text>
                <text x="33" y="102" fill="#8b9bb4" font-size="8" text-anchor="end">25</text>
                <text x="33" y="129" fill="#8b9bb4" font-size="8" text-anchor="end">0</text>
                <text x="65"  y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Jul</text>
                <text x="131" y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Aug</text>
                <text x="197" y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Sep</text>
                <text x="263" y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Oct</text>
                <text x="329" y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Nov</text>
                <text x="395" y="142" fill="#8b9bb4" font-size="8" text-anchor="middle">Dec</text>
                <path d="M65,100 L131,82 L197,65 L263,48 L329,32 L395,18 L395,126 L65,126 Z" fill="url(#gA)"/>
                <path d="M65,112 L131,100 L197,91 L263,74 L329,60 L395,46 L395,126 L65,126 Z" fill="url(#gB)"/>
                <polyline points="65,100 131,82 197,65 263,48 329,32 395,18" fill="none" stroke="#0f62fe" stroke-width="2.5" stroke-linejoin="round" stroke-linecap="round"/>
                <polyline points="65,112 131,100 197,91 263,74 329,60 395,46" fill="none" stroke="#42be65" stroke-width="2" stroke-linejoin="round" stroke-linecap="round" stroke-dasharray="5,3"/>
                <circle cx="395" cy="18" r="4" fill="#0f62fe"/>
                <rect x="240" y="4" width="9" height="4" rx="2" fill="#0f62fe"/>
                <text x="253" y="9" fill="#8b9bb4" font-size="8">Your Segment</text>
                <rect x="330" y="4" width="9" height="4" rx="2" fill="#42be65"/>
                <text x="343" y="9" fill="#8b9bb4" font-size="8">Industry Avg</text>
            </svg>
        </div>
        """, unsafe_allow_html=True)

    with right:
        st.markdown("""
        <div style="background:#111827;border:1px solid #1f2d45;border-radius:10px;padding:16px;">
            <div class="section-header">💬 Sentiment Tracker <span style="font-size:10px;background:rgba(15,98,254,.15);color:#0f62fe;border-radius:20px;padding:2px 8px;margin-left:6px;">NLP Analyzed</span></div>
        </div>
        """, unsafe_allow_html=True)
        with st.container():
            st.markdown("""<div style="background:#111827;border:1px solid #1f2d45;border-radius:0 0 10px 10px;padding:10px 16px 16px 16px;margin-top:-1px;">""", unsafe_allow_html=True)
            render_bar("Positive", 63, "#42be65", "63%")
            render_bar("Neutral",  22, "#f1c21b", "22%")
            render_bar("Negative", 15, "#fa4d56", "15%")
            st.markdown("""
            <div style="border-top:1px solid #1f2d45;padding-top:11px;margin-top:8px;">
                <div style="font-size:11.5px;font-weight:600;margin-bottom:7px;">Top Keywords</div>
                <div style="display:flex;flex-wrap:wrap;gap:7px;">
                    <span style="padding:3px 10px;border-radius:20px;border:1px solid rgba(66,190,101,.4);color:#42be65;background:rgba(66,190,101,.07);font-size:11px;">📈 AI adoption</span>
                    <span style="padding:3px 10px;border-radius:20px;border:1px solid rgba(15,98,254,.4);color:#0f62fe;background:rgba(15,98,254,.07);font-size:11px;">📱 Mobile-first</span>
                    <span style="padding:3px 10px;border-radius:20px;border:1px solid rgba(190,149,255,.4);color:#be95ff;background:rgba(190,149,255,.07);font-size:11px;">☁️ Cloud shift</span>
                    <span style="padding:3px 10px;border-radius:20px;border:1px solid rgba(241,194,27,.4);color:#f1c21b;background:rgba(241,194,27,.07);font-size:11px;">⚡ Automation</span>
                    <span style="padding:3px 10px;border-radius:20px;border:1px solid rgba(250,77,86,.4);color:#fa4d56;background:rgba(250,77,86,.07);font-size:11px;">💰 Cost pressure</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
            st.markdown("</div>", unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)

    # AI Snapshot
    st.markdown("### 🧠 AI-Generated Market Snapshot")
    st.caption("Powered by IBM Granite 3.3 via watsonx.ai")
    s1, s2, s3 = st.columns(3)
    with s1:
        st.markdown("""<div style="background:#1a2235;border-radius:8px;padding:14px;border:1px solid #1f2d45;">
            <div style="font-size:11px;color:#0f62fe;font-weight:600;margin-bottom:6px;">🚀 Key Opportunity</div>
            <div style="font-size:12px;line-height:1.6;color:#e2e8f0;">Enterprise demand for AI-powered automation tools growing at 28% YoY. SMBs remain underserved — white-space worth ~$4.2B in mid-market.</div>
        </div>""", unsafe_allow_html=True)
    with s2:
        st.markdown("""<div style="background:#1a2235;border-radius:8px;padding:14px;border:1px solid #1f2d45;">
            <div style="font-size:11px;color:#f1c21b;font-weight:600;margin-bottom:6px;">⚠️ Emerging Risk</div>
            <div style="font-size:12px;line-height:1.6;color:#e2e8f0;">Competitor A launched new pricing tier cutting costs 23%. Social buzz spiked 310% in 48 hrs. Churn risk elevated for price-sensitive segments.</div>
        </div>""", unsafe_allow_html=True)
    with s3:
        st.markdown("""<div style="background:#1a2235;border-radius:8px;padding:14px;border:1px solid #1f2d45;">
            <div style="font-size:11px;color:#42be65;font-weight:600;margin-bottom:6px;">✅ Recommended Action</div>
            <div style="font-size:12px;line-height:1.6;color:#e2e8f0;">Accelerate Q1 SMB automation features. Offer 15% loyalty discount for at-risk accounts. Increase ROI-focused content marketing.</div>
        </div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: AI ASSISTANT
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🤖 AI Assistant":
    st.markdown("## 🤖 AI Research Assistant")
    st.caption("Powered by IBM watsonx.ai · Granite 3.3 · Multi-turn conversation enabled")

    # Initialize chat history
    if "chat_history" not in st.session_state:
        st.session_state.chat_history = [
            {
                "role": "assistant",
                "content": (
                    "Hello! I'm your Intelligent Market Research Assistant powered by **IBM Granite** via **watsonx.ai**. "
                    "I can analyze market trends, competitor activity, customer sentiment, and generate demand forecasts. "
                    "What would you like to explore today?"
                ),
            }
        ]

    main_col, side_col = st.columns([3, 1])

    with main_col:
        # Render chat history
        chat_container = st.container()
        with chat_container:
            for msg in st.session_state.chat_history:
                if msg["role"] == "assistant":
                    st.markdown(f"""
                    <div class="chat-label-ai">🤖 IBM WatsonX AI</div>
                    <div class="ai-bubble">{msg["content"].replace(chr(10), "<br>")}</div>
                    """, unsafe_allow_html=True)
                else:
                    st.markdown(f"""
                    <div class="chat-label-user">You 👤</div>
                    <div class="user-bubble">{msg["content"]}</div>
                    """, unsafe_allow_html=True)

        st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

        # Input area
        with st.form("chat_form", clear_on_submit=True):
            user_input = st.text_area(
                "Your message",
                placeholder="Ask about trends, competitors, sentiment, forecasts...",
                height=80,
                label_visibility="collapsed",
            )
            col_send, col_clear = st.columns([5, 1])
            with col_send:
                submitted = st.form_submit_button("▶ Send to IBM WatsonX", use_container_width=True)
            with col_clear:
                cleared = st.form_submit_button("🗑️", use_container_width=True)

        if cleared:
            st.session_state.chat_history = [st.session_state.chat_history[0]]
            st.rerun()

        if submitted and user_input.strip():
            # Add user message
            st.session_state.chat_history.append({"role": "user", "content": user_input.strip()})

            with st.spinner("⏳ IBM watsonx.ai is thinking..."):
                reply = call_watsonx(
                    user_input.strip(),
                    history=[m for m in st.session_state.chat_history[:-1] if m["role"] in ("user", "assistant")],
                )

            st.session_state.chat_history.append({"role": "assistant", "content": reply})
            st.rerun()

    with side_col:
        st.markdown("#### ⚡ Quick Queries")
        quick_queries = [
            "What are the top 3 market trends this week?",
            "Summarize competitor activity in the last 7 days",
            "What is the customer sentiment for AI tools segment?",
            "Generate a demand forecast for Q1 2027",
            "Identify white-space opportunities in the mid-market",
            "What are the main pricing threats from competitors?",
        ]
        for q in quick_queries:
            if st.button(q[:45] + ("..." if len(q) > 45 else ""), key=f"quick_{q[:20]}", use_container_width=True):
                st.session_state.chat_history.append({"role": "user", "content": q})
                with st.spinner("⏳ Analyzing..."):
                    reply = call_watsonx(q, history=st.session_state.chat_history[:-1])
                st.session_state.chat_history.append({"role": "assistant", "content": reply})
                st.rerun()

        st.markdown("---")
        st.markdown("""
        <div style="font-size:11px;color:#8b9bb4;">
            <div style="font-weight:600;color:#e2e8f0;margin-bottom:7px;">🤖 Active Agents</div>
            <div style="margin-bottom:5px;"><span style="color:#42be65;">●</span> Data Ingestion Agent</div>
            <div style="margin-bottom:5px;"><span style="color:#42be65;">●</span> NLP Sentiment Agent</div>
            <div style="margin-bottom:5px;"><span style="color:#42be65;">●</span> Competitor Tracking</div>
            <div style="margin-bottom:5px;"><span style="color:#f1c21b;">●</span> Forecast Model</div>
            <div><span style="color:#42be65;">●</span> Report Generator</div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: ALERTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🔔 Alerts":
    st.markdown("## 🔔 Predictive Alerts")
    st.caption("5 active alerts · AI-monitored · IBM watsonx.ai powered")

    alerts = [
        {
            "level": "high",
            "icon": "🔴",
            "title": "Competitor A — Aggressive Pricing Move",
            "desc": "Slashed enterprise tier by 23%. Social buzz +310% in 48h. Estimated churn risk: 8-12% of price-sensitive accounts.",
            "time": "2 hours ago",
            "sources": "TechCrunch, Twitter, G2 Reviews",
        },
        {
            "level": "medium",
            "icon": "⚠️",
            "title": "Rising Demand — AI Automation Segment",
            "desc": 'Search volume for "AI workflow automation" up 44% week-over-week. 3 major analyst reports flagged as top 2027 growth area.',
            "time": "5 hours ago",
            "sources": "Google Trends, Gartner, Forrester",
        },
        {
            "level": "info",
            "icon": "📄",
            "title": "New Industry Report — McKinsey Q4 2026",
            "desc": "94-page market report on enterprise SaaS. Key finding: mid-market grows 2.3x faster than enterprise. AI summary available.",
            "time": "1 day ago",
            "sources": "McKinsey.com",
        },
        {
            "level": "low",
            "icon": "✅",
            "title": "Positive Sentiment Spike — Your Brand",
            "desc": "Brand sentiment jumped to 78/100 (+4.2 pts). Drivers: improved support response time and new integration features.",
            "time": "2 days ago",
            "sources": "Reddit, Trustpilot, LinkedIn",
        },
        {
            "level": "medium",
            "icon": "⚡",
            "title": "Market Saturation Signal — Cloud Storage",
            "desc": "Cloud storage showing saturation patterns. Forecast model predicts margin compression 6-9% by Q2 2027.",
            "time": "3 days ago",
            "sources": "IDC, AWS pricing data",
        },
    ]

    left_col, right_col = st.columns([3, 2])
    with left_col:
        for alert in alerts:
            css_class = f"alert-{alert['level']}"
            st.markdown(f"""
            <div class="{css_class}">
                <div style="font-size:12.5px;font-weight:600;margin-bottom:4px;">{alert['icon']} {alert['title']}</div>
                <div style="font-size:12px;color:#8b9bb4;line-height:1.5;">{alert['desc']}</div>
                <div style="font-size:10px;color:#8b9bb4;margin-top:5px;">🕐 {alert['time']} · 📡 {alert['sources']}</div>
            </div>
            """, unsafe_allow_html=True)

    with right_col:
        st.markdown("#### ⚙️ Alert Configuration")
        st.markdown("""<div style="background:#111827;border:1px solid #1f2d45;border-radius:10px;padding:14px;margin-bottom:12px;">
            <div style="font-size:12px;font-weight:600;margin-bottom:8px;">🏢 Competitor Tracking</div>
        </div>""", unsafe_allow_html=True)
        st.multiselect("Competitors to track", ["Competitor A", "Competitor B", "Competitor C", "Competitor D"], default=["Competitor A", "Competitor B"])
        st.multiselect("Market Segments", ["AI/ML Tools", "Cloud Infra", "SaaS Platforms", "Data Analytics", "Security", "IoT"], default=["AI/ML Tools", "Cloud Infra", "SaaS Platforms"])
        st.markdown("**Alert Triggers**")
        st.checkbox("Competitor pricing changes (>10%)", value=True)
        st.checkbox("Sentiment drops below 60/100", value=True)
        st.checkbox("New industry analyst reports", value=True)
        st.checkbox("Demand spike >25% week-over-week", value=True)
        st.checkbox("Social media viral mentions", value=False)
        if st.button("💾 Save Settings"):
            st.success("✅ Alert settings saved!")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: COMPETITORS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "🏢 Competitors":
    st.markdown("## 🏢 Competitor Intelligence Map")
    st.caption("AI-monitored · Real-time signals · IBM watsonx.ai powered")

    import pandas as pd

    comp_data = pd.DataFrame([
        {"Company": "Competitor A", "Segment": "AI/ML",    "Innovation": 85, "Pricing Score": 70, "Sentiment": "72/100", "Threat Level": "🔴 High",   "Last Signal": "2h ago"},
        {"Company": "Competitor B", "Segment": "Cloud",    "Innovation": 62, "Pricing Score": 88, "Sentiment": "58/100", "Threat Level": "🟡 Medium", "Last Signal": "1d ago"},
        {"Company": "Competitor C", "Segment": "Analytics","Innovation": 55, "Pricing Score": 92, "Sentiment": "81/100", "Threat Level": "🟡 Medium", "Last Signal": "3d ago"},
        {"Company": "Competitor D", "Segment": "Platform", "Innovation": 78, "Pricing Score": 45, "Sentiment": "64/100", "Threat Level": "🟢 Low",    "Last Signal": "1w ago"},
    ])

    st.dataframe(
        comp_data,
        use_container_width=True,
        hide_index=True,
    )

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    left, right = st.columns(2)

    with left:
        st.markdown("#### 📰 Recent Competitor Moves")
        moves = [
            ("🔴", "Competitor A — Pricing Cut (-23%)", "Aggressive new enterprise tier. Likely targeting your top-10 accounts.", "2 hours ago"),
            ("🔵", "Competitor B — New AWS Partnership",  "Announced strategic partnership with AWS. Expands cloud marketplace presence.", "1 day ago"),
            ("🟢", "Competitor C — Analytics v3.0 Launch","Launched AI-powered analytics. Early reviews positive (4.6/5 on G2).", "3 days ago"),
        ]
        for icon, title, desc, t in moves:
            level = "high" if "🔴" in icon else ("info" if "🔵" in icon else "low")
            st.markdown(f"""<div class="alert-{level}">
                <div style="font-size:12.5px;font-weight:600;margin-bottom:3px;">{icon} {title}</div>
                <div style="font-size:11.5px;color:#8b9bb4;">{desc}</div>
                <div style="font-size:10px;color:#8b9bb4;margin-top:4px;">🕐 {t}</div>
            </div>""", unsafe_allow_html=True)

    with right:
        st.markdown("#### 🎯 Strategic Recommendations")
        st.markdown("""
        <div style="background:#1a2235;border-radius:8px;padding:12px;border-left:3px solid #fa4d56;margin-bottom:10px;">
            <div style="font-size:12px;font-weight:600;color:#fa4d56;margin-bottom:4px;">🚨 Urgent</div>
            <div style="font-size:12px;color:#e2e8f0;">Counter Competitor A pricing with loyalty offer for at-risk accounts within 72h.</div>
        </div>
        <div style="background:#1a2235;border-radius:8px;padding:12px;border-left:3px solid #f1c21b;margin-bottom:10px;">
            <div style="font-size:12px;font-weight:600;color:#f1c21b;margin-bottom:4px;">📅 This Week</div>
            <div style="font-size:12px;color:#e2e8f0;">Accelerate AI automation feature roadmap — your strongest differentiator vs Comp B.</div>
        </div>
        <div style="background:#1a2235;border-radius:8px;padding:12px;border-left:3px solid #42be65;">
            <div style="font-size:12px;font-weight:600;color:#42be65;margin-bottom:4px;">🌱 Opportunity</div>
            <div style="font-size:12px;color:#e2e8f0;">Comp C's SMB success validates mid-market whitespace — consider a dedicated SMB tier by Q2.</div>
        </div>
        """, unsafe_allow_html=True)

        st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
        if st.button("🤖 Generate AI Competitive Analysis", use_container_width=True):
            with st.spinner("⏳ IBM watsonx.ai analyzing competitors..."):
                analysis = call_watsonx(
                    "Provide a detailed competitive analysis summary covering pricing strategy, feature differentiation, "
                    "market positioning, and recommended counter-moves for the enterprise SaaS market in 2026-2027. "
                    "Focus on AI/ML tools, cloud infrastructure, and analytics segments."
                )
            st.markdown(f"""<div class="ai-bubble" style="margin-top:10px;">{analysis.replace(chr(10), "<br>")}</div>""", unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SOURCES
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📡 Sources":
    st.markdown("## 📡 Data Source Fusion")
    st.caption("342 active sources · IBM Langflow pipeline · 14,382 records today")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown("#### 📰 News & Analyst Reports")
        sources_news = [("TechCrunch", "#0f62fe"), ("Gartner", "#42be65"), ("Forrester", "#be95ff"),
                        ("McKinsey", "#ff7eb6"), ("Bloomberg", "#f1c21b"), ("Reuters", "#42be65"),
                        ("IDC", "#0f62fe"), ("Statista", "#be95ff")]
        for name, color in sources_news:
            st.markdown(f"""<span style="display:inline-flex;align-items:center;gap:6px;background:#1a2235;border:1px solid #1f2d45;border-radius:20px;padding:4px 11px;font-size:11px;margin:3px;color:#e2e8f0;">
                <span style="width:6px;height:6px;border-radius:50%;background:{color};display:inline-block;"></span>{name}
            </span>""", unsafe_allow_html=True)

    with col2:
        st.markdown("#### 💬 Social Media")
        sources_social = [("Twitter / X", "#1d9bf0"), ("LinkedIn", "#0a66c2"), ("Reddit", "#ff4500"), ("Facebook", "#1877f2")]
        for name, color in sources_social:
            st.markdown(f"""<span style="display:inline-flex;align-items:center;gap:6px;background:#1a2235;border:1px solid #1f2d45;border-radius:20px;padding:4px 11px;font-size:11px;margin:3px;color:#e2e8f0;">
                <span style="width:6px;height:6px;border-radius:50%;background:{color};display:inline-block;"></span>{name}
            </span>""", unsafe_allow_html=True)

        st.markdown("#### ⭐ Customer Reviews")
        sources_reviews = [("G2", "#f1c21b"), ("Trustpilot", "#42be65"), ("Capterra", "#0f62fe"), ("App Store", "#ff7eb6")]
        for name, color in sources_reviews:
            st.markdown(f"""<span style="display:inline-flex;align-items:center;gap:6px;background:#1a2235;border:1px solid #1f2d45;border-radius:20px;padding:4px 11px;font-size:11px;margin:3px;color:#e2e8f0;">
                <span style="width:6px;height:6px;border-radius:50%;background:{color};display:inline-block;"></span>{name}
            </span>""", unsafe_allow_html=True)

    with col3:
        st.markdown("#### 📊 Pipeline Stats")
        st.markdown("""
        <div style="background:#111827;border:1px solid #1f2d45;border-radius:10px;padding:14px;">
            <div style="display:flex;justify-content:space-between;margin-bottom:10px;font-size:12px;">
                <span style="color:#8b9bb4;">Last ingestion</span>
                <span style="color:#e2e8f0;font-weight:600;">30s ago</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:10px;font-size:12px;">
                <span style="color:#8b9bb4;">Records today</span>
                <span style="color:#42be65;font-weight:600;">14,382</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:10px;font-size:12px;">
                <span style="color:#8b9bb4;">Avg latency</span>
                <span style="color:#e2e8f0;font-weight:600;">1.2s</span>
            </div>
            <div style="display:flex;justify-content:space-between;margin-bottom:10px;font-size:12px;">
                <span style="color:#8b9bb4;">Error rate</span>
                <span style="color:#42be65;font-weight:600;">0.03%</span>
            </div>
            <div style="display:flex;justify-content:space-between;font-size:12px;">
                <span style="color:#8b9bb4;">Uptime</span>
                <span style="color:#42be65;font-weight:600;">99.97%</span>
            </div>
        </div>
        """, unsafe_allow_html=True)


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: SNAPSHOTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📸 Snapshots":
    st.markdown("## 📸 Market Snapshots")
    st.caption("Auto-generated weekly snapshots · IBM Granite 3.3")

    snapshots = [
        ("Dec 2026 — Week 1", "AI Automation Surge", "Enterprise AI adoption reached 61%. Demand for workflow automation tools up 44% week-over-week across monitored channels.", "+44% WoW", "AI/ML", "bg", "bb"),
        ("Nov 2026 — Week 4", "Competitor Pricing Shift", "Competitor A slashed enterprise tier by 23%. Social buzz spiked 310% in 48 hrs. Churn risk elevated.", "High Risk", "Pricing", "br", "bw"),
        ("Nov 2026 — Week 2", "Mid-Market Opportunity", "SMB segment identified as $4.2B whitespace. Analyst consensus: mid-market grows 2.3x faster than enterprise.", "Opportunity", "SMB", "bg", "bp"),
        ("Oct 2026 — Week 3", "Sentiment Recovery", "Brand sentiment jumped from 73 to 78/100 (+4.2 pts) driven by improved support SLA and new API integrations.", "+4.2 pts", "Sentiment", "bg", "bb"),
        ("Oct 2026 — Week 1", "Cloud Saturation Signal", "Cloud storage showing saturation patterns. IDC forecast: margin compression 6-9% by Q2 2027.", "Watch", "Cloud", "bw", "bp"),
        ("Sep 2026 — Week 4", "Security Budget Surge", "Cybersecurity allocations up 31% YoY. Regulatory compliance driving 68% of enterprise security procurement.", "+31% YoY", "Security", "bg", "br"),
    ]

    cols = st.columns(3)
    for i, (period, title, desc, badge1, badge2, _, _) in enumerate(snapshots):
        with cols[i % 3]:
            color = "#42be65" if "Opportunity" in desc or "Recovery" in desc or "Surge" in desc else ("#fa4d56" if "Risk" in badge1 else "#f1c21b")
            st.markdown(f"""
            <div style="background:#1a2235;border-radius:8px;padding:14px;border:1px solid #1f2d45;margin-bottom:14px;">
                <div style="font-size:10px;color:#8b9bb4;text-transform:uppercase;letter-spacing:.06em;margin-bottom:5px;">{period}</div>
                <div style="font-size:13px;font-weight:600;margin-bottom:6px;color:#e2e8f0;">{title}</div>
                <div style="font-size:11.5px;color:#8b9bb4;line-height:1.6;">{desc}</div>
                <div style="margin-top:10px;display:flex;gap:7px;">
                    <span style="background:rgba(66,190,101,.15);color:{color};border-radius:20px;padding:2px 9px;font-size:10px;font-weight:600;">{badge1}</span>
                    <span style="background:rgba(15,98,254,.15);color:#0f62fe;border-radius:20px;padding:2px 9px;font-size:10px;font-weight:600;">{badge2}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)

    if st.button("📥 Export All Snapshots as PDF"):
        st.info("📄 PDF export feature — connect to your document generation service.")


# ══════════════════════════════════════════════════════════════════════════════
# PAGE: FORECASTS
# ══════════════════════════════════════════════════════════════════════════════
elif page == "📈 Forecasts":
    st.markdown("## 📈 Demand Forecasts")
    st.caption("IBM Granite predictive model · ±3.5% at 90% confidence · Q1–Q4 2027")

    fc_left, fc_right = st.columns(2)

    with fc_left:
        st.markdown("#### 📊 Segment Forecast — Q1 2027")
        segments = [
            ("AI/ML Tools",    93, "#0f62fe", "+28%"),
            ("Security",       67, "#42be65", "+20%"),
            ("SaaS Platforms", 60, "#be95ff", "+18%"),
            ("Analytics",      50, "#f1c21b", "+15%"),
            ("Cloud Infra",    40, "#ff7eb6", "+12%"),
            ("IoT",            30, "#8b9bb4", "+9%"),
        ]
        st.markdown("""<div style="background:#111827;border:1px solid #1f2d45;border-radius:10px;padding:16px;">""", unsafe_allow_html=True)
        for label, pct, color, val in segments:
            render_bar(label, pct, color, val)
        st.markdown("""<div style="font-size:11px;color:#8b9bb4;border-top:1px solid #1f2d45;padding-top:10px;margin-top:5px;">
            Model confidence: <span style="color:#e2e8f0;">±3.5%</span> at 90% confidence level · IBM Granite 3.3 predictive model
        </div></div>""", unsafe_allow_html=True)

    with fc_right:
        st.markdown("#### 📅 Quarterly Outlook 2027")
        quarters = [
            ("Q1 2027", "+14%", "#0f62fe", "Overall market growth"),
            ("Q2 2027", "+17%", "#42be65", "SMB expansion peak"),
            ("Q3 2027", "+19%", "#be95ff", "AI platform maturity"),
            ("Q4 2027", "+22%", "#f1c21b", "Year-end acceleration"),
        ]
        q_cols = st.columns(2)
        for i, (q, growth, color, note) in enumerate(quarters):
            with q_cols[i % 2]:
                st.markdown(f"""
                <div style="background:#1a2235;border-radius:8px;padding:14px;text-align:center;border:1px solid #1f2d45;margin-bottom:10px;">
                    <div style="font-size:10px;color:#8b9bb4;margin-bottom:5px;">{q}</div>
                    <div style="font-size:24px;font-weight:700;color:{color};">{growth}</div>
                    <div style="font-size:10px;color:#8b9bb4;margin-top:4px;">{note}</div>
                </div>
                """, unsafe_allow_html=True)

    st.markdown("<div style='height:16px'></div>", unsafe_allow_html=True)
    st.markdown("#### 🎯 Segment Risk Matrix")
    risks = [
        ("🟢", "#42be65", "AI/ML Tools — High Growth",          "Enterprise automation demand is structural, not cyclical. Recommend increasing investment and resource allocation."),
        ("🟡", "#f1c21b", "Cloud Infra — Monitor",             "Approaching saturation in core storage. Pivot toward edge computing and hybrid cloud differentiators."),
        ("🔴", "#fa4d56", "Pricing Pressure — Action Required", "Competitor A pricing cut threatens 8-12% churn in price-sensitive accounts. Counter within 72 hours."),
        ("🔵", "#0f62fe", "SMB Segment — Opportunity",          "$4.2B TAM underserved. Mid-market growing 2.3x faster than enterprise. Consider dedicated SMB tier by Q2."),
    ]
    r_cols = st.columns(2)
    for i, (icon, color, title, desc) in enumerate(risks):
        with r_cols[i % 2]:
            st.markdown(f"""
            <div style="background:#1a2235;border-radius:8px;padding:12px;border-left:3px solid {color};margin-bottom:10px;">
                <div style="font-size:12px;font-weight:600;margin-bottom:4px;color:#e2e8f0;">{icon} {title}</div>
                <div style="font-size:11.5px;color:#8b9bb4;">{desc}</div>
            </div>
            """, unsafe_allow_html=True)

    st.markdown("<div style='height:12px'></div>", unsafe_allow_html=True)
    if st.button("🤖 Generate AI Forecast Analysis with WatsonX", use_container_width=True):
        with st.spinner("⏳ IBM watsonx.ai generating forecast analysis..."):
            forecast_analysis = call_watsonx(
                "Generate a detailed market demand forecast analysis for 2027 covering: "
                "1) Top growth segments and drivers, 2) Risk factors and saturation signals, "
                "3) SMB vs enterprise dynamics, 4) Recommended strategic investments by quarter. "
                "Be specific with percentages and actionable recommendations."
            )
        st.markdown(f"""
        <div class="ai-bubble" style="margin-top:14px;">
            <div style="font-size:11px;color:#0f62fe;font-weight:600;margin-bottom:6px;">🤖 IBM WatsonX AI Analysis</div>
            {forecast_analysis.replace(chr(10), "<br>")}
        </div>
        """, unsafe_allow_html=True)
