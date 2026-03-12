from pytrends.request import TrendReq
import json
import sys
import time
import browser_cookie3

def get_trend_scores(niches):
    print("🚀 Starting Trend Analyzer...", flush=True)
    print(f"📋 Niches: {', '.join(niches)}", flush=True)
    print("-" * 40, flush=True)

    try:
        cookies = browser_cookie3.chrome(domain_name='.google.com')
        print("✅ Chrome cookies loaded", flush=True)
    except:
        try:
            cookies = browser_cookie3.firefox(domain_name='.google.com')
            print("✅ Firefox cookies loaded", flush=True)
        except:
            cookies = None
            print("⚠️  No cookies — continuing without", flush=True)

    pytrends = TrendReq(
        hl='en-US', tz=360, timeout=(10, 25),
        retries=3, backoff_factor=0.5,
        requests_args={'cookies': cookies} if cookies else {}
    )

    results = []
    for i, niche in enumerate(niches, 1):
        print(f"\n🔍 [{i}/{len(niches)}] Analyzing: '{niche}'", flush=True)
        try:
            time.sleep(10)
            pytrends.build_payload([niche], timeframe='today 12-m', geo='US')
            interest = pytrends.interest_over_time()
            if not interest.empty:
                avg_score = int(interest[niche].mean())
                peak_score = int(interest[niche].max())
                verdict = "High" if avg_score > 60 else "Medium" if avg_score > 30 else "Low"
                print(f"   ✅ Avg: {avg_score} | Peak: {peak_score} | {verdict}", flush=True)
            else:
                avg_score = peak_score = 0
                verdict = "No data"
            results.append({"niche": niche, "avg_interest_score": avg_score, "peak_interest_score": peak_score, "trend_verdict": verdict})
        except Exception as e:
            print(f"   ❌ Error: {str(e)}", flush=True)
            results.append({"niche": niche, "avg_interest_score": 0, "peak_interest_score": 0, "trend_verdict": "Error"})

    return results

if __name__ == "__main__":
    niches = sys.argv[1].split(",")
    print(json.dumps(get_trend_scores(niches), indent=2))