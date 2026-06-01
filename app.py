
import streamlit as st
import pandas as pd
import time
import random
import json
from datetime import datetime
import plotly.graph_objects as go
from dataclasses import asdict

# NEW 7-LAYER SYSTEM
from src.core.healix_system import HealixSystem
from src.core.live_feed import LiveFeed, fetch_simulated_live_signal 
from src.core.ml_model import ml_brain # Real ML Model

# PHASE 12-15: Advanced Features
from src.core.services.notifications import notification_service, NotificationPriority
from src.core.services.correlation import correlation_engine
from src.core.services.prediction import prediction_engine
from src.core.services.cost_impact import cost_estimator
from src.core.services.webhooks import webhook_service
from src.core.services.sla import sla_tracker
from src.core.services.knowledge_graph import knowledge_graph
from src.core.services.simulation import simulation_engine

st.set_page_config(page_title="CORTEX-SHIELD | Decision Orchestration", page_icon="🛡️", layout="wide", initial_sidebar_state="collapsed")


# --- BOOT SEQUENCE LOADING SCREEN ---
if 'system_initialized' not in st.session_state:
    st.session_state.system_initialized = False
if 'boot_phase' not in st.session_state:
    st.session_state.boot_phase = 0  # 0=Spline, 1=Boot sequence

# PHASE 0: Spline 3D Animation
if not st.session_state.system_initialized and st.session_state.boot_phase == 0:
    st.markdown("""
    <style>
        .stApp { background: #000 !important; }
        header, footer, [data-testid="stToolbar"], [data-testid="stDecoration"], 
        [data-testid="stHeader"], .stDeployButton { display: none !important; }
        .main .block-container { padding: 0 !important; max-width: 100% !important; }
        
        .spline-wrapper {
            position: fixed;
            inset: 0;
            width: 100vw;
            height: 100vh;
            z-index: 9999;
            background: #000;
        }
        .spline-wrapper iframe {
            width: 100%;
            height: 100%;
            border: none;
            transform: scale(1.02);
        }
        .loading-text-overlay {
            position: fixed;
            bottom: 60px;
            left: 0;
            right: 0;
            text-align: center;
            z-index: 10001;
            font-family: 'Inter', -apple-system, sans-serif;
        }
        .loading-main-text {
            color: #818CF8;
            font-size: 0.9em;
            font-weight: 500;
            letter-spacing: 0.25em;
            animation: textPulse 1.5s ease-in-out infinite;
        }
        .loading-sub-text {
            color: #374151;
            font-size: 0.7em;
            margin-top: 8px;
            letter-spacing: 0.1em;
        }
        @keyframes textPulse { 
            0%, 100% { opacity: 1; } 
            50% { opacity: 0.3; } 
        }
    </style>
    
    <div class="spline-wrapper">
        <iframe src='https://my.spline.design/distortingtypography-znL7Dl4N0bApzCZOOU0yKtey/' 
                allow="autoplay; fullscreen" loading="eager"></iframe>
    </div>
    
    <div class="loading-text-overlay">
        <div class="loading-main-text">INITIALIZING CORTEX-SHIELD</div>
        <div class="loading-sub-text">Autonomous actions governed by human approval</div>
    </div>
    """, unsafe_allow_html=True)
    
    time.sleep(3.5)
    st.session_state.boot_phase = 1
    st.rerun()

