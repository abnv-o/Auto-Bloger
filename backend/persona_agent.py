import json
import sys
import psycopg2
import os
from dotenv import load_dotenv
from scraper import scrape_reddit, extract_signals
from llm import ask_groq

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))

def save_persona(niche_id, persona):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO personas (niche_id, persona_name, age_range, goals, frustrations, content_preferences)
        VALUES (%s, %s, %s, %s, %s, %s)
        RETURNING id
    """, (
        niche_id,
        persona["persona_name"],
        persona["age_range"],
        persona["goals"],
        persona["frustrations"],
        persona["content_preferences"]
    ))
    persona_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return persona_id

def get_niche_by_name(niche_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, niche_name, notes FROM niches WHERE niche_name = %s", (niche_name,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def run_persona_agent(niche_name):
    print("\n" + "="*50, flush=True)
    print("🧠 PERSONA BUILDER AGENT STARTING", flush=True)
    print(f"🎯 Niche: {niche_name}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Load niche from DB
    print("\n📂 PHASE 1: Loading Niche Data", flush=True)
    print("-"*40, flush=True)
    niche_row = get_niche_by_name(niche_name)
    if not niche_row:
        print(f"❌ Niche '{niche_name}' not found in database.", flush=True)
        print("💡 Run niche_agent.py first.", flush=True)
        return None

    niche_id = niche_row[0]
    print(f"   ✅ Found niche ID: {niche_id}", flush=True)

    # PHASE 2 — Deep Reddit scrape
    print("\n🔍 PHASE 2: Deep Audience Research", flush=True)
    print("-"*40, flush=True)
    posts = scrape_reddit(niche_name, limit=20)
    signals = extract_signals(posts, niche_name)

    raw_content = []
    for post in posts:
        raw_content.append({
            "title": post["title"],
            "text": post["text"],
            "score": post["score"],
            "subreddit": post["subreddit"]
        })

    # PHASE 3 — Build personas with Groq
    print("\n🤖 PHASE 3: Building Personas with AI", flush=True)
    print("-"*40, flush=True)

    prompt = f"""
You are an expert audience researcher building Ideal Customer Profiles for a blogging company.

Niche: {niche_name}

Here are the top Reddit posts from this niche's communities:

{json.dumps(raw_content[:15], indent=2)}

Based on this real audience data, create exactly 3 detailed personas grounded in what the data shows.

For each persona provide:
- persona_name: A realistic name and short label (e.g. "Sarah — The Overwhelmed Starter")
- age_range: Realistic age range (e.g. "24-32")
- situation: 2-3 sentences describing their current life situation
- goals: Their top 3 goals related to this niche
- frustrations: Their top 3 frustrations or pain points
- questions_they_ask: 3 real questions they would type into Google
- content_preferences: What type of content they prefer
- best_content_formats: List of formats that would work
- regional_context: US or EU focus and any cultural nuances

Return ONLY a valid JSON array of 3 persona objects. No extra text, no markdown fences.
"""

    print("   ⏳ Generating 3 personas...", flush=True)
    response = ask_groq(prompt, system_prompt="You are an expert audience researcher. Always respond with valid JSON only.")

    # PHASE 4 — Parse & Save
    print("\n💾 PHASE 4: Saving Personas to Database", flush=True)
    print("-"*40, flush=True)

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        personas = json.loads(clean)

        for i, persona in enumerate(personas, 1):
            print(f"\n   💾 Saving persona {i}: {persona['persona_name']}...", flush=True)
            persona_id = save_persona(niche_id, {
                "persona_name": persona["persona_name"],
                "age_range": persona["age_range"],
                "goals": json.dumps(persona["goals"]),
                "frustrations": json.dumps(persona["frustrations"]),
                "content_preferences": json.dumps({
                    "preferences": persona["content_preferences"],
                    "formats": persona["best_content_formats"],
                    "questions": persona["questions_they_ask"],
                    "regional_context": persona["regional_context"],
                    "situation": persona["situation"]
                })
            })
            print(f"   ✅ Saved with ID: {persona_id}", flush=True)

        print("\n" + "="*50, flush=True)
        print("✅ PERSONA AGENT COMPLETE", flush=True)
        print("="*50, flush=True)
        print(f"\n👥 3 PERSONAS BUILT FOR: {niche_name.upper()}", flush=True)

        for persona in personas:
            print(f"\n{'='*50}", flush=True)
            print(f"👤 {persona['persona_name']} | Age: {persona['age_range']}", flush=True)
            print(f"📍 {persona['situation']}", flush=True)
            print(f"🎯 Goals:", flush=True)
            for g in persona["goals"]:
                print(f"   → {g}", flush=True)
            print(f"😤 Frustrations:", flush=True)
            for f in persona["frustrations"]:
                print(f"   → {f}", flush=True)
            print(f"🔍 Googles:", flush=True)
            for q in persona["questions_they_ask"]:
                print(f"   → {q}", flush=True)
            print(f"📄 Content: {persona['content_preferences']}", flush=True)

        return personas

    except Exception as e:
        print(f"\n❌ Failed to parse AI response: {str(e)}", flush=True)
        print(f"Raw response: {response}", flush=True)
        return None

# --- MAIN ---
if __name__ == "__main__":
    niche = sys.argv[1] if len(sys.argv) > 1 else "personal finance"
    run_persona_agent(niche)