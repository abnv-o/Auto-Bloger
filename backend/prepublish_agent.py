import sys
from strategy_agent import run_strategy_agent
from keyword_agent import run_keyword_agent
from calendar_agent import run_calendar_agent
from seo_checklist import run_seo_checklist

def run_prepublish_agent(niche_name):
    print("\n" + "="*50, flush=True)
    print("🚀 PRE-PUBLISHING STRATEGY AGENT", flush=True)
    print(f"🎯 Niche: {niche_name}", flush=True)
    print("="*50, flush=True)

    print("\n📍 STEP 1/4 — Content Strategy & Topic Clusters", flush=True)
    strategy = run_strategy_agent(niche_name)
    if not strategy:
        print("❌ Strategy agent failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 2/4 — Keyword Research", flush=True)
    keywords = run_keyword_agent(niche_name)
    if not keywords:
        print("❌ Keyword agent failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 3/4 — Editorial Calendar", flush=True)
    calendar = run_calendar_agent(niche_name)
    if not calendar:
        print("❌ Calendar agent failed. Stopping.", flush=True)
        return

    print("\n📍 STEP 4/4 — Technical SEO Checklist", flush=True)
    checklist = run_seo_checklist(niche_name)
    if not checklist:
        print("❌ SEO checklist agent failed. Stopping.", flush=True)
        return

    print("\n" + "="*50, flush=True)
    print("✅ PRE-PUBLISHING STRATEGY COMPLETE", flush=True)
    print("="*50, flush=True)
    print(f"\n📊 FULL SUMMARY FOR: {niche_name.upper()}", flush=True)
    print(f"   📌 Pillar pages planned   : 5", flush=True)
    print(f"   📝 Cluster articles       : 50", flush=True)
    print(f"   🔑 Keywords refined       : {len(keywords)}", flush=True)
    print(f"   📅 Calendar entries       : {sum(v['clusters'] + v['pillars'] for v in calendar.values())}", flush=True)
    print(f"   🔧 SEO checklist items    : {len(checklist)}", flush=True)
    print(f"\n   ✅ Everything saved to Neon DB", flush=True)
    print(f"   ✅ Ready to move to content writing phase", flush=True)

# --- MAIN ---
if __name__ == "__main__":
    niche = sys.argv[1] if len(sys.argv) > 1 else "personal finance"
    run_prepublish_agent(niche)