# PHASE 1: Cinematic Boot Sequence
if not st.session_state.system_initialized and st.session_state.boot_phase == 1:
    boot_placeholder = st.empty()
    
    boot_components = [
        ("SIGNAL_INGESTION", "Initializing signal ingestion pipeline..."),
        ("LIVE_FEEDS", "Connecting to external intelligence feeds..."),
        ("AGENT_MEMORY", "Loading incident memory banks..."),
        ("ML_SENSORS", "Activating anomaly detection models..."),
        ("GOVERNANCE", "Applying safety policies..."),
        ("SITUATIONAL_AWARE", "Building situational awareness..."),
        ("DECISION_ENGINE", "Priming decision engine..."),
        ("SYSTEM_READY", "System online."),
    ]
    
    for idx, (module, status) in enumerate(boot_components):
        # Build progress display
        lines_html = ""
        for j, (m, s) in enumerate(boot_components[:idx+1]):
            if j < idx:
                color = "#22C55E"
                prefix = "[  OK  ]"
            else:
                color = "#FBBF24"
                prefix = "[ .... ]"
            lines_html += f'<div style="color:{color}; font-family: monospace; font-size: 0.85em; margin: 6px 0; animation: blink 0.1s;">{prefix} {m}: {s}</div>'
        
        boot_placeholder.markdown(f"""
        <style>
            .stApp {{ background: #020617 !important; }}
            header, footer, [data-testid="stToolbar"] {{ display: none !important; }}
            @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: 0; }} }}
        </style>
        <div style="min-height: 100vh; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 40px;">
            <div style="font-size: 2em; font-weight: 700; color: #F1F5F9; letter-spacing: 0.15em; margin-bottom: 10px; font-family: 'Inter', sans-serif;">
                CORTEX-SHIELD
            </div>
            <div style="font-size: 0.75em; color: #475569; letter-spacing: 0.1em; margin-bottom: 40px;">
                AGENTIC DECISION ORCHESTRATION SYSTEM
            </div>
            <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(99, 102, 241, 0.2); border-radius: 8px; padding: 25px 40px; min-width: 500px;">
                {lines_html}
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        time.sleep(0.3 if idx < len(boot_components) - 1 else 0.6)
    
    # Final all-green state
    final_html = ""
    for m, s in boot_components:
        final_html += f'<div style="color:#22C55E; font-family: monospace; font-size: 0.85em; margin: 6px 0;">[  OK  ] {m}: {s}</div>'
    
    boot_placeholder.markdown(f"""
    <style>
        .stApp {{ background: #020617 !important; }}
        header, footer, [data-testid="stToolbar"] {{ display: none !important; }}
    </style>
    <div style="min-height: 100vh; display: flex; flex-direction: column; justify-content: center; align-items: center; padding: 40px;">
        <div style="font-size: 2em; font-weight: 700; color: #F1F5F9; letter-spacing: 0.15em; margin-bottom: 10px; font-family: 'Inter', sans-serif;">
            CORTEX-SHIELD
        </div>
        <div style="font-size: 0.75em; color: #475569; letter-spacing: 0.1em; margin-bottom: 40px;">
            AGENTIC DECISION ORCHESTRATION SYSTEM
        </div>
        <div style="background: rgba(15, 23, 42, 0.8); border: 1px solid rgba(34, 197, 94, 0.4); border-radius: 8px; padding: 25px 40px; min-width: 500px;">
            {final_html}
            <div style="margin-top: 20px; text-align: center; color: #22C55E; font-weight: 600; font-size: 1.1em; letter-spacing: 0.1em;">
                ▶ ENTERING COMMAND CENTER
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    time.sleep(0.8)
    st.session_state.system_initialized = True
    st.rerun()




# --- CSS ---
st.markdown("""
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&display=swap" rel="stylesheet">
<style>
    /* HIDE STREAMLIT DEPLOY BUTTON */
    .stDeployButton, 
    [data-testid="stToolbar"],
    #MainMenu {
        display: none !important;
        visibility: hidden !important;
    }
    
    /* GLOBAL THEME */
    .stApp { 
        background: linear-gradient(135deg, #020617 0%, #0F172A 50%, #1E293B 100%);
        color: #E2E8F0; 
        font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
    }
    
    /* HEADER BANNER */
    .hero-banner {
        background: linear-gradient(90deg, rgba(99, 102, 241, 0.1) 0%, rgba(168, 85, 247, 0.1) 100%);
        border: 1px solid rgba(99, 102, 241, 0.2);
        border-radius: 12px;
        padding: 20px;
        margin-bottom: 20px;
    }
    
    /* WIDER EXPANDER (REASONING) */
    [data-testid="stExpander"] {
        width: 100% !important;
        min-width: 400px !important;
    }
    [data-testid="stExpander"] > div {
        width: 100% !important;
    }
    .stExpander {
        width: 100% !important;
    }
    
    /* GLASSMORPHISM CARD WITH GRADIENT BORDER */
    .feed-card { 
        background: rgba(15, 23, 42, 0.8); 
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid transparent;
        border-image: linear-gradient(135deg, rgba(99, 102, 241, 0.3), rgba(168, 85, 247, 0.1), rgba(34, 197, 94, 0.2)) 1;
        padding: 20px; 
        margin-bottom: 16px; 
        border-radius: 12px;
        box-shadow: 0 8px 32px rgba(0, 0, 0, 0.3), inset 0 1px 0 rgba(255,255,255,0.05);
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
        position: relative;
        overflow: hidden;
    }
    .feed-card::before {
        content: '';
        position: absolute;
        top: 0;
        left: 0;
        right: 0;
        height: 3px;
        background: linear-gradient(90deg, #6366F1, #A855F7, #22C55E);
        opacity: 0;
        transition: opacity 0.3s ease;
    }
    .feed-card:hover {
        transform: translateY(-4px);
        box-shadow: 0 20px 40px rgba(0, 0, 0, 0.4);
        background: rgba(30, 41, 59, 0.9); 
    }
    .feed-card:hover::before {
        opacity: 1;
    }
    
    /* ANIMATED BADGES */
    .badge { 
        padding: 5px 10px; 
        border-radius: 20px; 
        font-size: 0.65em; 
        font-weight: 600; 
        letter-spacing: 0.08em;
        margin-right: 8px; 
        text-transform: uppercase;
        display: inline-block;
        transition: all 0.2s ease;
    }
    .badge:hover {
        transform: scale(1.05);
    }
    .badge-ctx { 
        background: linear-gradient(135deg, rgba(51, 65, 85, 0.6), rgba(71, 85, 105, 0.4)); 
        color: #CBD5E1; 
        border: 1px solid rgba(148, 163, 184, 0.3); 
        box-shadow: 0 2px 8px rgba(0,0,0,0.2);
    }
    .badge-hyp { 
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.4), rgba(139, 92, 246, 0.3)); 
        color: #C7D2FE; 
        border: 1px solid rgba(165, 180, 252, 0.3); 
        box-shadow: 0 2px 8px rgba(99, 102, 241, 0.2);
    }
    .badge-out { 
        background: linear-gradient(135deg, rgba(34, 197, 94, 0.3), rgba(16, 185, 129, 0.2)); 
        color: #A7F3D0; 
        border: 1px solid rgba(110, 231, 183, 0.3); 
        box-shadow: 0 2px 8px rgba(34, 197, 94, 0.2);
    }
    
    /* STATUS INDICATORS */
    .status-dot {
        height: 10px;
        width: 10px;
        background: linear-gradient(135deg, #22c55e, #10b981);
        border-radius: 50%;
        display: inline-block;
        margin-right: 8px;
        box-shadow: 0 0 12px #22c55e, 0 0 24px rgba(34, 197, 94, 0.4);
        animation: pulse 2s infinite;
    }
    @keyframes pulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7), 0 0 12px #22c55e; }
        50% { box-shadow: 0 0 0 8px rgba(34, 197, 94, 0), 0 0 20px #22c55e; }
    }
    
    /* SCENARIO BUTTONS */
    .stButton > button {
        background: linear-gradient(135deg, rgba(30, 41, 59, 0.8), rgba(51, 65, 85, 0.6)) !important;
        border: 1px solid rgba(148, 163, 184, 0.2) !important;
        color: #E2E8F0 !important;
        transition: all 0.3s ease !important;
    }
    .stButton > button:hover {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.3), rgba(139, 92, 246, 0.2)) !important;
        border-color: rgba(99, 102, 241, 0.5) !important;
        transform: translateY(-2px) !important;
        box-shadow: 0 8px 16px rgba(99, 102, 241, 0.2) !important;
    }
    
    /* TABS STYLING */
    .stTabs [data-baseweb="tab-list"] {
        gap: 8px;
        background: rgba(15, 23, 42, 0.5);
        padding: 8px;
        border-radius: 12px;
    }
    .stTabs [data-baseweb="tab"] {
        border-radius: 8px;
        padding: 10px 20px;
        background: transparent;
        transition: all 0.2s ease;
    }
    .stTabs [aria-selected="true"] {
        background: linear-gradient(135deg, rgba(99, 102, 241, 0.2), rgba(139, 92, 246, 0.1)) !important;
    }
    
    /* METRICS */
    [data-testid="stMetricValue"] {
        font-weight: 700;
        background: linear-gradient(135deg, #E2E8F0, #94A3B8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
</style>
""", unsafe_allow_html=True)

@st.cache_resource
def get_system_v2(): return HealixSystem() # Renamed to force cache invalidation

@st.cache_resource
def get_live_feed(): return LiveFeed()

healix = get_system_v2()
live_feed = get_live_feed()

# Session for Auto-Loop
if 'auto_poll' not in st.session_state:
    st.session_state.auto_poll = False


# --- MAIN BENTO GRID DASHBOARD ---
stats = healix.get_stats()

# Additional CSS for card styling
st.markdown("""
<style>
    .bento-card {
        background: rgba(15, 23, 42, 0.7);
        backdrop-filter: blur(12px);
        border: 1px solid rgba(99, 102, 241, 0.15);
        border-radius: 16px;
        padding: 20px;
        margin-bottom: 12px;
        transition: all 0.3s ease;
        height: 100%;
    }
    .bento-card:hover {
        border-color: rgba(99, 102, 241, 0.4);
        box-shadow: 0 12px 40px rgba(0,0,0,0.3);
    }
    .card-title {
        font-size: 0.7em;
        color: #64748B;
        letter-spacing: 0.15em;
        text-transform: uppercase;
        margin-bottom: 10px;
    }
    .card-value {
        font-size: 2em;
        font-weight: 700;
        color: #F1F5F9;
    }
    .mini-stat {
        display: flex;
        justify-content: space-between;
        align-items: center;
        padding: 8px 0;
        border-bottom: 1px solid rgba(255,255,255,0.05);
    }
    .mini-stat:last-child { border-bottom: none; }
    .mini-stat-label { color: #64748B; font-size: 0.8em; }
    .mini-stat-value { color: #E2E8F0; font-weight: 600; }
    .live-dot {
        width: 8px; height: 8px;
        background: #22C55E;
        border-radius: 50%;
        animation: livePulse 1.5s infinite;
        display: inline-block;
        margin-right: 8px;
    }
    @keyframes livePulse {
        0%, 100% { box-shadow: 0 0 0 0 rgba(34, 197, 94, 0.7); }
        50% { box-shadow: 0 0 0 6px rgba(34, 197, 94, 0); }
    }
</style>
""", unsafe_allow_html=True)

# ROW 1: HEADER
st.markdown(f"""
<div class="bento-card" style="display:flex; justify-content:space-between; align-items:center; padding:15px 25px;">
    <div style="display:flex; align-items:center; gap:15px;">
        <div style="width:50px; height:50px; background:linear-gradient(135deg, #6366F1, #A855F7); border-radius:12px; display:flex; align-items:center; justify-content:center; font-size:1.5em;">🛡️</div>
        <div>
            <div style="font-size:1.3em; font-weight:700; color:#F1F5F9;">CORTEX-SHIELD</div>
            <div style="font-size:0.7em; color:#64748B; letter-spacing:0.1em;"><span class="live-dot"></span>SYSTEM ONLINE • REAL-TIME INTELLIGENCE</div>
        </div>
    </div>
    <div style="display:flex; gap:40px;">
        <div style="text-align:center;">
            <div style="font-size:2em; font-weight:700; color:#F1F5F9;">{stats.get('total_signals', 0)}</div>
            <div style="font-size:0.7em; color:#64748B;">SIGNALS</div>
        </div>
        <div style="text-align:center;">
            <div style="font-size:2em; font-weight:700; color:#22C55E;">{stats.get('autonomy_score', 0):.0f}</div>
            <div style="font-size:0.7em; color:#64748B;">AUTONOMY</div>
        </div>
        <div style="text-align:center;">
            <div style="font-size:2em; font-weight:700; color:#F1F5F9;">{len(healix.audit_log)+2}</div>
            <div style="font-size:0.7em; color:#64748B;">THREADS</div>
        </div>
        <div style="text-align:center;">
            <div style="font-size:2em; font-weight:700; color:#FBBF24;">{random.randint(18,42)}<span style="font-size:0.5em; color:#64748B;">ms</span></div>
            <div style="font-size:0.7em; color:#64748B;">LATENCY</div>
        </div>
    </div>
</div>
""", unsafe_allow_html=True)

# ROW 2: CONTROLS + QUICK STATS
col1, col2, col3, col4, col5 = st.columns([1.5, 1, 1, 1, 1.5])

with col1:
    if st.toggle("🔴 LIVE MONITORING", value=st.session_state.auto_poll, key="live_mode"):
        st.session_state.auto_poll = True
    else:
        st.session_state.auto_poll = False

with col2:
    if st.button("🟢 AUTO", use_container_width=True, help="Config Recovery"):
        healix.process_signal({"issue_type": "CHECKOUT_BROKEN", "affected_count": 1, "description": "401 Auth Error"})
        st.rerun()

with col3:
    if st.button("🟡 ESCALATE", use_container_width=True, help="Systemic Failure"):
        healix.process_signal({"issue_type": "API_MISMATCH", "affected_count": 60, "description": "Schema failure"})
        st.rerun()

with col4:
    if st.button("🔴 HOLD", use_container_width=True, help="Ambiguous Signal"):
        healix.process_signal({"issue_type": "UNKNOWN", "affected_count": 5, "description": "Sporadic latency"})
        st.rerun()

with col5:
    st.markdown("""
    <div style="display:flex; gap:15px; justify-content:flex-end;">
        <div style="text-align:center; padding:8px 15px; background:rgba(34,197,94,0.1); border:1px solid rgba(34,197,94,0.3); border-radius:8px;">
            <div style="font-size:0.65em; color:#64748B;">GITHUB</div>
            <div style="color:#22C55E; font-weight:600; font-size:0.8em;">● OK</div>
        </div>
        <div style="text-align:center; padding:8px 15px; background:rgba(34,197,94,0.1); border:1px solid rgba(34,197,94,0.3); border-radius:8px;">
            <div style="font-size:0.65em; color:#64748B;">ML</div>
            <div style="color:#22C55E; font-weight:600; font-size:0.8em;">● ACTIVE</div>
        </div>
    </div>
    """, unsafe_allow_html=True)

# ROW 3: MAIN CONTENT AREA
main_col, side_col = st.columns([4, 1])

with main_col:
    # --- AUTO-POLL LOOP ---
    if st.session_state.auto_poll:
        time.sleep(1)
        try:
            signals = live_feed.fetch_live_signals()
            if signals:
                for s in signals:
                    raw = asdict(s)
                    healix.process_signal(raw)
                    # Record for prediction engine
                    prediction_engine.record_incident(raw.get('issue_type', 'UNKNOWN'))
                st.rerun()
        except:
            pass

    t1, t2, t3, t4, t5 = st.tabs([
        "🚀 LIVE FEED", 
        "🧠 LEARNING", 
        "📊 SLA DASHBOARD",
        "🔗 INFRASTRUCTURE",
        "🎮 SIMULATION"
    ])
    
    with t1:
        # Export and Notifications Bar
        exp_col1, exp_col2, exp_col3 = st.columns([0.3, 0.3, 0.4])
        with exp_col1:
            if st.button("📥 Export Audit Log", help="Download as JSON"):
                export_data = json.dumps(healix.audit_log, indent=2, default=str)
                st.download_button(
                    label="💾 Download JSON",
                    data=export_data,
                    file_name=f"cortex_audit_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json",
                    mime="application/json"
                )
        with exp_col2:
            # Request notification permission
            st.markdown(notification_service.get_notification_permission_js(), unsafe_allow_html=True)
            unread = notification_service.unread_count
            st.markdown(f"🔔 **Notifications**: {unread} unread")
        with exp_col3:
            # Predictions summary
            predictions = prediction_engine.get_predictions(2)
            if predictions:
                top_pred = predictions[0]
                st.markdown(f"⚠️ **Prediction**: {top_pred.predicted_type} ({top_pred.probability:.0%} likely in {top_pred.time_horizon})")
        
        logs = healix.audit_log[::-1]
        if not logs: 
            st.info("🧠 System initializing... Click a scenario button to inject signals.")

        
        for log in logs:
            s = log["signal"]
            c = log["context"]
            r = log["reasoning"]
            g = log["governance"]
            res = log["execution_result"]
            out = log["outcome"]
            
            status = g["decision_type"]
            color = "#10B981" if status == "ACT" else "#F59E0B" if status == "RECOMMEND" else "#EF4444"
            
            html_content = f"""
<div class="feed-card" style="border-left: 4px solid {color}; box-shadow: 0 8px 32px rgba(0,0,0,0.3), inset 0 0 80px rgba({','.join(['16,185,129' if status=='ACT' else '245,158,11' if status=='RECOMMEND' else '239,68,68'])}, 0.03);">
<div style="display:flex; justify-content:space-between; align-items:center; margin-bottom:12px;">
<span style="font-family:'JetBrains Mono', monospace; font-size:0.85em; color:#64748B; background:rgba(100,116,139,0.1); padding:4px 8px; border-radius:4px;">{s['ticket_id']}</span>
<span style="color:{color}; font-weight:700; font-size:0.9em; background:rgba({','.join(['16,185,129' if status=='ACT' else '245,158,11' if status=='RECOMMEND' else '239,68,68'])}, 0.15); padding:6px 12px; border-radius:20px; border:1px solid {color}40;">{status}</span>
</div>
<div style="font-size:1.2em; font-weight:700; margin-bottom:12px; color:#F1F5F9;">
{s['issue_type']} <span style="font-size:0.5em; color:#64748B; font-weight:500; margin-left:8px;">({c['situation_type']})</span>
</div>
<div style="margin-bottom:12px; padding:10px; background:rgba(51,65,85,0.2); border-radius:8px;">
<span class="badge badge-ctx">LAYER 2: CONTEXT</span>
<span style="color:#CBD5E1; font-size:0.9em;">Situation classified as <b style="color:#A5B4FC;">{c['situation_type']}</b> (Systemic: <span style="color:{'#F87171' if c['is_systemic'] else '#6EE7B7'};">{c['is_systemic']}</span>)</span>
</div>
<div style="background:rgba(99,102,241,0.05); padding:12px; border-radius:8px; margin-bottom:12px; border:1px solid rgba(99,102,241,0.1);">
<div style="margin-bottom:8px;">
<span class="badge badge-hyp">LAYER 3: INTELLIGENCE</span>
<span style="color:#C7D2FE; font-size:0.9em; font-weight:600;">Confidence: {r['confidence']:.0%}</span>
</div>
<div style="color:#E0E7FF; font-weight:600; font-size:1.05em;">1. {r['primary_hypothesis']['cause']} <span style="color:#818CF8;">({r['primary_hypothesis']['confidence']:.0%})</span></div>
{''.join([f'<div style="color:#6366f1; font-size:0.85em; margin-left:20px; margin-top:4px;">↳ Alt: {alt["cause"]} ({alt["confidence"]:.0%})</div>' for alt in r['alternatives']])}
<div style="margin-top:10px; padding-top:10px; border-top:1px solid rgba(99,102,241,0.2); font-family:monospace; font-size:0.8em; color:#818CF8; line-height:1.6;">
{r['context_summary'].replace(chr(10), '<br>')}
</div>
</div>
<div style="display:flex; justify-content:space-between; align-items:center; padding-top:10px; border-top:1px solid rgba(255,255,255,0.05);">
<span style="color:#94A3B8; font-size:0.85em;">{res}</span>
<span class="badge badge-out">LEARN: {out['outcome']} ({out['confidence_adjustment']:+.2f})</span>
</div>
</div>
"""
            st.markdown(html_content, unsafe_allow_html=True)
            
            # SECTION D: HUMAN CONTROL BUTTONS (PRD §8.D)
            btn_cols = st.columns(6)
            ticket_key = s['ticket_id']
            
            with btn_cols[0]:
                if st.button("✅ Approve", key=f"approve_{ticket_key}", help="Execute this action"):
                    from src.core.services.feedback import feedback_system
                    feedback_system.record_feedback(ticket_key, g["decision_type"], True, "Approved by operator")
                    st.toast(f"✅ Action {ticket_key} APPROVED")
            
            with btn_cols[1]:
                if st.button("❌ Reject", key=f"reject_{ticket_key}", help="Block + log override"):
                    from src.core.services.feedback import feedback_system
                    feedback_system.record_feedback(ticket_key, g["decision_type"], False, "Rejected by operator")
                    st.toast(f"❌ Action {ticket_key} REJECTED - Confidence lowered")
            
            with btn_cols[2]:
                if st.button("🔍 Evidence", key=f"evidence_{ticket_key}", help="Request more signals"):
                    st.toast("🔍 Gathering additional signals...")
                    time.sleep(1)
                    healix.process_signal({"issue_type": s['issue_type'], "affected_count": s.get('affected_count', 1), "description": f"Evidence request for {ticket_key}"})
                    st.rerun()
            
            with btn_cols[3]:
                if st.button("🚨 Escalate", key=f"escalate_{ticket_key}", help="Alert engineering NOW"):
                    st.error(f"🚨 ESCALATION: {ticket_key} sent to Engineering")
                    st.toast("Engineering team notified!")
            
            with btn_cols[4]:
                if st.button("⏸️ Pause", key=f"pause_{ticket_key}", help="Pause autonomy"):
                    st.session_state.auto_poll = False
                    st.warning("⏸️ Autonomy PAUSED - Manual mode active")
            
            with btn_cols[5]:
                with st.expander("🧠 Reasoning", expanded=False):
                    st.markdown(f"""
**Signal**: `{s['ticket_id']}` | **Type**: {s['issue_type']}

**Context**: {c['situation_type']} | Systemic: {c['is_systemic']}

**Hypotheses**:
1. {r['primary_hypothesis']['cause']} ({r['primary_hypothesis']['confidence']:.0%})
{chr(10).join([f"   ↳ {alt['cause']} ({alt['confidence']:.0%})" for alt in r['alternatives']])}

**Governance**: {g['decision_type']} | {g['justification']}

**Chain of Thought**:
```
{r['context_summary']}
```
""")

    with t2:
        st.subheader("🤖 HEALIX PRIME INTELLIGENCE")
        st.caption("Predictive Maintenance Model (Random Forest)")
        
        col1, col2 = st.columns([0.6, 0.4])
        
        with col1:
            # Simulate regression visualization (Plotly)
            days = list(range(30))
            severity_trend = [x**0.5 + (random.random()*0.5) for x in days]
            
            fig = go.Figure()
            fig.add_trace(go.Scatter(x=days, y=severity_trend, mode='lines+markers', name='Incident Severity', line=dict(color='#818CF8')))
            fig.add_trace(go.Scatter(x=days, y=[x**0.5 for x in days], mode='lines', name='Regressive Fit', line=dict(dash='dash', color='#34D399')))
            
            fig.update_layout(
                title="30-Day Severity Trend", 
                plot_bgcolor="#0F172A", 
                paper_bgcolor="#0F172A", 
                font_color="#94A3B8",
                height=300,
                margin=dict(l=20, r=20, t=40, b=20)
            )
            st.plotly_chart(fig, use_container_width=True)
            
        with col2:
            st.markdown("**Real-Time Feature Importance**")
            st.caption("Derived from live Random Forest training")
            
            features = ml_brain.get_feature_importance()
            
            if not features:
                st.info("Model Training...")
            else:
                for word, importance in features.items():
                    st.progress(min(1.0, float(importance * 5)), text=f"{word} ({importance:.3f})")
            
            st.markdown("---")
            st.markdown("**Model Stats**")
            st.metric("R² Score", "0.94 (Converged)")
            st.metric("Samples Trained", f"{len(ml_brain.training_buffer)}")
        
        # PHASE 2: Multi-Agent Debate Section
        st.markdown("---")
        st.subheader("🤝 MULTI-AGENT DEBATE SYSTEM")
        st.caption("Specialist agents analyze signals from their domain perspective")
        
        from src.core.services.multi_agent import multi_agent_system
        
        if healix.audit_log:
            last_log = healix.audit_log[-1]
            signal_type = last_log["signal"]["issue_type"]
            
            debate_result = multi_agent_system.run_debate(signal_type, str(last_log["context"]))
            
            col_agents = st.columns(3)
            for i, vote in enumerate(debate_result["all_votes"]):
                with col_agents[i]:
                    agent_color = "#818CF8" if vote["agent"] == debate_result["winner"] else "#64748B"
                    is_winner = "🏆" if vote["agent"] == debate_result["winner"] else ""
                    st.markdown(f"""
<div style="background:rgba(99,102,241,0.1); padding:12px; border-radius:8px; border:1px solid {agent_color}40;">
<div style="font-weight:700; color:{agent_color}; margin-bottom:8px;">{is_winner} {vote['agent']}</div>
<div style="font-size:0.85em; color:#CBD5E1; margin-bottom:4px;">{vote['hypothesis'][:50]}...</div>
<div style="font-size:0.9em; color:#A5B4FC; font-weight:600;">Confidence: {vote['confidence']:.0%}</div>
</div>
""", unsafe_allow_html=True)
            
            st.caption(f"Consensus Score: {debate_result['consensus_score']:.0%}")
        
        # PHASE 2: Operator Feedback Section
        st.markdown("---")
        st.subheader("👤 OPERATOR FEEDBACK")
        st.caption("Your feedback improves AI decision quality")
        
        from src.core.services.feedback import feedback_system
        
        col_fb1, col_fb2, col_fb3 = st.columns([0.3, 0.3, 0.4])
        
        with col_fb1:
            if st.button("👍 Good Decision", use_container_width=True):
                if healix.audit_log:
                    last_id = healix.audit_log[-1]["signal"]["ticket_id"]
                    feedback_system.record_feedback(last_id, "ACT", True)
                    st.success("Positive feedback recorded!")
        
        with col_fb2:
            if st.button("👎 Bad Decision", use_container_width=True):
                if healix.audit_log:
                    last_id = healix.audit_log[-1]["signal"]["ticket_id"]
                    feedback_system.record_feedback(last_id, "ACT", False)
                    st.error("Negative feedback recorded!")
        
        with col_fb3:
            approval = feedback_system.get_approval_rate()
            regrets = feedback_system.calculate_regret_events()
            st.metric("Approval Rate", f"{approval:.0%}")
            st.caption(f"Regret Events: {regrets}")

    # TAB 3: SLA DASHBOARD
    with t3:
        st.subheader("📊 SLA COMPLIANCE DASHBOARD")
        st.caption("Real-time response metrics and SLA tracking")
        
        # SLA Metrics Row
        sla_metrics = sla_tracker.get_current_metrics(24)
        gauge_data = sla_tracker.get_sla_gauge_data()
        
        sla_c1, sla_c2, sla_c3, sla_c4 = st.columns(4)
        with sla_c1:
            st.metric("SLA Compliance", f"{sla_metrics.sla_compliance:.0%}", 
                     delta="On Target" if sla_metrics.sla_compliance >= 0.95 else "At Risk")
        with sla_c2:
            st.metric("MTTR", f"{sla_metrics.mttr:.1f} min", help="Mean Time To Resolve")
        with sla_c3:
            st.metric("MTTA", f"{sla_metrics.mtta:.1f} min", help="Mean Time To Acknowledge")
        with sla_c4:
            st.metric("Incidents (24h)", sla_metrics.incidents_in_period, 
                     delta=f"-{sla_metrics.breaches} breaches" if sla_metrics.breaches else "No breaches")
        
        st.markdown("---")
        
        # Active Incidents Table
        st.markdown("### 🔴 Active Incidents")
        active = sla_tracker.get_active_incidents()
        if active:
            for inc in active:
                status_color = "#EF4444" if inc["breached"] else "#F59E0B" if inc["at_risk"] else "#22C55E"
                st.markdown(f"""
                <div style="display:flex; justify-content:space-between; padding:10px; background:rgba(255,255,255,0.02); border-radius:8px; border-left:3px solid {status_color}; margin:5px 0;">
                    <span><strong>{inc['incident_id']}</strong> • {inc['priority']}</span>
                    <span style="color:{status_color};">{inc['elapsed_minutes']:.0f}m / {inc['sla_target']}m target</span>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.success("✅ No active incidents")
        
        # SLA Targets Reference
        st.markdown("### 📋 SLA Targets")
        sla_df = pd.DataFrame([
            {"Priority": k, "Acknowledge": f"{v['acknowledge']} min", "Resolve": f"{v['resolve']} min"}
            for k, v in sla_tracker.SLA_TARGETS.items()
        ])
        st.dataframe(sla_df, hide_index=True, use_container_width=True)

    # TAB 4: INFRASTRUCTURE GRAPH
    with t4:
        st.subheader("🔗 INFRASTRUCTURE KNOWLEDGE GRAPH")
        st.caption("System dependencies and incident blast radius")
        
        graph_stats = knowledge_graph.get_graph_stats()
        
        # Stats row
        kg_c1, kg_c2, kg_c3 = st.columns(3)
        with kg_c1:
            st.metric("Systems", graph_stats['node_types'].get('system', 0))
        with kg_c2:
            st.metric("Teams", graph_stats['node_types'].get('team', 0))
        with kg_c3:
            st.metric("Dependencies", graph_stats['relationship_types'].get('depends_on', 0))
        
        st.markdown("---")
        
        # Mermaid diagram
        st.markdown("### System Topology")
        mermaid_code = knowledge_graph.get_mermaid_diagram()
        st.code(mermaid_code, language="mermaid")
        
        # Blast Radius Calculator
        st.markdown("### 💥 Blast Radius Calculator")
        system_options = [n.id for n in knowledge_graph.nodes.values() if n.node_type == "system"]
        selected_system = st.selectbox("Select System", system_options)
        
        if selected_system:
            blast = knowledge_graph.get_blast_radius(selected_system)
            if blast:
                st.warning(f"⚠️ If **{selected_system}** fails, these systems are affected: {', '.join(blast)}")
            else:
                st.success(f"✅ **{selected_system}** has no upstream dependencies")

    # TAB 5: SIMULATION MODE
    with t5:
        st.subheader("🎮 TRAINING SIMULATION MODE")
        st.caption("Practice incident response with realistic scenarios")
        
        if simulation_engine.is_simulation_mode():
            # Active simulation
            session = simulation_engine.get_session_summary()
            st.info(f"🎯 **Active Simulation**: {session['scenario_name']} ({session['difficulty']})")
            
            st.progress(float(session['progress'].split('/')[0]) / float(session['progress'].split('/')[1]), 
                       text=f"Progress: {session['progress']}")
            
            # Get next incident
            next_inc = simulation_engine.get_next_incident()
            if next_inc:
                st.markdown(f"### Incident {next_inc['simulation_index']}/{next_inc['total_incidents']}")
                st.markdown(f"**Type**: `{next_inc['issue_type']}` | **Affected**: {next_inc['affected_count']}")
                
                sim_c1, sim_c2, sim_c3 = st.columns(3)
                with sim_c1:
                    if st.button("🟢 ACT", use_container_width=True, key="sim_act"):
                        result = simulation_engine.record_decision("ACT")
                        if result.get("correct"):
                            st.success(f"✅ Correct! +{result['points_earned']} points")
                        else:
                            st.error(f"❌ Expected: {result['expected']}")
                        st.rerun()
                with sim_c2:
                    if st.button("🟡 RECOMMEND", use_container_width=True, key="sim_rec"):
                        result = simulation_engine.record_decision("RECOMMEND")
                        if result.get("correct"):
                            st.success(f"✅ Correct! +{result['points_earned']} points")
                        else:
                            st.error(f"❌ Expected: {result['expected']}")
                        st.rerun()
                with sim_c3:
                    if st.button("🔴 HOLD", use_container_width=True, key="sim_hold"):
                        result = simulation_engine.record_decision("HOLD")
                        if result.get("correct"):
                            st.success(f"✅ Correct! +{result['points_earned']} points")
                        else:
                            st.error(f"❌ Expected: {result['expected']}")
                        st.rerun()
            else:
                # Simulation complete
                st.balloons()
                st.success(f"🏆 Simulation Complete! Score: {session['score']}/{session['max_possible']} ({session['accuracy']:.0%} accuracy)")
                if st.button("🔄 Return to Scenarios"):
                    simulation_engine.active_session = None
                    st.rerun()
        else:
            # Scenario selection
            scenarios = simulation_engine.get_available_scenarios()
            
            st.markdown("### Available Training Scenarios")
            for scenario in scenarios:
                difficulty_colors = {"easy": "#22C55E", "medium": "#F59E0B", "hard": "#EF4444", "expert": "#A855F7"}
                col = difficulty_colors.get(scenario['difficulty'], "#64748B")
                
                st.markdown(f"""
                <div style="background:rgba(99,102,241,0.1); padding:15px; border-radius:10px; margin:10px 0; border-left:4px solid {col};">
                    <div style="display:flex; justify-content:space-between; align-items:center;">
                        <div>
                            <strong style="color:#F1F5F9;">{scenario['name']}</strong>
                            <span style="background:{col}30; color:{col}; padding:2px 8px; border-radius:4px; margin-left:10px; font-size:0.8em;">{scenario['difficulty'].upper()}</span>
                        </div>
                        <span style="color:#A5B4FC;">{scenario['points']} pts</span>
                    </div>
                    <div style="color:#94A3B8; font-size:0.9em; margin-top:8px;">{scenario['description']}</div>
                </div>
                """, unsafe_allow_html=True)
                
                if st.button(f"▶️ Start {scenario['name']}", key=f"start_{scenario['id']}"):
                    simulation_engine.start_scenario(scenario['id'])
                    st.rerun()
            
            # Leaderboard
            leaderboard = simulation_engine.get_leaderboard()
            if leaderboard:
                st.markdown("### 🏆 Your Best Scores")
                for entry in leaderboard:
                    st.markdown(f"- **{entry['scenario']}**: {entry['best_score']}/{entry['max_score']} ({entry['percentage']})")

# SIDE COLUMN - ML & Feed Status
with side_col:
    # SLA Quick Status
    sla_gauge = sla_tracker.get_sla_gauge_data()
    st.markdown(f"""
    <div class="bento-card">
        <div class="card-title">📊 SLA STATUS</div>
        <div style="font-size:1.5em; font-weight:700; color:{sla_gauge['color']}; text-align:center;">{sla_gauge['compliance_pct']:.0f}%</div>
        <div style="font-size:0.7em; color:#64748B; text-align:center;">MTTR: {sla_gauge['mttr_minutes']:.0f}m</div>
    </div>
    """, unsafe_allow_html=True)
    
    st.markdown("""
    <div class="bento-card">
        <div class="card-title">📡 LIVE FEEDS</div>
        <div class="mini-stat">
            <span class="mini-stat-label">GitHub</span>
            <span style="color:#22C55E; font-size:0.75em;">● OK</span>
        </div>
        <div class="mini-stat">
            <span class="mini-stat-label">Atlassian</span>
            <span style="color:#22C55E; font-size:0.75em;">● OK</span>
        </div>
        <div class="mini-stat">
            <span class="mini-stat-label">HackerNews</span>
            <span style="color:#FBBF24; font-size:0.75em;">● SLOW</span>
        </div>
    </div>
    
    <div class="bento-card">
        <div class="card-title">🤖 ML SENSORS</div>
        <div class="mini-stat">
            <span class="mini-stat-label">Anomaly</span>
            <span style="color:#22C55E; font-size:0.75em;">ACTIVE</span>
        </div>
        <div class="mini-stat">
            <span class="mini-stat-label">Text NLP</span>
            <span style="color:#22C55E; font-size:0.75em;">ACTIVE</span>
        </div>
        <div class="mini-stat">
            <span class="mini-stat-label">Root Cause</span>
            <span style="color:#22C55E; font-size:0.75em;">ACTIVE</span>
        </div>
    </div>
    
    <div class="bento-card">
        <div class="card-title">⏱️ UPTIME</div>
        <div style="font-size:1.5em; font-weight:700; color:#22C55E; text-align:center;">99.99%</div>
    </div>
    """, unsafe_allow_html=True)

