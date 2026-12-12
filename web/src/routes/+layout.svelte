<script lang="ts">
	import { CF_ANALYTICS_TOKEN, INDEXABLE } from '$lib/config';
	import '$lib/couyaya.css'; // Couyaya design tokens (copy of couyaya.com src/couyaya.css)
	let { children } = $props();
</script>

<svelte:head>
	<!-- Umami: no query or hash (they can hold a position); production host only. -->
	<script defer src="https://cloud.umami.is/script.js" data-website-id="c2fded49-c8d5-406e-bebb-abf9aa089de5" data-tag="parking" data-domains="couyaya.com" data-do-not-track="true" data-exclude-search="true" data-exclude-hash="true"></script>
	{#if !INDEXABLE}<meta name="robots" content="noindex, nofollow" />{/if}
	{#if CF_ANALYTICS_TOKEN}<script defer src="https://static.cloudflareinsights.com/beacon.min.js" data-cf-beacon={JSON.stringify({ token: CF_ANALYTICS_TOKEN })}></script>{/if}
</svelte:head>

{@render children()}

<style>
	:global(html, body) { margin: 0; height: 100%; font-family: var(--cy-font); color: var(--cy-text); -webkit-font-smoothing: antialiased; }
	:global(html:lang(zh-Hans) body) { font-family: var(--cy-font-zh); }
	:global(a) { color: var(--cy-teal-ink); }
	:global(button, input, select, textarea) { font-family: inherit; }
	:global(h1, h2, h3) { color: var(--cy-navy); letter-spacing: -0.01em; }
</style>
