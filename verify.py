from src.core.orchestrator import Orchestrator

def test_system():
    print("--- CORTEX-SHIELD VERIFICATION ---\n")
    
    # 1. Benign Flow
    print("TEST 1: Benign User Login")
    orch1 = Orchestrator()
    e1 = orch1.process_event({
        "event_type": "LOGIN_SUCCESS",
        "source": "auth",
        "payload": {"user": "alice"}
    })
    assert e1.intent == "BENIGN"
    assert e1.decision == "ALLOW"
    print("✅ TEST 1 PASSED\n")
    
    # 2. Malicious Flow (Brute Force simulation)
    print("TEST 2: Brute Force Attack")
    orch2 = Orchestrator()
    # Fail 1
    orch2.process_event({
        "event_type": "LOGIN_FAILED", "source": "auth", "payload": {}
    })
    # Fail 2
    orch2.process_event({
        "event_type": "LOGIN_FAILED", "source": "auth", "payload": {}
    })
    # Fail 3
    e3 = orch2.process_event({
        "event_type": "LOGIN_FAILED", "source": "auth", "payload": {}
    })
    
    if e3.intent != "MALICIOUS":
        print(f"❌ TEST 2 FAILED: Expected MALICIOUS, got {e3.intent}")
        exit(1)
        
    assert e3.decision == "BLOCK"
    print("✅ TEST 2 PASSED\n")
    
    # 3. Restraint Flow (New Intsance to avoid Context Escalation from Test 2)
    print("TEST 3: Ambiguous/Sensitive Access (Restraint)")
    orch3 = Orchestrator()
    e_restraint = orch3.process_event({
        "event_type": "FILE_ACCESS", "source": "fs", "payload": {"filename": "secrets.txt"}
    })
    
    if e_restraint.decision != "ESCALATE":
        print(f"❌ TEST 3 FAILED: Expected ESCALATE, got {e_restraint.decision}")
        # Debug
        print(f"DEBUG: Intent={e_restraint.intent}, Decision={e_restraint.decision}, Conf={e_restraint.confidence}")
        print(f"DEBUG: History len={len(orch3.memory.events)}")
        exit(1)
        
    assert e_restraint.intent == "SUSPICIOUS"
    print("✅ TEST 3 PASSED\n")
    
    print("🎉 ALL SYSTEMS OPERATIONAL")

if __name__ == "__main__":
    test_system()
