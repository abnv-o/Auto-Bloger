from fastapi import APIRouter
from fastapi.responses import Response
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from db import get_connection
from config import BLOG_CONFIG

router = APIRouter()

@router.get("/sitemap.xml")
def get_sitemap():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT slug, published_at
        FROM articles
        WHERE status = 'published'
        ORDER BY published_at DESC
    """)
    articles = cur.fetchall()

    cur.execute("SELECT id FROM pillar_topics")
    pillars = cur.fetchall()
    cur.close()
    conn.close()

    base_url = os.getenv("SITE_URL", "https://yourblog.com")

    urls = [f"""
    <url>
        <loc>{base_url}</loc>
        <changefreq>daily</changefreq>
        <priority>1.0</priority>
    </url>"""]

    for pillar in pillars:
        urls.append(f"""
    <url>
        <loc>{base_url}/category/{pillar[0]}</loc>
        <changefreq>weekly</changefreq>
        <priority>0.8</priority>
    </url>""")

    for article in articles:
        lastmod = str(article[1])[:10] if article[1] else ""
        urls.append(f"""
    <url>
        <loc>{base_url}/{article[0]}</loc>
        <lastmod>{lastmod}</lastmod>
        <changefreq>monthly</changefreq>
        <priority>0.6</priority>
    </url>""")

    sitemap = f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
{''.join(urls)}
</urlset>"""

    return Response(content=sitemap, media_type="application/xml")


@router.get("/rss.xml")
def get_rss():
    conn = get_connection()
    cur = conn.cursor()
    cur.execute("""
        SELECT title, slug, meta_description, published_at
        FROM articles
        WHERE status = 'published'
        ORDER BY published_at DESC
        LIMIT 20
    """)
    articles = cur.fetchall()
    cur.close()
    conn.close()

    base_url = os.getenv("SITE_URL", "https://yourblog.com")
    blog_name = BLOG_CONFIG["blog_name"]
    niche = BLOG_CONFIG["niche"]

    items = []
    for a in articles:
        pub_date = str(a[3]) if a[3] else ""
        items.append(f"""
        <item>
            <title>{a[0]}</title>
            <link>{base_url}/{a[1]}</link>
            <description>{a[2] or ''}</description>
            <pubDate>{pub_date}</pubDate>
            <guid>{base_url}/{a[1]}</guid>
        </item>""")

    rss = f"""<?xml version="1.0" encoding="UTF-8"?>
<rss version="2.0">
    <channel>
        <title>{blog_name}</title>
        <link>{base_url}</link>
        <description>The best {niche} content</description>
        {''.join(items)}
    </channel>
</rss>"""

    return Response(content=rss, media_type="application/xml")