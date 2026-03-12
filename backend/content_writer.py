import json
import re
from llm import ask_groq
from db import get_niche_id, get_published_articles_for_niche
from config import BLOG_CONFIG

def generate_slug(title):
    slug = title.lower()
    slug = re.sub(r'[^a-z0-9\s-]', '', slug)
    slug = re.sub(r'\s+', '-', slug.strip())
    slug = re.sub(r'-+', '-', slug)
    return slug[:80]

def write_article(brief):
    print(f"\n✍️  Writing article: {brief['article_title'][:60]}", flush=True)
    print(f"   📝 {brief['article_type']} | {brief['target_words']} words | {brief['target_keyword']}", flush=True)

    niche_id = get_niche_id(BLOG_CONFIG["niche"])
    existing = get_published_articles_for_niche(niche_id, limit=15)
    existing_titles = [e[1] for e in existing] if existing else []

    # ── PHASE 1: Write article body ──────────────────────
    print(f"\n   📡 Phase 1: Writing article body...", flush=True)

    body_prompt = f"""
You are a professional content writer for "{brief['blog']['name']}" — a {brief['blog']['niche']} blog targeting {brief['blog']['region']} audiences.

ARTICLE BRIEF:
- Title: {brief['article_title']}
- Type: {brief['article_type']}
- Target keyword: {brief['target_keyword']}
- Search intent: {brief['search_intent']}
- Target word count: {brief['target_words']} words
- Pillar topic: {brief['pillar_title']}

PERSONA — Write specifically for this reader:
- Name: {brief['persona']['name']}
- Age: {brief['persona']['age_range']}
- Situation: {brief['persona']['situation']}
- Goals: {brief['persona']['goals']}
- Frustrations: {brief['persona']['frustrations']}
- Content preferences: {brief['persona']['content_preferences']}

BLOG TONE: {brief['blog']['tone']}
LANGUAGE: {brief['blog']['language']} — use native {brief['blog']['region']} English

WRITING REQUIREMENTS:
1. Start with a compelling hook that speaks directly to the persona's situation
2. Use the target keyword naturally in the first 100 words
3. Use H2 and H3 headings throughout (format as ## and ###)
4. Write in short paragraphs (2-4 sentences max)
5. Include specific actionable advice, not generic tips
6. Use real examples, numbers, and data where possible
7. End with a clear actionable conclusion
8. Do NOT write clickbait — be genuinely helpful
9. Do NOT use the persona's name in the article
10. Target exactly {brief['target_words']} words

Write the full article body now. Use markdown formatting.
"""

    article_body = ask_groq(
        body_prompt,
        system_prompt=f"You are an expert {brief['blog']['niche']} content writer. Write helpful, SEO-optimized articles in {brief['blog']['language']}.",
        max_tokens=6000
    )

    if not article_body:
        print(f"   ❌ Failed to write article body", flush=True)
        return None

    word_count = len(article_body.split())
    print(f"   ✅ Article body written — {word_count} words", flush=True)

    # ── PHASE 2: SEO meta ────────────────────────────────
    print(f"\n   📡 Phase 2: Writing SEO meta...", flush=True)

    meta_prompt = f"""
Write SEO meta data for this article.

Article title: {brief['article_title']}
Target keyword: {brief['target_keyword']}
Blog: {brief['blog']['name']} — {brief['blog']['niche']}
Region: {brief['blog']['region']}

Return ONLY a JSON object with:
- meta_title: 50-60 chars, includes keyword
- meta_description: 140-160 chars, compelling, includes keyword
- slug: URL-friendly slug (lowercase, hyphens, max 60 chars)

No extra text. Valid JSON only.
"""

    meta_response = ask_groq(
        meta_prompt,
        system_prompt="You are an SEO specialist. Always respond with valid JSON only.",
        max_tokens=500
    )

    try:
        clean = meta_response.strip().replace("```json", "").replace("```", "").strip()
        meta = json.loads(clean)
    except:
        meta = {
            "meta_title": brief['article_title'][:60],
            "meta_description": f"Learn about {brief['target_keyword']} on {brief['blog']['name']}.",
            "slug": generate_slug(brief['article_title'])
        }

    print(f"   ✅ Meta title: {meta['meta_title']}", flush=True)
    print(f"   ✅ Slug: {meta['slug']}", flush=True)

    # ── PHASE 3: FAQ section ─────────────────────────────
    print(f"\n   📡 Phase 3: Writing FAQ section...", flush=True)

    faq_prompt = f"""
Write a FAQ section for this article.

Article: {brief['article_title']}
Target keyword: {brief['target_keyword']}
Persona questions: {brief['persona']['questions']}

Generate exactly 5 FAQs that:
- Answer real questions this audience asks
- Are optimized for featured snippets
- Use the target keyword naturally
- Give concise, direct answers (2-4 sentences each)

Return ONLY a JSON array of 5 objects with:
- question: the FAQ question
- answer: 2-4 sentence answer

No extra text. Valid JSON only.
"""

    faq_response = ask_groq(
        faq_prompt,
        system_prompt="You are an SEO content specialist. Always respond with valid JSON only.",
        max_tokens=2000
    )

    try:
        clean = faq_response.strip().replace("```json", "").replace("```", "").strip()
        faqs = json.loads(clean)
        faq_json = json.dumps(faqs)
        print(f"   ✅ {len(faqs)} FAQs generated", flush=True)
    except:
        faq_json = "[]"
        print(f"   ⚠️  FAQ generation failed", flush=True)

    # ── PHASE 4: Internal links ──────────────────────────
    print(f"\n   📡 Phase 4: Internal link suggestions...", flush=True)

    internal_links = []
    if existing_titles:
        link_prompt = f"""
Suggest internal links for a new article.

New article: {brief['article_title']}
Target keyword: {brief['target_keyword']}

Existing articles on the blog:
{json.dumps(existing_titles, indent=2)}

Suggest 3-5 relevant internal links from existing articles.
For each suggestion provide:
- title: the existing article title
- anchor_text: natural anchor text to use
- relevance_reason: one sentence why this link makes sense

Return ONLY a JSON array. No extra text.
"""

        link_response = ask_groq(
            link_prompt,
            system_prompt="You are an SEO internal linking specialist. Always respond with valid JSON only.",
            max_tokens=1000
        )

        try:
            clean = link_response.strip().replace("```json", "").replace("```", "").strip()
            internal_links = json.loads(clean)
            print(f"   ✅ {len(internal_links)} internal link suggestions", flush=True)
        except:
            print(f"   ⚠️  Internal link generation failed", flush=True)
    else:
        print(f"   ⚠️  No existing articles yet — skipping internal links", flush=True)

    # ── PHASE 5: Image suggestions ───────────────────────
    print(f"\n   📡 Phase 5: Image alt text suggestions...", flush=True)

    image_prompt = f"""
Suggest images and alt text for this article.

Article: {brief['article_title']}
Target keyword: {brief['target_keyword']}
Niche: {brief['blog']['niche']}

Suggest 4 images for this article:
- 1 hero/featured image
- 3 in-article images

For each image:
- position: (hero / in-article)
- description: what the image should show
- alt_text: SEO-optimized alt text (include keyword naturally where relevant)
- search_query: what to search on Unsplash/Pexels to find this image

Return ONLY a JSON array of 4 objects. No extra text.
"""

    image_response = ask_groq(
        image_prompt,
        system_prompt="You are a content production specialist. Always respond with valid JSON only.",
        max_tokens=1000
    )

    try:
        clean = image_response.strip().replace("```json", "").replace("```", "").strip()
        images = json.loads(clean)
        image_json = json.dumps(images)
        print(f"   ✅ {len(images)} image suggestions generated", flush=True)
    except:
        image_json = "[]"
        print(f"   ⚠️  Image suggestion failed", flush=True)

    # ── Assemble final article ───────────────────────────
    article = {
        "calendar_id": brief["calendar_id"],
        "cluster_id": brief["cluster_id"],
        "persona_id": brief["persona_id"],
        "pillar_id": brief["pillar_id"],
        "scheduled_date": brief["scheduled_date"],
        "title": brief["article_title"],
        "meta_title": meta["meta_title"],
        "meta_description": meta["meta_description"],
        "slug": meta.get("slug", generate_slug(brief["article_title"])),
        "article_body": article_body,
        "faq": faq_json,
        "internal_links": json.dumps(internal_links),
        "image_suggestions": image_json,
        "word_count": word_count,
        "status": "draft"
    }

    print(f"\n   ✅ Article package complete", flush=True)
    print(f"   📊 Words: {word_count} | FAQs: 5 | Links: {len(internal_links)} | Images: 4", flush=True)

    return article