from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from routes.articles import router as articles_router
from routes.pillars import router as pillars_router
from routes.sitemap import router as sitemap_router
import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(__file__)))
from config import BLOG_CONFIG

app = FastAPI(
    title=f"{BLOG_CONFIG['blog_name']} API",
    description=f"Content API for {BLOG_CONFIG['blog_name']}",
    version="1.0.0"
)

# CORS — allow SvelteKit frontend to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # tighten this to your domain in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(articles_router, prefix="/api", tags=["Articles"])
app.include_router(pillars_router, prefix="/api", tags=["Pillars"])
app.include_router(sitemap_router, tags=["SEO"])

@app.get("/")
def root():
    return {
        "blog": BLOG_CONFIG["blog_name"],
        "niche": BLOG_CONFIG["niche"],
        "status": "online",
        "docs": "/docs"
    }

@app.get("/api/health")
def health():
    return {"status": "online", "blog": BLOG_CONFIG["blog_name"]}
