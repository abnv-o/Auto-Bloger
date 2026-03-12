import httpx
import json
import sys
import time

HEADERS = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}

NICHE_SUBREDDITS = {
    "personal finance": ["personalfinance", "financialindependence", "frugal", "investing", "povertyfinance"],
    "health and wellness": ["health", "fitness", "nutrition", "loseit", "selfimprovement"],
    "ai tools": ["artificial", "ChatGPT", "MachineLearning", "productivity", "singularity"],
    "technology": ["technology", "tech", "gadgets", "software", "programming"],
    "lifestyle": ["selfimprovement", "minimalism", "productivity", "getdisciplined", "DecidingToBeBetter"],
    "travel": ["travel", "solotravel", "backpacking", "digitalnomad", "travelhacks"],
    "food": ["recipes", "cooking", "MealPrepSunday", "EatCheapAndHealthy", "nutrition"],
    "parenting": ["Parenting", "beyondthebump", "Mommit", "daddit", "SingleParents"],
}

def get_subreddits(niche):
    niche_lower = niche.lower()
    for key in NICHE_SUBREDDITS:
        if key in niche_lower or niche_lower in key:
            return NICHE_SUBREDDITS[key]
    return None

def scrape_subreddit(subreddit, niche, limit=15):
    posts = []
    urls = [
        f"https://www.reddit.com/r/{subreddit}/top.json?t=year&limit={limit}",
        f"https://www.reddit.com/r/{subreddit}/search.json?q={niche}&sort=top&t=year&limit={limit}&restrict_sr=1"
    ]
    for url in urls:
        try:
            r = httpx.get(url, headers=HEADERS, timeout=15)
            if r.status_code != 200:
                continue
            for post in r.json()["data"]["children"]:
                p = post["data"]
                if p.get("score", 0) > 50:
                    posts.append({
                        "title": p.get("title", ""),
                        "score": p.get("score", 0),
                        "num_comments": p.get("num_comments", 0),
                        "subreddit": p.get("subreddit", ""),
                        "text": p.get("selftext", "")[:300]
                    })
            time.sleep(2)
        except Exception as e:
            print(f"   ⚠️  Error on r/{subreddit}: {str(e)}", flush=True)
    return posts

def scrape_reddit(niche, limit=15):
    print(f"\n🔍 Scraping Reddit for: '{niche}'", flush=True)
    subreddits = get_subreddits(niche)
    all_posts = []

    if subreddits:
        print(f"   📋 Subreddits: {', '.join(subreddits)}", flush=True)
        for sub in subreddits:
            print(f"   📡 r/{sub}...", flush=True)
            posts = scrape_subreddit(sub, niche, limit)
            print(f"   ✅ {len(posts)} posts", flush=True)
            all_posts.extend(posts)
    else:
        print(f"   📡 Searching all Reddit...", flush=True)
        try:
            r = httpx.get(f"https://www.reddit.com/search.json?q={niche}&sort=top&t=year&limit=50", headers=HEADERS, timeout=15)
            for post in r.json()["data"]["children"]:
                p = post["data"]
                if p.get("score", 0) > 100:
                    all_posts.append({"title": p.get("title", ""), "score": p.get("score", 0), "num_comments": p.get("num_comments", 0), "subreddit": p.get("subreddit", ""), "text": p.get("selftext", "")[:300]})
        except Exception as e:
            print(f"   ⚠️  Error: {str(e)}", flush=True)

    seen = set()
    unique = []
    for post in all_posts:
        if post["title"] not in seen:
            seen.add(post["title"])
            unique.append(post)

    unique.sort(key=lambda x: x["score"] + x["num_comments"], reverse=True)
    top = unique[:20]
    print(f"\n   🏆 {len(top)} unique posts collected", flush=True)
    return top

def extract_signals(posts, niche):
    subreddits = {}
    for post in posts:
        sub = post["subreddit"]
        subreddits[sub] = subreddits.get(sub, 0) + 1
    top_subs = sorted(subreddits.items(), key=lambda x: x[1], reverse=True)[:5]
    return {
        "niche": niche,
        "total_posts_found": len(posts),
        "top_subreddits": [{"name": s[0], "count": s[1]} for s in top_subs],
        "top_engaging_titles": [p["title"] for p in posts[:10]],
        "avg_score": int(sum(p["score"] for p in posts) / len(posts)) if posts else 0
    }

if __name__ == "__main__":
    niche = sys.argv[1] if len(sys.argv) > 1 else "personal finance"
    posts = scrape_reddit(niche)
    print(json.dumps(extract_signals(posts, niche), indent=2))