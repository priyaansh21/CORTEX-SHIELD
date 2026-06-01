import time
import random
import requests
import sys

# CONFIG: Point this to your server
API_URL = "http://localhost:8001/api/inject"
DELAY = 1.0  # Seconds between events

# The list of events the User asked for in config
EVENTS = [
    "LOGIN_SUCCESS", "LOGIN_FAILED", "FILE_ACCESS", "SYSTEM_UPDATE",
    "SQL_INJECTION_ATTEMPT", "RANSOMWARE_PATTERN", "UNUSUAL_ADMIN_LOGIN",
    "DATA_EXFILTRATION", "PORT_SCAN", "DDOS_ATTEMPT"
]

def run_simulation():
    print(f"🚀 STARTING CORTEX-SHIELD NETWORK ATTACK SIMULATION")
    print(f"📡 TARGET: {API_URL}")
    print("------------------------------------------------")

    count = 0
    try:
        while True:
            # 1. Pick a random event
            event_type = random.choice(EVENTS)
            
            # 2. Simulate Payload
            payload = {
                "ip": f"192.168.1.{random.randint(2, 254)}",
                "user": random.choice(["admin", "guest", "system", "unknown"]),
                "timestamp": time.time()
            }

            # 3. Send to API
            try:
                # Print "Injecting..." without newline to show status on same line
                print(f"[{count}] Sending {event_type}...", end=" ", flush=True)
                
                response = requests.post(API_URL, json={
                    "event_type": event_type,
                    "source": "red_team_script",
                    "payload": payload
                }, timeout=2) # 2s timeout
                
                if response.status_code == 200:
                    data = response.json()
                    decision = data.get("decision", "UNKNOWN")
                    # Visual feedback with emojis
                    if decision == "BLOCK": 
                        print(f"❌ BLOCKED by Firewall")
                    elif decision == "ESCALATE": 
                        print(f"⚠️ FLAGGED for Review")
                    else: 
                        print(f"✅ ALLOWED")
                else:
                    print(f"Error: {response.status_code}")

            except requests.exceptions.ConnectionError:
                print("\n⛔ CONNECTION FAILED. Is the CORTEX Server (v3) running?")
                print("   Run 'server.py' or 'START_CORTEX.bat' first.")
                time.sleep(2)
            except Exception as e:
                print(f"\nError: {e}")
            
            count += 1
            time.sleep(DELAY)

    except KeyboardInterrupt:
        print("\n🛑 Simulation Stopped.")

if __name__ == "__main__":
    run_simulation()
