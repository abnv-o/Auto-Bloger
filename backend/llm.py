import httpx
import os
from dotenv import load_dotenv

load_dotenv()

GROQ_API_KEY = os.getenv("GROQ_API_KEY")
GROQ_URL = "https://api.groq.com/openai/v1/chat/completions"

def ask_groq(prompt, system_prompt="You are an expert content strategist.", max_tokens=4000):
    print(f"\n🤖 Calling Groq AI...", flush=True)

    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json"
    }

    payload = {
        "model": "llama-3.3-70b-versatile",
        "messages": [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": prompt}
        ],
        "temperature": 0.7,
        "max_tokens": max_tokens
    }

    try:
        response = httpx.post(GROQ_URL, headers=headers, json=payload, timeout=60)
        data = response.json()
        result = data["choices"][0]["message"]["content"]
        print(f"   ✅ Response received", flush=True)
        return result
    except Exception as e:
        print(f"   ❌ Groq error: {str(e)}", flush=True)
        return None