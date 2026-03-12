<script>
    import '../app.css';
    let { children } = $props();
</script>

<nav class="bg-white border-b border-gray-200 sticky top-0 z-50">
    <div class="max-w-6xl mx-auto px-6 py-4 flex items-center justify-between">
        <a href="/" class="text-xl font-bold text-emerald-600">SmartCents</a>
        <div class="flex gap-6 text-sm text-gray-600">
            <a href="/" class="hover:text-emerald-600">Home</a>
        </div>
    </div>
</nav>

<main>
    {@render children()}
</main>

<footer class="bg-gray-50 border-t border-gray-200 mt-16 py-8">
    <div class="max-w-6xl mx-auto px-6 text-center text-sm text-gray-400">
        <p>© {new Date().getFullYear()} SmartCents. All rights reserved.</p>
    </div>
</footer>