import json
from datetime import date, timedelta
from config import BLOG_CONFIG
from llm import ask_groq
from db import (get_niche_id, get_clusters_for_niche, get_pillars_for_niche,
                save_calendar_entry, save_pillar_calendar_entry)

def run_calendar_agent(start_date=None):
    niche = BLOG_CONFIG["niche"]
    posts_per_week = BLOG_CONFIG["publishing_cadence"]

    print("\n" + "="*50, flush=True)
    print("📅 EDITORIAL CALENDAR AGENT", flush=True)
    print(f"🎯 Niche: {niche}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Load data
    print("\n📂 PHASE 1: Loading Data", flush=True)
    print("-"*40, flush=True)
    niche_id = get_niche_id(niche)
    clusters = get_clusters_for_niche(niche_id)
    pillars = get_pillars_for_niche(niche_id)

    if not clusters:
        print("❌ No clusters found.", flush=True)
        return None

    print(f"   ✅ {len(pillars)} pillars loaded", flush=True)
    print(f"   ✅ {len(clusters)} clusters loaded", flush=True)

    # PHASE 2 — AI strategy
    print("\n🤖 PHASE 2: Generating Schedule Strategy", flush=True)
    print("-"*40, flush=True)

    pillar_summary = [{"title": p[1], "audience": p[2]} for p in pillars]
    cluster_sample = [{"title": c[1], "type": c[2], "priority": c[6]} for c in clusters[:20]]

    prompt = f"""
You are an editorial calendar strategist for "{BLOG_CONFIG['blog_name']}".

Publishing {posts_per_week} posts/week over {BLOG_CONFIG['calendar_months']} months.

Pillars: {json.dumps(pillar_summary, indent=2)}
Sample articles: {json.dumps(cluster_sample, indent=2)}

Create a strategy with:
- strategy_summary: 2-3 sentences
- month_themes: array of {BLOG_CONFIG['calendar_months']} objects with month_number and theme
- publishing_notes: 3 key rules

Return ONLY valid JSON. No extra text.
"""

    response = ask_groq(prompt, system_prompt="You are an editorial calendar expert. Always respond with valid JSON only.")

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        strategy = json.loads(clean)
        print(f"   ✅ Strategy: {strategy.get('strategy_summary', '')[:100]}", flush=True)
    except:
        strategy = {"month_themes": [{"month_number": i, "theme": f"Month {i}"} for i in range(1, 7)]}

    # PHASE 3 — Build schedule slots
    print("\n📅 PHASE 3: Building Schedule", flush=True)
    print("-"*40, flush=True)

    if not start_date:
        today = date.today()
        days_ahead = 7 - today.weekday()
        start_date = today + timedelta(days=days_ahead)

    print(f"   📅 Start: {start_date} | Cadence: Mon/Wed/Fri", flush=True)

    publish_days = [0, 2, 4]
    slots = []
    current = start_date
    weeks_needed = (len(clusters) + len(pillars)) // posts_per_week + 2

    for week in range(weeks_needed):
        for day in publish_days:
            slots.append({
                "date": current + timedelta(days=day),
                "week": week + 1,
                "month": min((week // 4) + 1, BLOG_CONFIG['calendar_months'])
            })
        current += timedelta(weeks=1)

    # build queue
    high = [c for c in clusters if c[6] == "high"]
    medium = [c for c in clusters if c[6] == "medium"]
    low = [c for c in clusters if c[6] == "low"]

    pillar_queue = list(pillars)
    cluster_queue = high + medium + low
    content_queue = []
    count = 0

    for cluster in cluster_queue:
        content_queue.append({"type": "cluster", "data": cluster})
        count += 1
        if count % 4 == 0 and pillar_queue:
            content_queue.append({"type": "pillar", "data": pillar_queue.pop(0)})

    for p in pillar_queue:
        content_queue.append({"type": "pillar", "data": p})

    # PHASE 4 — Save
    print("\n💾 PHASE 4: Saving Calendar", flush=True)
    print("-"*40, flush=True)

    saved = 0
    monthly = {}

    for i, content in enumerate(content_queue):
        if i >= len(slots):
            break
        slot = slots[i]
        month = slot["month"]
        if month not in monthly:
            monthly[month] = {"clusters": 0, "pillars": 0}

        if content["type"] == "cluster":
            result = save_calendar_entry(content["data"][0], slot["date"], slot["week"], slot["month"])
            if result:
                monthly[month]["clusters"] += 1
                saved += 1
        else:
            result = save_pillar_calendar_entry(content["data"][0], slot["date"], slot["week"], slot["month"])
            if result:
                monthly[month]["pillars"] += 1
                saved += 1

    print(f"   ✅ {saved} entries saved", flush=True)

    # Summary
    print("\n" + "="*50, flush=True)
    print("✅ CALENDAR COMPLETE", flush=True)
    print("="*50, flush=True)

    month_themes = {m["month_number"]: m["theme"] for m in strategy.get("month_themes", [])}

    for m in sorted(monthly.keys()):
        d = monthly[m]
        print(f"\n   📆 Month {m} — {month_themes.get(m, '')}", flush=True)
        print(f"      {d['clusters']} articles + {d['pillars']} pillars = {d['clusters']+d['pillars']} total", flush=True)

    print(f"\n   📊 Total scheduled: {saved}", flush=True)
    return monthly

if __name__ == "__main__":
    run_calendar_agent()