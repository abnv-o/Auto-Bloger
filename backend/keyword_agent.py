import json
import time
from config import BLOG_CONFIG
from llm import ask_groq
from db import get_niche_id, get_clusters_for_niche, update_cluster_keyword

def run_keyword_agent():
    niche = BLOG_CONFIG["niche"]
    print("\n" + "="*50, flush=True)
    print("🔑 KEYWORD AGENT", flush=True)
    print(f"🎯 Niche: {niche}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Load clusters
    print("\n📂 PHASE 1: Loading Clusters", flush=True)
    print("-"*40, flush=True)
    niche_id = get_niche_id(niche)
    if not niche_id:
        print("❌ Niche not found.", flush=True)
        return None

    clusters = get_clusters_for_niche(niche_id)
    if not clusters:
        print("❌ No clusters found. Run strategy_agent.py first.", flush=True)
        return None

    print(f"   ✅ {len(clusters)} cluster articles loaded", flush=True)

    # PHASE 2 — Batch keyword refinement
    print("\n🤖 PHASE 2: Refining Keywords", flush=True)
    print("-"*40, flush=True)

    batch_size = 10
    batches = [clusters[i:i+batch_size] for i in range(0, len(clusters), batch_size)]
    all_refined = []

    for batch_num, batch in enumerate(batches, 1):
        print(f"\n   ⚙️  Batch {batch_num}/{len(batches)}...", flush=True)

        articles = [{"id": c[0], "title": c[1], "type": c[2], "current_keyword": c[3], "pillar": c[7]} for c in batch]

        prompt = f"""
You are an SEO keyword specialist for "{BLOG_CONFIG['blog_name']}" — a {niche} blog targeting {BLOG_CONFIG['target_region']} audiences.

Refine keywords for these articles. Each keyword must be:
- Long-tail (3-6 words)
- High intent
- Under KD 40 difficulty (for new blogs)
- Naturally matching the article title

Articles:
{json.dumps(articles, indent=2)}

For each article return:
- id: same as input
- refined_keyword: best long-tail keyword
- secondary_keywords: 2 related keywords (array)
- search_intent: (informational / commercial / transactional)
- estimated_monthly_searches: realistic number
- difficulty: (easy / medium / hard)
- recommended_word_count: optimal for ranking

Return ONLY a valid JSON array. No extra text.
"""

        response = ask_groq(prompt, system_prompt="You are an SEO keyword expert. Always respond with valid JSON only.")

        try:
            clean = response.strip().replace("```json", "").replace("```", "").strip()
            refined = json.loads(clean)
            all_refined.extend(refined)
            print(f"   ✅ {len(refined)} keywords refined", flush=True)
        except Exception as e:
            print(f"   ❌ Batch {batch_num} failed: {str(e)}", flush=True)

        time.sleep(2)

    # PHASE 3 — Save to DB
    print("\n💾 PHASE 3: Saving Keywords", flush=True)
    print("-"*40, flush=True)

    for item in all_refined:
        try:
            update_cluster_keyword(item["id"], item["refined_keyword"], item["search_intent"])
        except Exception as e:
            print(f"   ⚠️  Could not update ID {item.get('id')}: {str(e)}", flush=True)

    print(f"   ✅ {len(all_refined)} keywords updated", flush=True)

    # Summary
    print("\n" + "="*50, flush=True)
    print("✅ KEYWORD AGENT COMPLETE", flush=True)
    print("="*50, flush=True)

    easy = [r for r in all_refined if r.get("difficulty") == "easy"]
    medium = [r for r in all_refined if r.get("difficulty") == "medium"]
    hard = [r for r in all_refined if r.get("difficulty") == "hard"]

    print(f"\n   🟢 Easy  : {len(easy)}", flush=True)
    print(f"   🟡 Medium: {len(medium)}", flush=True)
    print(f"   🔴 Hard  : {len(hard)}", flush=True)

    sorted_kw = sorted(all_refined, key=lambda x: 0 if x.get("difficulty") == "easy" else 1 if x.get("difficulty") == "medium" else 2)
    print(f"\n   🎯 Top 10 keywords to target first:", flush=True)
    for item in sorted_kw[:10]:
        print(f"   → {item['refined_keyword']} ({item.get('difficulty','?')}) ~{item.get('estimated_monthly_searches',0):,}/mo", flush=True)

    return all_refined

if __name__ == "__main__":
    run_keyword_agent()