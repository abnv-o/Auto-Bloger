const API_BASE = import.meta.env.VITE_API_URL || 'http://localhost:8000/api';

export async function getArticles({ status = 'published', limit = 20, offset = 0, pillar_id } = {}) {
    const params = new URLSearchParams({ status, limit, offset });
    if (pillar_id) params.append('pillar_id', pillar_id);
    const res = await fetch(`${API_BASE}/articles?${params}`);
    const data = await res.json();
    return data.data || [];
}

export async function getArticle(slug) {
    const res = await fetch(`${API_BASE}/articles/${slug}`);
    if (!res.ok) return null;
    const data = await res.json();
    return data.data || null;
}

export async function getPillars() {
    const res = await fetch(`${API_BASE}/pillars`);
    const data = await res.json();
    return data.data || [];
}

export async function getPillar(id) {
    const res = await fetch(`${API_BASE}/pillars/${id}`);
    if (!res.ok) return null;
    const data = await res.json();
    return data.data || null;
}
