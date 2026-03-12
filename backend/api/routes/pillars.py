from fastapi import APIRouter, HTTPException
import psycopg2
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from db import get_connection

router = APIRouter()

@router.get("/pillars")
def get_pillars():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT
            pt.id, pt.pillar_title, pt.pillar_description,
            pt.target_audience, pt.estimated_monthly_searches,
            COUNT(a.id) as article_count
        FROM pillar_topics pt
        LEFT JOIN articles a ON a.pillar_id = pt.id AND a.status = 'published'
        GROUP BY pt.id
        ORDER BY pt.id ASC
    """)
    rows = cur.fetchall()
    cur.close()
    conn.close()

    return {
        "success": True,
        "data": [
            {
                "id": r[0],
                "pillar_title": r[1],
                "pillar_description": r[2],
                "target_audience": r[3],
                "estimated_monthly_searches": r[4],
                "article_count": r[5]
            }
            for r in rows
        ]
    }


@router.get("/pillars/{pillar_id}")
def get_pillar(pillar_id: int):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        SELECT id, pillar_title, pillar_description, target_audience, estimated_monthly_searches
        FROM pillar_topics WHERE id = %s
    """, (pillar_id,))
    pillar = cur.fetchone()

    if not pillar:
        cur.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Pillar not found")

    cur.execute("""
        SELECT a.id, a.title, a.slug, a.meta_description, a.word_count, a.published_at
        FROM articles a
        WHERE a.pillar_id = %s AND a.status = 'published'
        ORDER BY a.published_at ASC
    """, (pillar_id,))
    articles = cur.fetchall()
    cur.close()
    conn.close()

    return {
        "success": True,
        "data": {
            "id": pillar[0],
            "pillar_title": pillar[1],
            "pillar_description": pillar[2],
            "target_audience": pillar[3],
            "estimated_monthly_searches": pillar[4],
            "articles": [
                {
                    "id": a[0], "title": a[1], "slug": a[2],
                    "meta_description": a[3], "word_count": a[4],
                    "published_at": str(a[5]) if a[5] else None
                }
                for a in articles
            ]
        }
    }