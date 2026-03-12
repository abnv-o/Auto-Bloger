from fastapi import APIRouter, HTTPException, Query
from typing import List, Optional
import psycopg2
import os
import json
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from db import get_connection

router = APIRouter()

@router.get("/articles")
def get_articles(
    status: Optional[str] = "published",
    limit: int = Query(default=20, le=100),
    offset: int = 0,
    pillar_id: Optional[int] = None
):
    conn = get_connection()
    cur = conn.cursor()

    query = """
        SELECT
            a.id, a.title, a.slug, a.meta_description,
            a.word_count, a.scheduled_date, a.published_at,
            a.status, pt.pillar_title, p.persona_name
        FROM articles a
        LEFT JOIN pillar_topics pt ON a.pillar_id = pt.id
        LEFT JOIN personas p ON a.persona_id = p.id
        WHERE a.status = %s
    """
    params = [status]

    if pillar_id:
        query += " AND a.pillar_id = %s"
        params.append(pillar_id)

    query += " ORDER BY a.published_at DESC NULLS LAST, a.scheduled_date ASC LIMIT %s OFFSET %s"
    params.extend([limit, offset])

    cur.execute(query, params)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    articles = []
    for row in rows:
        articles.append({
            "id": row[0],
            "title": row[1],
            "slug": row[2],
            "meta_description": row[3],
            "word_count": row[4],
            "scheduled_date": str(row[5]) if row[5] else None,
            "published_at": str(row[6]) if row[6] else None,
            "status": row[7],
            "pillar_title": row[8],
            "persona_name": row[9]
        })

    return {"success": True, "count": len(articles), "data": articles}


@router.get("/articles/{slug}")
def get_article_by_slug(slug: str):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT
            a.id, a.title, a.meta_title, a.meta_description,
            a.slug, a.article_body, a.faq, a.internal_links,
            a.image_suggestions, a.word_count, a.status,
            a.scheduled_date, a.published_at,
            pt.pillar_title, pt.id as pillar_id,
            p.persona_name
        FROM articles a
        LEFT JOIN pillar_topics pt ON a.pillar_id = pt.id
        LEFT JOIN personas p ON a.persona_id = p.id
        WHERE a.slug = %s
    """, (slug,))

    row = cur.fetchone()
    cur.close()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Article not found")

    # parse JSON fields safely
    def safe_json(val):
        try:
            return json.loads(val) if val else []
        except:
            return []

    return {
        "success": True,
        "data": {
            "id": row[0],
            "title": row[1],
            "meta_title": row[2],
            "meta_description": row[3],
            "slug": row[4],
            "article_body": row[5],
            "faq": safe_json(row[6]),
            "internal_links": safe_json(row[7]),
            "image_suggestions": safe_json(row[8]),
            "word_count": row[9],
            "status": row[10],
            "scheduled_date": str(row[11]) if row[11] else None,
            "published_at": str(row[12]) if row[12] else None,
            "pillar_title": row[13],
            "pillar_id": row[14],
            "persona_name": row[15]
        }
    }


@router.post("/articles/{article_id}/publish")
def publish_article(article_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("SELECT id, status FROM articles WHERE id = %s", (article_id,))
    row = cur.fetchone()

    if not row:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Article not found")

    cur.execute("""
        UPDATE articles
        SET status = 'published', published_at = NOW()
        WHERE id = %s
    """, (article_id,))
    conn.commit()
    cur.close()
    conn.close()

    return {"success": True, "message": f"Article {article_id} published"}


@router.get("/articles/drafts/all")
def get_drafts():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT a.id, a.title, a.slug, a.word_count, a.scheduled_date, pt.pillar_title
        FROM articles a
        LEFT JOIN pillar_topics pt ON a.pillar_id = pt.id
        WHERE a.status = 'draft'
        ORDER BY a.scheduled_date ASC
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return {
        "success": True,
        "count": len(rows),
        "data": [
            {
                "id": r[0], "title": r[1], "slug": r[2],
                "word_count": r[3],
                "scheduled_date": str(r[4]) if r[4] else None,
                "pillar_title": r[5]
            }
            for r in rows
        ]
    }