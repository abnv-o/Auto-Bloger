<script>
    let { data } = $props();
    const { pillar } = data;
</script>

<svelte:head>
    <title>{pillar.pillar_title} — SmartCents</title>
    <meta name="description" content={pillar.pillar_description || ''} />
</svelte:head>

<div class="max-w-4xl mx-auto px-6 py-12">
    <a href="/" class="text-sm text-emerald-600 hover:underline">← All Topics</a>

    <div class="mt-6 mb-10">
        <h1 class="text-3xl font-bold text-gray-900">{pillar.pillar_title}</h1>
        <p class="text-gray-500 mt-2">{pillar.pillar_description || ''}</p>
        <p class="text-sm text-emerald-600 mt-2">{pillar.article_count} articles</p>
    </div>

    {#if pillar.articles.length === 0}
        <p class="text-gray-400">No published articles in this category yet.</p>
    {:else}
        <div class="space-y-4">
            {#each pillar.articles as article}
            <a href="/{article.slug}"
               class="block bg-white border border-gray-200 rounded-xl p-6 hover:border-emerald-300 hover:shadow-md transition-all">
                <h2 class="text-lg font-bold text-gray-800">{article.title}</h2>
                <p class="text-sm text-gray-500 mt-1">{article.meta_description || ''}</p>
                <span class="text-xs text-emerald-600 font-medium mt-2 block">Read article →</span>
            </a>
            {/each}
        </div>
    {/if}
</div>