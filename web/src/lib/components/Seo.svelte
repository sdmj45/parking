<script lang="ts">
	import { LANGS, SLUG, type Lang } from '$lib/i18n';
	import { siteName, brandTag, SITE_URL, INDEXABLE } from '$lib/config';
	// path：不含语言前缀的路径，例如 "" 、"/legal"、"/place/xxx"
	// noindex：模板页（详情页等）即使正式上线也不收录，但链接照常跟随
	let { lang, path, title, description, jsonld, noindex = false }: { lang: string; path: string; title: string; description: string; jsonld?: object; noindex?: boolean } = $props();
	// JSON-LD 注入 <script>：转义 < 防止提前结束标签
	const ld = $derived(jsonld ? JSON.stringify(jsonld).replace(/</g, '\\u003c') : '');
	const name = $derived(siteName(lang));
	const full = $derived(`${title === name ? title : `${title} · ${name}`} · ${brandTag(lang)}`);
</script>

<svelte:head>
	<title>{full}</title>
	{#if INDEXABLE && noindex}<meta name="robots" content="noindex, follow" />{/if}
	<meta name="description" content={description} />
	<link rel="canonical" href="{SITE_URL}/{SLUG[lang as Lang] ?? lang}{path}" />
	{#each LANGS as l}<link rel="alternate" hreflang={SLUG[l]} href="{SITE_URL}/{SLUG[l]}{path}" />{/each}
	<link rel="alternate" hreflang="x-default" href="{SITE_URL}/fr{path}" />
	<meta property="og:title" content={full} />
	<meta property="og:description" content={description} />
	<meta property="og:type" content="website" />
	<meta property="og:url" content="{SITE_URL}/{SLUG[lang as Lang] ?? lang}{path}" />
	<meta property="og:site_name" content={name} />
	<meta property="og:image" content="{SITE_URL}/og.png" />
	<meta property="og:locale" content={lang === 'zh' ? 'zh_CN' : lang === 'en' ? 'en_GB' : 'fr_FR'} />
	<meta name="twitter:card" content="summary_large_image" />
	{#if ld}{@html `<script type="application/ld+json">${ld}</script>`}{/if}
</svelte:head>
