
from fastapi import FastAPI, HTTPException, Body
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
import time
import os

from src.core.healix_system import HealixSystem, SupportSignal
from src.core.live_feed import LiveFeed
from src.core.ml_model import ml_brain
from src.data.mock_tickets import generate_mock_ticket

# --- INIT ---
app = FastAPI(title="HEALIX V3 API", version="3.0.0")

# CORS (Allow Frontend)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# Core Systems
healix = HealixSystem()
live_feed = LiveFeed()

# Train ML on Startup
print("[SERVER] Initializing ML Cortex...")
ml_brain.train()

# --- MODELS ---
class PredictRequest(BaseModel):
    description: str

class HealRequest(BaseModel):
    ticket_id: str
    action_type: str

# --- ENDPOINTS ---

@app.get("/api/status")
def get_status():
    stats = healix.get_stats()
    return {
        "status": "OPERATIONAL",
        "agent_version": "v3.0-ML-ENHANCED",
        "ml_ready": ml_brain.is_trained,
        "stats": stats
    }

@app.get("/api/live-feed")
def get_live_feed_data():
    """Proxy GitHub Status to avoid CORS on client"""
    signals = live_feed.fetch_live_signals()
    # If empty, maybe ensure we return something?
    return {"signals": [asdict(s) for s in signals]}

@app.post("/api/predict")
def predict_severity(req: PredictRequest):
    """
    ML Endpoint: Predicts severity based on ticket description.
    Demonstrates "Intelligence" beyond rules.
    """
    result = ml_brain.predict(req.description)
    return result

@app.post("/api/inject/random")
def inject_random():
    """Injects a random mock ticket into the system"""
    ticket_data = generate_mock_ticket()
    signal = SupportSignal(**ticket_data)
    result = healix.process_signal(signal)
    return result

@app.get("/api/history")
def get_history():
    """Returns the action log"""
    # Convert logs to JSON serializable
    return healix.action_log

# --- SERVE FRONTEND (Build output) ---
# In production, we'd serve the 'dist' folder.
# For this setup, we assume 'healix-frontend/dist' exists after build.
if os.path.exists("healix-frontend/dist"):
    app.mount("/", StaticFiles(directory="healix-frontend/dist", html=True), name="static")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
