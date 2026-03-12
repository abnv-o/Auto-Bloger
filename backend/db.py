import psycopg2
import os
from dotenv import load_dotenv

load_dotenv()

def get_connection():
    return psycopg2.connect(os.getenv("DATABASE_URL"))

# ─── CONFIG ───────────────────────────────────────────────

def get_config(key):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT value FROM blog_config WHERE key = %s", (key,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row[0] if row else None

def set_config(key, value):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        INSERT INTO blog_config (key, value, updated_at)
        VALUES (%s, %s, NOW())
        ON CONFLICT (key) DO UPDATE SET value = %s, updated_at = NOW()
    """, (key, value, value))
    conn.commit()
    cur.close()
    conn.close()

def is_setup_complete():
    return get_config("setup_complete") == "true"

def mark_setup_complete():
    set_config("setup_complete", "true")
    print("   ✅ Setup marked as complete in DB", flush=True)

# ─── NICHES ───────────────────────────────────────────────

def save_niche(niche_name, demand_score, competition_level, estimated_rpm, notes):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM niches WHERE niche_name = %s", (niche_name,))
    existing = cur.fetchone()
    if existing:
        print(f"   ⚠️  Niche '{niche_name}' already exists (ID: {existing[0]}) — skipping", flush=True)
        cur.close()
        conn.close()
        return existing[0]

    cur.execute("""
        INSERT INTO niches (niche_name, demand_score, competition_level, estimated_rpm, notes)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (niche_name, demand_score, competition_level, estimated_rpm, notes))
    niche_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    print(f"   ✅ Niche saved with ID: {niche_id}", flush=True)
    return niche_id

def get_niche_by_name(niche_name):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id, niche_name, notes FROM niches WHERE niche_name = %s", (niche_name,))
    row = cur.fetchone()
    cur.close()
    conn.close()
    return row

def get_niche_id(niche_name):
    row = get_niche_by_name(niche_name)
    return row[0] if row else None

# ─── PERSONAS ─────────────────────────────────────────────

def save_persona(niche_id, persona):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM personas WHERE persona_name = %s", (persona["persona_name"],))
    existing = cur.fetchone()
    if existing:
        print(f"   ⚠️  Persona '{persona['persona_name']}' already exists — skipping", flush=True)
        cur.close()
        conn.close()
        return existing[0]

    cur.execute("""
        INSERT INTO personas (niche_id, persona_name, age_range, goals, frustrations, content_preferences)
        VALUES (%s, %s, %s, %s, %s, %s) RETURNING id
    """, (
        niche_id,
        persona["persona_name"],
        persona["age_range"],
        persona["goals"],
        persona["frustrations"],
        persona["content_preferences"]
    ))
    persona_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return persona_id

