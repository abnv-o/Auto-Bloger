from config import BLOG_CONFIG
from db import is_setup_complete, mark_setup_complete
from audience_agent import run_audience_agent
from strategy_agent import run_strategy_agent
from keyword_agent import run_keyword_agent
from calendar_agent import run_calendar_agent
from seo_checklist import run_seo_checklist

def run_setup():
    print("\n" + "="*50, flush=True)
    print("🏗️  BLOG SETUP AGENT", flush=True)
    print(f"📰 Blog: {BLOG_CONFIG['blog_name']}", flush=True)
    print(f"🎯 Niche: {BLOG_CONFIG['niche']}", flush=True)
    print(f"🌍 Region: {BLOG_CONFIG['target_region']}", flush=True)
    print("="*50, flush=True)

    if is_setup_complete():
        print("\n✅ Setup already complete — skipping", flush=True)
        print("💡 To re-run: set 'setup_complete' to 'false' in blog_config table", flush=True)
        return

    print("\n📍 STEP 1/5 — Audience Research", flush=True)
    niche_id, personas = run_audience_agent()
    if not personas:
        print("❌ Audience research failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 2/5 — Content Strategy", flush=True)
    strategy = run_strategy_agent()
    if not strategy:
        print("❌ Strategy failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 3/5 — Keyword Research", flush=True)
    keywords = run_keyword_agent()
    if not keywords:
        print("❌ Keyword research failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 4/5 — Editorial Calendar", flush=True)
    calendar = run_calendar_agent()
    if not calendar:
        print("❌ Calendar failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 5/5 — SEO Checklist", flush=True)
    checklist = run_seo_checklist()
    if not checklist:
        print("❌ SEO checklist failed. Stopping.", flush=True)
        return

    mark_setup_complete()

    print("\n" + "="*50, flush=True)
    print("🎉 SETUP COMPLETE", flush=True)
    print("="*50, flush=True)
    print(f"\n   📰 Blog    : {BLOG_CONFIG['blog_name']}", flush=True)
    print(f"   🎯 Niche   : {BLOG_CONFIG['niche']}", flush=True)
    print(f"   👥 Personas: {len(personas)}", flush=True)
    print(f"   📌 Pillars : 5", flush=True)
    print(f"   📝 Articles: 50", flush=True)
    print(f"   🔑 Keywords: {len(keywords)}", flush=True)
    print(f"   📅 Calendar: {sum(v['clusters']+v['pillars'] for v in calendar.values())} entries", flush=True)
    print(f"   🔧 SEO items: {len(checklist)}", flush=True)
    print(f"\n   ✅ Ready for content writing phase", flush=True)

if __name__ == "__main__":
    run_setup()