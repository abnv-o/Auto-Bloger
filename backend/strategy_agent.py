import json
from config import BLOG_CONFIG
from llm import ask_groq
from db import (get_niche_id, get_personas_for_niche, save_pillar,
                save_cluster, get_pillars_for_niche)

def run_strategy_agent():
    niche = BLOG_CONFIG["niche"]
    print("\n" + "="*50, flush=True)
    print("📊 STRATEGY AGENT", flush=True)
    print(f"🎯 Niche: {niche}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Load niche + personas
    print("\n📂 PHASE 1: Loading Data", flush=True)
    print("-"*40, flush=True)
    niche_id = get_niche_id(niche)
    if not niche_id:
        print("❌ Niche not found. Run audience_agent.py first.", flush=True)
        return None

    personas = get_personas_for_niche(niche_id)
    if not personas:
        print("❌ No personas found. Run audience_agent.py first.", flush=True)
        return None

    print(f"   ✅ Niche ID: {niche_id}", flush=True)
    print(f"   ✅ {len(personas)} personas loaded", flush=True)

    # Check if pillars already exist
    existing_pillars = get_pillars_for_niche(niche_id)
    if existing_pillars:
        print(f"\n   ⚠️  {len(existing_pillars)} pillars already exist — skipping", flush=True)
        return existing_pillars

    persona_summary = [{"id": p[0], "name": p[1], "age": p[2], "goals": p[3]} for p in personas]

    # PHASE 2 — Generate pillars
    print("\n🤖 PHASE 2: Generating Pillar Topics", flush=True)
    print("-"*40, flush=True)

    pillar_prompt = f"""
You are a content strategist for "{BLOG_CONFIG['blog_name']}" — a {niche} blog for {BLOG_CONFIG['target_region']} audiences.

Blog tone: {BLOG_CONFIG['content_tone']}

Personas:
{json.dumps(persona_summary, indent=2)}

Create exactly {BLOG_CONFIG['pillar_count']} pillar topics. Each must:
- Address a core problem of the audience
- Be broad enough to support 10 sub-articles
- Have strong US/EU search demand

For each pillar:
- pillar_title: SEO-friendly guide title
- pillar_description: 2-3 sentences
- target_audience: which persona this serves (use persona name)
- estimated_monthly_searches: realistic number

Return ONLY a valid JSON array of {BLOG_CONFIG['pillar_count']} objects. No extra text.
"""

    response = ask_groq(pillar_prompt, system_prompt="You are an expert SEO content strategist. Always respond with valid JSON only.")

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        pillars = json.loads(clean)
        print(f"   ✅ {len(pillars)} pillars generated", flush=True)
    except Exception as e:
        print(f"   ❌ Failed to parse pillars: {str(e)}", flush=True)
        return None

    # PHASE 3 — Generate cluster articles per pillar
    print("\n📝 PHASE 3: Generating Content Clusters", flush=True)
    print("-"*40, flush=True)

    # map persona names to IDs
    persona_map = {p[1]: p[0] for p in personas}
    # cycle personas across pillars
    persona_list = [(p[0], p[1]) for p in personas]

    saved_pillars = []

    for i, pillar in enumerate(pillars, 1):
        print(f"\n   📌 [{i}/{len(pillars)}] {pillar['pillar_title'][:60]}", flush=True)

        pillar_id = save_pillar(niche_id, pillar)

        # assign a primary persona to this pillar
        assigned_persona_id = persona_list[i % len(persona_list)][0]
        assigned_persona_name = persona_list[i % len(persona_list)][1]

        cluster_prompt = f"""
You are building a content cluster for "{BLOG_CONFIG['blog_name']}".

Niche: {niche}
Pillar: {pillar['pillar_title']}
Primary persona: {assigned_persona_name}
Blog tone: {BLOG_CONFIG['content_tone']}
Target region: {BLOG_CONFIG['target_region']}

Generate exactly {BLOG_CONFIG['cluster_per_pillar']} supporting articles. Each must:
- Target a specific long-tail keyword (KD under 40)
- Directly support the pillar page
- Match the persona's questions and needs
- Be distinct from other articles

For each article:
- article_title: specific SEO title
- article_type: (how-to / listicle / case-study / comparison / FAQ / beginner-guide / deep-dive)
- target_keyword: exact long-tail keyword (3-5 words)
- search_intent: (informational / commercial / transactional)
- word_count_target: 800-3000
- priority: (high / medium / low)

Return ONLY a valid JSON array of {BLOG_CONFIG['cluster_per_pillar']} objects. No extra text.
"""

        cluster_response = ask_groq(cluster_prompt, system_prompt="You are an expert SEO content strategist. Always respond with valid JSON only.")

        try:
            clean = cluster_response.strip().replace("```json", "").replace("```", "").strip()
            articles = json.loads(clean)

            saved_count = 0
            for article in articles:
                save_cluster(pillar_id, assigned_persona_id, article)
                saved_count += 1

            print(f"   ✅ {saved_count} articles saved (persona: {assigned_persona_name})", flush=True)
            pillar["id"] = pillar_id
            saved_pillars.append(pillar)

        except Exception as e:
            print(f"   ❌ Cluster parse failed: {str(e)}", flush=True)

    # Summary
    print("\n" + "="*50, flush=True)
    print("✅ STRATEGY AGENT COMPLETE", flush=True)
    print("="*50, flush=True)

    total = len(saved_pillars) * BLOG_CONFIG['cluster_per_pillar']
    print(f"\n   📌 Pillars: {len(saved_pillars)}", flush=True)
    print(f"   📝 Cluster articles: {total}", flush=True)
    print(f"   📈 Total content pieces: {total + len(saved_pillars)}", flush=True)

    return saved_pillars

if __name__ == "__main__":
    run_strategy_agent()