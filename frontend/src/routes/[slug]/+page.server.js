import { getArticle } from '$lib/api.js';
import { error } from '@sveltejs/kit';

export async function load({ params }) {
    const article = await getArticle(params.slug);
    if (!article) throw error(404, 'Article not found');
    return { article };
}