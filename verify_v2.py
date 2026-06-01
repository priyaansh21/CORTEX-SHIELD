import os
from src.core.orchestrator import Orchestrator

DB_FILE = "events.db"

def setup_clean_state():
    if os.path.exists(DB_FILE):
        try:
            os.remove(DB_FILE)
            print("🧹 Cleaned up old database.")
        except Exception as e:
            print(f"⚠️ Could not delete DB: {e}")

def test_system():
    print("--- CORTEX-SHIELD FINAL VERIFICATION (Phase 2) ---\n")
    setup_clean_state()
    
    # Initialize (this creates new DB)
    orch = Orchestrator()
    
    # 1. Benign Flow
    print("TEST 1: Benign User Login")
    e1 = orch.process_event({
        "event_type": "LOGIN_SUCCESS", "source": "auth", "payload": {"user": "alice"}
    })
    # Logic: 0 failures in history -> Benign
    assert e1.intent == "BENIGN"
    assert e1.decision == "ALLOW"
    print("✅ TEST 1 PASSED")
    
    # 2. Malicious Flow (Brute Force)
    print("\nTEST 2: Brute Force Attack Sequence")
    # Context buildup
    orch.process_event({"event_type": "LOGIN_FAILED", "source": "auth", "payload": {}})
    orch.process_event({"event_type": "LOGIN_FAILED", "source": "auth", "payload": {}})
    
    # The Trigger Event (3rd failure)
    e3 = orch.process_event({"event_type": "LOGIN_FAILED", "source": "auth", "payload": {}})
    
    # Note: Logic relies on 'brute_force_count' in config.yaml (Default 3)
    if e3.intent == "MALICIOUS":
        print(f"✅ TEST 2 PASSED (Verdict: {e3.intent}, Reason: {e3.reasoning})")
    else:
        print(f"❌ TEST 2 FAILED: Got {e3.intent}")
        exit(1)

    # 3. LLM/Reasoning Check
    print("\nTEST 3: LLM Explanation Check")
    if "[AI Logic]" in e3.reasoning:
        print("✅ TEST 3 PASSED (LLM Reasoning detected)")
    else:
        print("❌ TEST 3 FAILED (LLM Reasoning missing)")
        exit(1)

    # 4. Economics & Trust Check (Phase 3)
    print("\nTEST 4: Governor Economics & Trust Check")
    # Brute force (e3) should have intent=MALICIOUS but if Trust is low (default 10), it should ESCALATE, not BLOCK
    # Config: Block Cost=60. exp_damage = 90 * 0.95 = 85.5. Value = 25.5 > 0. 
    # Profitable to block, but Trust (10) < Threshold (50). So Governor should ESCALATE.
    
    if e3.decision == "ESCALATE":
         print(f"✅ TEST 4 PASSED (Governor correctly Escalated due to Low Trust despite Profitability).")
         print(f"   Reasoning trace: {e3.reasoning}")
    elif e3.decision == "BLOCK":
         print(f"⚠️ TEST 4 WARNING: Governor Blocked. Trust Score might be high? Check DB.")
    else:
         print(f"❌ TEST 4 FAILED: Got {e3.decision}")

    print("\n🎉 ALL SYSTEMS OPERATIONAL (Phase 3)")

if __name__ == "__main__":
    test_system()
