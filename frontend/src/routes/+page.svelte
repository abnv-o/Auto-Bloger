<script>
    let { data } = $props();
    const { articles, pillars } = data;
</script>

<svelte:head>
    <title>SmartCents — Personal Finance Made Simple</title>
    <meta name="description" content="Practical personal finance advice for real people" />
</svelte:head>

<section class="bg-emerald-600 text-white py-20 px-6">
    <div class="max-w-4xl mx-auto text-center">
        <h1 class="text-5xl font-bold mb-4">SmartCents</h1>
        <p class="text-xl text-emerald-100">Practical personal finance advice for real people</p>
    </div>
</section>

<section class="max-w-6xl mx-auto px-6 py-12">
    <h2 class="text-2xl font-bold text-gray-800 mb-6">Browse by Topic</h2>
    <div class="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-5 gap-4">
        {#each pillars as pillar}
        <a href="/category/{pillar.id}"
           class="bg-white border border-gray-200 rounded-xl p-4 hover:border-emerald-400 hover:shadow-md transition-all text-center group">
            <p class="text-sm font-semibold text-gray-700 group-hover:text-emerald-600 leading-tight">
                {pillar.pillar_title}
            </p>
            <p class="text-xs text-gray-400 mt-1">{pillar.article_count} articles</p>
        </a>
        {/each}
    </div>
</section>

<section class="max-w-6xl mx-auto px-6 pb-16">
    <h2 class="text-2xl font-bold text-gray-800 mb-6">Latest Articles</h2>
    {#if articles.length === 0}
        <p class="text-gray-500">No published articles yet.</p>
    {:else}
        <div class="grid md:grid-cols-2 lg:grid-cols-3 gap-6">
            {#each articles as article}
            <a href="/{article.slug}"
               class="bg-white border border-gray-200 rounded-xl p-6 hover:shadow-lg hover:border-emerald-300 transition-all flex flex-col">
                <span class="text-xs text-emerald-600 font-semibold uppercase tracking-wide mb-2">
                    {article.pillar_title || 'General'}
                </span>
                <h3 class="text-lg font-bold text-gray-800 mb-2 leading-snug flex-1">
                    {article.title}
                </h3>
                <p class="text-sm text-gray-500 line-clamp-2 mb-4">
                    {article.meta_description || ''}
                </p>
                <div class="flex items-center justify-between mt-auto">
                    <span class="text-xs text-gray-400">{article.word_count} words</span>
                    <span class="text-xs text-emerald-600 font-medium">Read →</span>
                </div>
            </a>
            {/each}
        </div>
    {/if}
</section>