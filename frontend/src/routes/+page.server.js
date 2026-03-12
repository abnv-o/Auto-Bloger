import { getArticles, getPillars } from '$lib/api.js';

export async function load() {
    const [articles, pillars] = await Promise.all([
        getArticles({ status: 'published', limit: 9 }),
        getPillars()
    ]);
    return { articles, pillars };
}