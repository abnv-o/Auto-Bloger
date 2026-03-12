import json
import sys
from trends import get_trend_scores
from scraper import scrape_reddit, extract_signals
from llm import ask_groq
from db import save_niche, save_reddit_signals

def run_niche_agent(niches):
    print("\n" + "="*50, flush=True)
    print("🚀 NICHE AGENT STARTING", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Trend Scores
    print("\n📈 PHASE 1: Trend Analysis", flush=True)
    print("-"*40, flush=True)
    trend_data = get_trend_scores(niches)

    # PHASE 2 — Reddit Signals
    print("\n🔍 PHASE 2: Audience Signals", flush=True)
    print("-"*40, flush=True)

    all_signals = []
    for trend in trend_data:
        niche = trend["niche"]
        print(f"\n   Processing: {niche}", flush=True)
        posts = scrape_reddit(niche, limit=10)
        signals = extract_signals(posts, niche)
        signals["trend_score"] = trend["avg_interest_score"]
        signals["trend_verdict"] = trend["trend_verdict"]
        all_signals.append(signals)

    # PHASE 3 — Groq Analysis
    print("\n🤖 PHASE 3: AI Analysis", flush=True)
    print("-"*40, flush=True)

    prompt = f"""
You are analyzing niches for a blogging media company targeting US/EU audiences.

Here is the research data collected:

{json.dumps(all_signals, indent=2)}

For each niche provide:
1. VERDICT: (Strong / Moderate / Weak) and why in 1 sentence
2. TARGET AUDIENCE: Who exactly is asking these questions (age, situation, pain point)
3. CONTENT ANGLE: The single best content angle based on what Reddit shows people actually care about
4. AD REVENUE POTENTIAL: (High / Medium / Low) based on niche type
5. FINAL RECOMMENDATION: Should we build a blog in this niche? Yes/No and why

Format your response as JSON array with these exact fields:
niche, verdict, target_audience, content_angle, ad_revenue_potential, recommendation, reasoning

Return ONLY the JSON array, no other text.
"""

    response = ask_groq(prompt, system_prompt="You are an expert niche analyst for digital media companies. Always respond with valid JSON only.")

    # PHASE 4 — Save to Neon
    print("\n💾 PHASE 4: Saving to Database", flush=True)
    print("-"*40, flush=True)

    try:
        clean = response.strip().replace("```json", "").replace("```", "").strip()
        analyses = json.loads(clean)

        for item in analyses:
            niche_id = save_niche(
                niche_name=item["niche"],
                demand_score=next((t["avg_interest_score"] for t in trend_data if t["niche"] == item["niche"]), 0),
                competition_level=item["verdict"],
                estimated_rpm=item["ad_revenue_potential"],
                notes=item["reasoning"]
            )
            signals = next((s for s in all_signals if s["niche"] == item["niche"]), {})
            save_reddit_signals(niche_id, signals)

        print("\n" + "="*50, flush=True)
        print("✅ NICHE AGENT COMPLETE", flush=True)
        print("="*50, flush=True)
        print("\n📊 FINAL RESULTS:", flush=True)
        for item in analyses:
            print(f"\n   🎯 {item['niche'].upper()}", flush=True)
            print(f"      Verdict: {item['verdict']}", flush=True)
            print(f"      Audience: {item['target_audience']}", flush=True)
            print(f"      Angle: {item['content_angle']}", flush=True)
            print(f"      Ad Revenue: {item['ad_revenue_potential']}", flush=True)
            print(f"      Recommend: {item['recommendation']}", flush=True)

        print("\n📦 Full JSON:", flush=True)
        print(json.dumps(analyses, indent=2))
        return analyses

    except Exception as e:
        print(f"\n❌ Failed to parse AI response: {str(e)}", flush=True)
        print(f"Raw response: {response}", flush=True)
        return None

# --- MAIN ---
if __name__ == "__main__":
    niches = sys.argv[1].split(",") if len(sys.argv) > 1 else ["personal finance", "health and wellness"]
    run_niche_agent(niches)