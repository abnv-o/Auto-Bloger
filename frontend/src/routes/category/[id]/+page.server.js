import { getPillar } from '$lib/api.js';
import { error } from '@sveltejs/kit';

export async function load({ params }) {
    const pillar = await getPillar(params.id);
    if (!pillar) throw error(404, 'Category not found');
    return { pillar };
}