def get_personas_for_niche(niche_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, persona_name, age_range, goals, frustrations, content_preferences
        FROM personas WHERE niche_id = %s
    """, (niche_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# ─── PILLARS ──────────────────────────────────────────────

def save_pillar(niche_id, pillar):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM pillar_topics WHERE pillar_title = %s", (pillar["pillar_title"],))
    existing = cur.fetchone()
    if existing:
        print(f"   ⚠️  Pillar already exists — skipping", flush=True)
        cur.close()
        conn.close()
        return existing[0]

    cur.execute("""
        INSERT INTO pillar_topics (niche_id, pillar_title, pillar_description, target_audience, estimated_monthly_searches)
        VALUES (%s, %s, %s, %s, %s) RETURNING id
    """, (
        niche_id,
        pillar["pillar_title"],
        pillar["pillar_description"],
        pillar["target_audience"],
        pillar.get("estimated_monthly_searches", 0)
    ))
    pillar_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return pillar_id

def get_pillars_for_niche(niche_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT id, pillar_title, target_audience
        FROM pillar_topics WHERE niche_id = %s
    """, (niche_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

# ─── CLUSTERS ─────────────────────────────────────────────

def save_cluster(pillar_id, persona_id, article):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM content_clusters WHERE article_title = %s", (article["article_title"],))
    existing = cur.fetchone()
    if existing:
        cur.close()
        conn.close()
        return existing[0]

    cur.execute("""
        INSERT INTO content_clusters
        (pillar_id, persona_id, article_title, article_type, target_keyword, search_intent, word_count_target, priority)
        VALUES (%s, %s, %s, %s, %s, %s, %s, %s) RETURNING id
    """, (
        pillar_id,
        persona_id,
        article["article_title"],
        article["article_type"],
        article["target_keyword"],
        article["search_intent"],
        article.get("word_count_target", 1500),
        article.get("priority", "medium")
    ))
    article_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return article_id

def get_clusters_for_niche(niche_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT cc.id, cc.article_title, cc.article_type, cc.target_keyword,
               cc.search_intent, cc.word_count_target, cc.priority,
               pt.pillar_title, cc.persona_id
        FROM content_clusters cc
        JOIN pillar_topics pt ON cc.pillar_id = pt.id
        WHERE pt.niche_id = %s
        ORDER BY
            CASE cc.priority WHEN 'high' THEN 1 WHEN 'medium' THEN 2 ELSE 3 END,
            cc.id ASC
    """, (niche_id,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def update_cluster_keyword(cluster_id, keyword, search_intent):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE content_clusters SET target_keyword = %s, search_intent = %s WHERE id = %s
    """, (keyword, search_intent, cluster_id))
    conn.commit()
    cur.close()
    conn.close()

# ─── CALENDAR ─────────────────────────────────────────────

def save_calendar_entry(cluster_id, scheduled_date, week_number, month_number):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM editorial_calendar WHERE cluster_id = %s", (cluster_id,))
    if cur.fetchone():
        cur.close()
        conn.close()
        return None
    cur.execute("""
        INSERT INTO editorial_calendar (cluster_id, scheduled_date, status, week_number, month_number)
        VALUES (%s, %s, 'planned', %s, %s) RETURNING id
    """, (cluster_id, scheduled_date, week_number, month_number))
    entry_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return entry_id

def save_pillar_calendar_entry(pillar_id, scheduled_date, week_number, month_number):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM pillar_calendar WHERE pillar_id = %s", (pillar_id,))
    if cur.fetchone():
        cur.close()
        conn.close()
        return None
    cur.execute("""
        INSERT INTO pillar_calendar (pillar_id, scheduled_date, status, week_number, month_number)
        VALUES (%s, %s, 'planned', %s, %s) RETURNING id
    """, (pillar_id, scheduled_date, week_number, month_number))
    entry_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return entry_id

def mark_calendar_entry_done(calendar_id):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        UPDATE editorial_calendar SET status = 'written' WHERE id = %s
    """, (calendar_id,))
    conn.commit()
    cur.close()
    conn.close()

# ─── SEO CHECKLIST ────────────────────────────────────────

def save_checklist_items(niche_id, items):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT COUNT(*) FROM seo_checklist WHERE niche_id = %s", (niche_id,))
    count = cur.fetchone()[0]
    if count > 0:
        print(f"   ⚠️  Checklist already exists ({count} items) — skipping", flush=True)
        cur.close()
        conn.close()
        return
    for item in items:
        cur.execute("""
            INSERT INTO seo_checklist (niche_id, category, item, priority, status)
            VALUES (%s, %s, %s, %s, 'pending')
        """, (niche_id, item["category"], item["item"], item["priority"]))
    conn.commit()
    cur.close()
    conn.close()

# ─── ARTICLES ─────────────────────────────────────────────

def save_article(article):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("SELECT id FROM articles WHERE slug = %s", (article["slug"],))
    existing = cur.fetchone()
    if existing:
        print(f"   ⚠️  Article already exists — skipping", flush=True)
        cur.close()
        conn.close()
        return existing[0]

    cur.execute("""
        INSERT INTO articles (
            cluster_id, persona_id, pillar_id, title, meta_title,
            meta_description, slug, article_body, faq,
            internal_links, image_suggestions, word_count,
            status, scheduled_date
        ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
        RETURNING id
    """, (
        article["cluster_id"],
        article["persona_id"],
        article["pillar_id"],
        article["title"],
        article["meta_title"],
        article["meta_description"],
        article["slug"],
        article["article_body"],
        article["faq"],
        article["internal_links"],
        article["image_suggestions"],
        article["word_count"],
        article.get("status", "draft"),
        article.get("scheduled_date")
    ))

    article_id = cur.fetchone()[0]
    conn.commit()
    cur.close()
    conn.close()
    return article_id

def get_todays_scheduled_articles():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            ec.id, ec.scheduled_date, ec.cluster_id,
            cc.article_title, cc.article_type, cc.target_keyword,
            cc.search_intent, cc.word_count_target, cc.priority,
            cc.persona_id, cc.pillar_id,
            pt.pillar_title,
            p.persona_name, p.age_range, p.goals,
            p.frustrations, p.content_preferences
        FROM editorial_calendar ec
        JOIN content_clusters cc ON ec.cluster_id = cc.id
        JOIN pillar_topics pt ON cc.pillar_id = pt.id
        JOIN personas p ON cc.persona_id = p.id
        WHERE ec.scheduled_date = CURRENT_DATE
        AND ec.status = 'planned'
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_upcoming_articles(days=7):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            ec.id, ec.scheduled_date, ec.cluster_id,
            cc.article_title, cc.article_type, cc.target_keyword,
            cc.search_intent, cc.word_count_target, cc.priority,
            cc.persona_id, cc.pillar_id,
            pt.pillar_title,
            p.persona_name, p.age_range, p.goals,
            p.frustrations, p.content_preferences
        FROM editorial_calendar ec
        JOIN content_clusters cc ON ec.cluster_id = cc.id
        JOIN pillar_topics pt ON cc.pillar_id = pt.id
        JOIN personas p ON cc.persona_id = p.id
        WHERE ec.scheduled_date BETWEEN CURRENT_DATE
        AND CURRENT_DATE + INTERVAL '%s days'
        AND ec.status = 'planned'
        ORDER BY ec.scheduled_date ASC
    """, (days,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_published_articles_for_niche(niche_id, limit=20):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.title, a.slug, cc.target_keyword, pt.pillar_title
        FROM articles a
        JOIN content_clusters cc ON a.cluster_id = cc.id
        JOIN pillar_topics pt ON cc.pillar_id = pt.id
        WHERE pt.niche_id = %s
        AND a.status IN ('draft', 'published')
        ORDER BY a.created_at DESC
        LIMIT %s
    """, (niche_id, limit))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows

def get_next_n_articles(n=5):
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            ec.id, ec.scheduled_date, ec.cluster_id,
            cc.article_title, cc.article_type, cc.target_keyword,
            cc.search_intent, cc.word_count_target, cc.priority,
            cc.persona_id, cc.pillar_id,
            pt.pillar_title,
            p.persona_name, p.age_range, p.goals,
            p.frustrations, p.content_preferences
        FROM editorial_calendar ec
        JOIN content_clusters cc ON ec.cluster_id = cc.id
        JOIN pillar_topics pt ON cc.pillar_id = pt.id
        JOIN personas p ON cc.persona_id = p.id
        WHERE ec.status = 'planned'
        ORDER BY ec.scheduled_date ASC
        LIMIT %s
    """, (n,))
    rows = cur.fetchall()
    cur.close()
    conn.close()
    return rows