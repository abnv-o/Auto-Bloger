import sys
from config import BLOG_CONFIG
from db import (get_todays_scheduled_articles, get_next_n_articles,
                save_article, mark_calendar_entry_done)
from brief_generator import build_brief
from content_writer import write_article

def run_content_agent(mode="today", force_n=None):
    print("\n" + "="*50, flush=True)
    print("✍️  CONTENT WRITING AGENT", flush=True)
    print(f"📰 Blog: {BLOG_CONFIG['blog_name']}", flush=True)
    print(f"🎯 Niche: {BLOG_CONFIG['niche']}", flush=True)
    print("="*50, flush=True)

    # PHASE 1 — Get articles to write
    print("\n📂 PHASE 1: Loading Schedule", flush=True)
    print("-"*40, flush=True)

    if force_n:
        print(f"   📋 Force mode: writing next {force_n} articles", flush=True)
        scheduled = get_next_n_articles(force_n)
    elif mode == "today":
        print(f"   📋 Today mode: writing today's scheduled articles", flush=True)
        scheduled = get_todays_scheduled_articles()
    else:
        print(f"   📋 Next mode: writing next 3 articles", flush=True)
        scheduled = get_next_n_articles(3)

    if not scheduled:
        print("\n   📭 No articles scheduled — nothing to write", flush=True)
        print("   💡 Run with force_n=3 to write next 3 articles regardless of date", flush=True)
        return []

    print(f"   ✅ {len(scheduled)} articles to write today", flush=True)
    for row in scheduled:
        print(f"   → {row[3][:60]} ({row[4]})", flush=True)

    # PHASE 2 — Write each article
    print("\n✍️  PHASE 2: Writing Articles", flush=True)
    print("-"*40, flush=True)

    written = []
    failed = []

    for i, row in enumerate(scheduled, 1):
        print(f"\n{'='*50}", flush=True)
        print(f"📝 Article {i}/{len(scheduled)}", flush=True)
        print(f"{'='*50}", flush=True)

        try:
            # build brief
            brief = build_brief(row)

            # write article
            article = write_article(brief)

            if not article:
                print(f"   ❌ Writing failed for: {row[3][:50]}", flush=True)
                failed.append(row[3])
                continue

            # save to DB
            print(f"\n   💾 Saving to database...", flush=True)
            article_id = save_article(article)

            if article_id:
                # mark calendar entry as written
                mark_calendar_entry_done(row[0])
                written.append({
                    "id": article_id,
                    "title": article["title"],
                    "slug": article["slug"],
                    "word_count": article["word_count"],
                    "status": "draft"
                })
                print(f"   ✅ Saved — Article ID: {article_id}", flush=True)
            else:
                failed.append(row[3])

        except Exception as e:
            print(f"   ❌ Error: {str(e)}", flush=True)
            failed.append(row[3])

    # PHASE 3 — Summary
    print("\n" + "="*50, flush=True)
    print("✅ CONTENT AGENT COMPLETE", flush=True)
    print("="*50, flush=True)
    print(f"\n   📝 Written  : {len(written)}", flush=True)
    print(f"   ❌ Failed   : {len(failed)}", flush=True)

    if written:
        print(f"\n   📄 Articles written:", flush=True)
        for a in written:
            print(f"   → {a['title'][:60]}", flush=True)
            print(f"     Slug: {a['slug']}", flush=True)
            print(f"     Words: {a['word_count']} | Status: {a['status']}", flush=True)

    if failed:
        print(f"\n   ⚠️  Failed articles:", flush=True)
        for f in failed:
            print(f"   → {f[:60]}", flush=True)

    return written

# --- MAIN ---
if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else "next"
    force_n = int(sys.argv[2]) if len(sys.argv) > 2 else 1
    run_content_agent(mode=mode, force_n=force_n)