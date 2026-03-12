<script>
    import { marked } from 'marked';
    let { data } = $props();
    const { article } = data;

    const htmlContent = marked(article.article_body || '');
    const faqs = typeof article.faq === 'string' ? JSON.parse(article.faq) : (article.faq || []);
    const images = typeof article.image_suggestions === 'string'
        ? JSON.parse(article.image_suggestions)
        : (article.image_suggestions || []);
    const heroImage = images.find(i => i.position === 'hero');
</script>

<svelte:head>
    <title>{article.meta_title || article.title}</title>
    <meta name="description" content={article.meta_description || ''} />
</svelte:head>

<div class="max-w-3xl mx-auto px-6 pt-8">
    <nav class="text-sm text-gray-400">
        <a href="/" class="hover:text-emerald-600">Home</a>
        {#if article.pillar_title}
            <span class="mx-2">›</span>
            <a href="/category/{article.pillar_id}" class="hover:text-emerald-600">
                {article.pillar_title}
            </a>
        {/if}
        <span class="mx-2">›</span>
        <span class="text-gray-600">{article.title}</span>
    </nav>
</div>

<article class="max-w-3xl mx-auto px-6 py-8">
    <header class="mb-8">
        <span class="text-xs text-emerald-600 font-semibold uppercase tracking-wide">
            {article.pillar_title || 'Personal Finance'}
        </span>
        <h1 class="text-4xl font-bold text-gray-900 mt-2 mb-4 leading-tight">
            {article.title}
        </h1>
        <p class="text-xl text-gray-500">{article.meta_description || ''}</p>
        <div class="flex items-center gap-4 mt-4 text-sm text-gray-400">
            <span>{article.word_count} words</span>
            {#if article.published_at}
                <span>Published {new Date(article.published_at).toLocaleDateString('en-US', { year: 'numeric', month: 'long', day: 'numeric' })}</span>
            {/if}
        </div>
    </header>

    {#if heroImage}
    <div class="bg-emerald-50 border border-emerald-100 rounded-xl p-4 mb-8 text-sm text-gray-500 italic">
        📸 {heroImage.description}
        <br/><small>Search: "{heroImage.search_query}" on Unsplash</small>
    </div>
    {/if}

    <div class="prose prose-lg prose-emerald max-w-none">
        {@html htmlContent}
    </div>

    {#if faqs.length > 0}
    <section class="mt-12 border-t pt-8">
        <h2 class="text-2xl font-bold text-gray-800 mb-6">Frequently Asked Questions</h2>
        <div class="space-y-4">
            {#each faqs as faq}
            <details class="bg-gray-50 rounded-xl p-5 cursor-pointer">
                <summary class="font-semibold text-gray-800 list-none">{faq.question}</summary>
                <p class="mt-3 text-gray-600 leading-relaxed">{faq.answer}</p>
            </details>
            {/each}
        </div>
    </section>
    {/if}

    <div class="mt-12 pt-8 border-t">
        <a href="/" class="text-emerald-600 font-semibold hover:underline">← Back to all articles</a>
    </div>
</article>