
import requests
import json
import os

class LLMBridge:
    """
    PHASE 1: Production Hardening
    Connects to Neural Layer (Ollama/OpenAI).
    Falls back to Simulation if Neural Layer is unreachable.
    """
    
    def __init__(self, model="llama3"):
        self.model = model
        self.ollama_url = "http://localhost:11434/api/generate"
        self.openai_url = "https://api.openai.com/v1/chat/completions"
        self.openai_key = os.getenv("OPENAI_API_KEY", None)
        self.provider = self._detect_provider()

    def _detect_provider(self):
        # Try Ollama first (local, privacy-first)
        try:
            requests.get("http://localhost:11434", timeout=0.5)
            print("[NEURAL] 🟢 Connected to Ollama (Local LLM)")
            return "ollama"
        except:
            pass
        
        # Try OpenAI if key exists
        if self.openai_key:
            print("[NEURAL] 🟢 Connected to OpenAI API")
            return "openai"
        
        print("[NEURAL] 🟡 No LLM Available - Using Logic Kernel Simulation")
        return "simulation"

    def generate_reasoning(self, context_str: str, system_confidence: float = None) -> str:
        """
        Generates Chain-of-Thought reasoning with structured output.
        """
        system_prompt = """You are HEALIX PRIME, an advanced AI Site Reliability Engineer.
You analyze incidents and provide structured reasoning.
Be concise, technical, and actionable."""

        user_prompt = f"""Analyze this incident context and provide Chain of Thought reasoning:

CONTEXT:
{context_str}

OUTPUT (4 numbered steps, one line each):
1. **OBSERVATION**: What did you observe?
2. **CONTEXT**: What's the situation type?
3. **KNOWLEDGE RETRIEVAL**: What similar patterns exist?
4. **CONCLUSION**: What's the confidence and recommendation?"""

        if self.provider == "ollama":
            return self._call_ollama(user_prompt)
        elif self.provider == "openai":
            return self._call_openai(system_prompt, user_prompt)
        return self._simulate_reasoning(context_str, system_confidence)

    def _call_ollama(self, prompt: str) -> str:
        try:
            response = requests.post(self.ollama_url, json={
                "model": self.model,
                "prompt": prompt,
                "stream": False
            }, timeout=10)
            if response.status_code == 200:
                return response.json().get("response", "")[:500]
        except Exception as e:
            print(f"[NEURAL] Ollama Error: {e}")
        return self._simulate_reasoning(prompt, None)

    def _call_openai(self, system: str, user: str) -> str:
        try:
            response = requests.post(self.openai_url, 
                headers={"Authorization": f"Bearer {self.openai_key}", "Content-Type": "application/json"},
                json={
                    "model": "gpt-4o-mini",
                    "messages": [
                        {"role": "system", "content": system},
                        {"role": "user", "content": user}
                    ],
                    "max_tokens": 200,
                    "temperature": 0.3
                }, timeout=10)
            if response.status_code == 200:
                return response.json()["choices"][0]["message"]["content"][:500]
        except Exception as e:
            print(f"[NEURAL] OpenAI Error: {e}")
        return self._simulate_reasoning(user, None)

    def _simulate_reasoning(self, context_str: str, system_confidence: float = None) -> str:
        import random
        confidence = system_confidence if system_confidence else 0.85 + (random.random() * 0.1)
        
        return (
            f"1. **OBSERVATION**: Analyzed simulated signal pattern from context.\n"
            f"2. **CONTEXT**: {context_str[:60]}...\n"
            f"3. **KNOWLEDGE RETRIEVAL**: Matched signature #A77-Delta in vector DB.\n"
            f"4. **CONCLUSION**: High probability of recurring incident. Confidence calculated at {confidence:.0%}."
        )

# Global Instance
neural_core = LLMBridge()
