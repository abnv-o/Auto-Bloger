import json
from config import BLOG_CONFIG
from db import get_niche_id, get_published_articles_for_niche

WORD_COUNT_MAP = {
    "how-to": 1800,
    "listicle": 1500,
    "beginner-guide": 2500,
    "deep-dive": 3500,
    "FAQ": 1200,
    "case-study": 2000,
    "comparison": 1800,
}

def build_brief(row):
    print(f"\n📋 Building brief for: {row[3][:60]}", flush=True)

    calendar_id   = row[0]
    scheduled_date = row[1]
    cluster_id    = row[2]
    article_title = row[3]
    article_type  = row[4]
    target_keyword = row[5]
    search_intent = row[6]
    word_count_target = row[7]
    priority      = row[8]
    persona_id    = row[9]
    pillar_id     = row[10]
    pillar_title  = row[11]
    persona_name  = row[12]
    age_range     = row[13]
    goals         = row[14]
    frustrations  = row[15]
    content_prefs = row[16]

    # resolve word count
    target_words = WORD_COUNT_MAP.get(article_type, word_count_target or 1500)

    # parse content preferences
    try:
        prefs = json.loads(content_prefs) if content_prefs else {}
    except:
        prefs = {}

    brief = {
        "calendar_id": calendar_id,
        "cluster_id": cluster_id,
        "persona_id": persona_id,
        "pillar_id": pillar_id,
        "scheduled_date": str(scheduled_date),
        "article_title": article_title,
        "article_type": article_type,
        "target_keyword": target_keyword,
        "search_intent": search_intent,
        "target_words": target_words,
        "priority": priority,
        "pillar_title": pillar_title,
        "persona": {
            "name": persona_name,
            "age_range": age_range,
            "goals": goals,
            "frustrations": frustrations,
            "situation": prefs.get("situation", ""),
            "content_preferences": prefs.get("preferences", ""),
            "formats": prefs.get("formats", []),
            "questions": prefs.get("questions", [])
        },
        "blog": {
            "name": BLOG_CONFIG["blog_name"],
            "niche": BLOG_CONFIG["niche"],
            "tone": BLOG_CONFIG["content_tone"],
            "region": BLOG_CONFIG["target_region"],
            "language": BLOG_CONFIG["target_language"]
        }
    }

    print(f"   ✅ Brief ready", flush=True)
    print(f"   📝 Type: {article_type} | Words: {target_words} | Keyword: {target_keyword}", flush=True)
    print(f"   👤 Persona: {persona_name} | Age: {age_range}", flush=True)

    return brief