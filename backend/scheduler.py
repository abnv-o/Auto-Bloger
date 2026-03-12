import schedule
import time
from db import is_setup_complete
from setup_agent import run_setup

def run_content_pipeline():
    from content_agent import run_content_agent
    print("\n📝 Running daily content pipeline...", flush=True)
    run_content_agent(mode="today")

def run_monthly_refresh():
    # placeholder for Stage 5 — monitoring agent
    print("\n📊 Monthly audience refresh triggered — Stage 5 coming soon", flush=True)

print("\n" + "="*50, flush=True)
print("⚙️  BLOG AUTOMATION SCHEDULER", flush=True)
print("="*50, flush=True)

# Run setup once if not done
if not is_setup_complete():
    print("\n🏗️  First run — starting setup...", flush=True)
    run_setup()
else:
    print("\n✅ Setup already complete — starting daily operations", flush=True)

# Schedule recurring operations
schedule.every().day.at("08:00").do(run_content_pipeline)
schedule.every(30).days.do(run_monthly_refresh)

print("\n🕐 Scheduler active:", flush=True)
print("   → Content pipeline: daily at 08:00", flush=True)
print("   → Audience refresh: every 30 days", flush=True)
print("   → Press Ctrl+C to stop", flush=True)
print("-"*40, flush=True)

while True:
    schedule.run_pending()
    time.sleep(60)
