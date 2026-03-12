import json
from config import BLOG_CONFIG
from llm import ask_groq
from db import get_niche_id, save_checklist_items

def run_seo_checklist():
    niche = BLOG_CONFIG["niche"]
    print("\n" + "="*50, flush=True)
    print("🔧 SEO CHECKLIST AGENT", flush=True)
    print(f"🎯 Blog: {BLOG_CONFIG['blog_name']} | {niche}", flush=True)
    print("="*50, flush=True)

    niche_id = get_niche_id(niche)
    if not niche_id:
        print("❌ Niche not found.", flush=True)
        return None

    prompt1 = f"""
Technical SEO pre-launch checklist for "{BLOG_CONFIG['blog_name']}" — a {niche} blog targeting {BLOG_CONFIG['target_region']}.

Cover ONLY these 4 categories:
1. Site Speed & Core Web Vitals
2. Schema Markup
3. URL Structure
4. Internal Linking Strategy

For each item:
- category: one of the 4 above
- item: specific actionable task (1 sentence)
- priority: (critical / high / medium / low)
- why: one sentence

Exactly 5 items per category (20 total).
Return ONLY valid JSON array. No extra text.
"""

    prompt2 = f"""
Technical SEO pre-launch checklist for "{BLOG_CONFIG['blog_name']}" — a {niche} blog targeting {BLOG_CONFIG['target_region']}.

Cover ONLY these 4 categories:
1. Google Search Console Setup
2. On-Page SEO Foundations
3. Mobile Optimization
4. Security & Trust Signals

For each item:
- category: one of the 4 above
- item: specific actionable task (1 sentence)
- priority: (critical / high / medium / low)
- why: one sentence

Exactly 5 items per category (20 total).
Return ONLY valid JSON array. No extra text.
"""

    print("\n🤖 Generating checklist batch 1/2...", flush=True)
    r1 = ask_groq(prompt1, system_prompt="You are a technical SEO expert. Always respond with valid JSON only.", max_tokens=4000)

    print("🤖 Generating checklist batch 2/2...", flush=True)
    r2 = ask_groq(prompt2, system_prompt="You are a technical SEO expert. Always respond with valid JSON only.", max_tokens=4000)

    try:
        items = json.loads(r1.strip().replace("```json","").replace("```","").strip()) + \
                json.loads(r2.strip().replace("```json","").replace("```","").strip())
        print(f"   ✅ {len(items)} items generated", flush=True)
    except Exception as e:
        print(f"   ❌ Parse failed: {str(e)}", flush=True)
        return None

    save_checklist_items(niche_id, items)

    # Summary
    print("\n" + "="*50, flush=True)
    print("✅ SEO CHECKLIST COMPLETE", flush=True)
    print("="*50, flush=True)

    cats = {}
    for item in items:
        cat = item["category"]
        if cat not in cats:
            cats[cat] = {"critical": [], "high": [], "medium": [], "low": []}
        cats[cat][item["priority"]].append(item["item"])

    for cat, p in cats.items():
        total = sum(len(v) for v in p.values())
        print(f"\n   📋 {cat} ({total} items)", flush=True)
        for it in p["critical"]:
            print(f"      🔴 {it[:80]}", flush=True)
        for it in p["high"][:1]:
            print(f"      🟡 {it[:80]}", flush=True)

    critical = sum(len(p["critical"]) for p in cats.values())
    print(f"\n   🔴 Critical: {critical} | 📝 Total: {len(items)}", flush=True)
    return items

if __name__ == "__main__":
    run_seo_checklist()