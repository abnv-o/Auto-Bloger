import json
from config import BLOG_CONFIG
from scraper import scrape_reddit, extract_signals
from llm import ask_groq
from db import save_niche, save_persona, get_niche_by_name, get_personas_for_niche

def run_audience_agent():
    niche = BLOG_CONFIG["niche"]
    print("\n" + "="*50, flush=True)
    print("👥 AUDIENCE RESEARCH AGENT", flush=True)
    print(f"🎯 Niche: {niche}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Save niche (deduplication handled in db.py)
    print("\n📂 PHASE 1: Setting Up Niche", flush=True)
    print("-"*40, flush=True)
    niche_id = save_niche(
        niche_name=niche,
        demand_score=0,
        competition_level="pending",
        estimated_rpm="pending",
        notes=f"Blog: {BLOG_CONFIG['blog_name']} | Region: {BLOG_CONFIG['target_region']}"
    )

    # Check if personas already exist
    existing_personas = get_personas_for_niche(niche_id)
    if existing_personas:
        print(f"\n   ⚠️  {len(existing_personas)} personas already exist — skipping research", flush=True)
        print(f"   💡 Delete personas table rows to regenerate", flush=True)
        return niche_id, existing_personas

    # PHASE 2 — Reddit scraping
    print("\n🔍 PHASE 2: Reddit Audience Research", flush=True)
    print("-"*40, flush=True)
    posts = scrape_reddit(niche, limit=20)
    signals = extract_signals(posts, niche)

    raw_content = [{"title": p["title"], "text": p["text"], "score": p["score"], "subreddit": p["subreddit"]} for p in posts]

    # PHASE 3 — Build personas
    print("\n🤖 PHASE 3: Building Personas", flush=True)
    print("-"*40, flush=True)

    prompt = f"""
You are an expert audience researcher building Ideal Customer Profiles for a blog called "{BLOG_CONFIG['blog_name']}".

Blog niche: {niche}
Target region: {BLOG_CONFIG['target_region']}
Content tone: {BLOG_CONFIG['content_tone']}

Here are the top Reddit posts from this niche's communities (real data):
{json.dumps(raw_content[:15], indent=2)}

Based on this real data, create exactly 3 detailed personas. Each must be grounded in what the data shows.

For each persona provide:
- persona_name: Realistic name + label (e.g. "Sarah — The Overwhelmed Starter")
- age_range: e.g. "24-32"
- situation: 2-3 sentences about their current life situation
- goals: top 3 goals (array)
- frustrations: top 3 frustrations (array)
- questions_they_ask: 3 real Google search queries (array)
- content_preferences: what content style they prefer
- best_content_formats: list of formats (array)
- regional_context: US or EU focus and cultural notes

Return ONLY a valid JSON array of 3 personas. No extra text.
"""

    print("   ⏳ Generating 3 personas...", flush=True)
    response = ask_groq(prompt, system_prompt="You are an expert audience researcher. Always respond with valid JSON only.")

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        personas = json.loads(clean)
    except Exception as e:
        print(f"   ❌ Failed to parse personas: {str(e)}", flush=True)
        return niche_id, []

    # PHASE 4 — Save personas
    print("\n💾 PHASE 4: Saving Personas", flush=True)
    print("-"*40, flush=True)

    for i, persona in enumerate(personas, 1):
        print(f"   💾 Saving: {persona['persona_name']}...", flush=True)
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
        print(f"   ✅ Saved ID: {persona_id}", flush=True)

    # Print summary
    print("\n" + "="*50, flush=True)
    print("✅ AUDIENCE AGENT COMPLETE", flush=True)
    print("="*50, flush=True)

    for persona in personas:
        print(f"\n   👤 {persona['persona_name']} | {persona['age_range']}", flush=True)
        print(f"   📍 {persona['situation'][:100]}...", flush=True)
        for g in persona["goals"]:
            print(f"      → {g}", flush=True)

    saved_personas = get_personas_for_niche(niche_id)
    return niche_id, saved_personas

if __name__ == "__main__":
    run_audience_agent()