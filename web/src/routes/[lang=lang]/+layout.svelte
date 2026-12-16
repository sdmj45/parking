<script lang="ts">
	import { base } from '$lib/base';
	import { page } from '$app/state';
	import { LANGS, LANG_NAMES, t, type Lang, toLang, SLUG } from '$lib/i18n';
	import { siteName } from '$lib/config';
	import { feature } from '$lib/features';
	import InstallApp from '$lib/components/InstallApp.svelte';
	import ReminderScheduler from '$lib/components/ReminderScheduler.svelte';

	let { children } = $props();
	const lang = $derived(toLang(page.params.lang));
	const rest = $derived(page.url.pathname.slice(base.length).replace(/^\/(fr|en|zh-Hans)/, ''));
	const SHORT: Record<Lang, string> = { fr: 'FR', en: 'EN', zh: '中文' };
	let open = $state(false);
	$effect(() => { page.url.pathname; open = false; });
	$effect(() => { document.documentElement.lang = SLUG[lang]; });
</script>

<header class="cy-header cy-app-header">
	<div class="cy-header-inner">
		<a class="cy-logo" href="/{SLUG[lang]}/" aria-label="Couyaya" data-sveltekit-reload><picture><source srcset="{base}/images/couyaya-logo-96.webp 1x, {base}/images/couyaya-logo-160.webp 2x" type="image/webp" /><img src="{base}/images/couyaya-logo-96.png" width="145" height="96" alt="Couyaya" /></picture></a>
		<a class="cy-app-title" href="{base}/{SLUG[lang]}">{siteName(lang)}</a>
		<div class="cy-app-actions">
			<InstallApp {lang} />
			<nav class="cy-langs" aria-label="Language">{#each LANGS as l}<a href="{base}/{SLUG[l]}{rest}" hreflang={SLUG[l]} lang={SLUG[l]} title={LANG_NAMES[l]} aria-current={l === lang ? 'true' : undefined}>{SHORT[l]}</a>{/each}</nav>
			<button class="menu" aria-expanded={open} aria-label={t(lang, 'menu')} onclick={() => (open = !open)}>{#if open}<svg class="cy-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M18 6 6 18M6 6l12 12"/></svg>{:else}<svg class="cy-icon" viewBox="0 0 24 24" aria-hidden="true"><path d="M4 6h16M4 12h16M4 18h16"/></svg>{/if}</button>
		</div>
	</div>
	<nav class="drop" hidden={!open} onclick={() => (open = false)} role="presentation">
			{#if feature('favorites')}<a href="{base}/{SLUG[lang]}/favorites">★ {t(lang, 'favorites')}</a>{/if}
			<a href="{base}/{SLUG[lang]}/faq">{t(lang, 'faq')}</a>
			<a href="{base}/{SLUG[lang]}/data">{t(lang, 'opendata')}</a>
			<a href="{base}/{SLUG[lang]}/legal">{t(lang, 'legal')}</a>
			<a href="mailto:contact@couyaya.com">{t(lang, 'contact')}</a>
	</nav>
</header>
<ReminderScheduler {lang} />
<main>
	{@render children()}
	<!-- The map page already has these links in its "about" block. -->
	{#if rest !== ''}<p class="learn-links"><a href="https://learn.couyaya.com/decouvrir">Couyaya Learn</a> · <a href="https://learn.couyaya.com/code">Code de la route</a></p>{/if}
</main>

<style>
	.learn-links { text-align: center; padding: 0 1rem 1.5rem; font-size: .9rem; }
	:global(body) { display: flex; flex-direction: column; background: var(--cy-bg); }
	header { z-index: 10; flex: none; }
	.cy-app-title { text-decoration: none; }
	.menu { display: grid; place-items: center; width: 38px; height: 38px; border: 1px solid var(--cy-border); border-radius: var(--cy-radius-sm); background: var(--cy-surface); color: var(--cy-navy); cursor: pointer; }
	.menu:hover { background: var(--cy-bg); }
	.drop { position: absolute; top: 100%; right: 12px; min-width: 220px; display: flex; flex-direction: column; padding: 6px; background: var(--cy-surface); border: 1px solid var(--cy-border); border-radius: var(--cy-radius); box-shadow: var(--cy-shadow); }
	.drop[hidden] { display: none; }
	.drop a { color: var(--cy-text); text-decoration: none; font-size: 0.95rem; font-weight: 500; padding: 10px 12px; border-radius: 8px; }
	.drop a:hover { background: var(--cy-bg); color: var(--cy-navy); }
	main { flex: 1; min-height: 0; position: relative; }
	@media (max-width: 640px) { .cy-langs a { min-width: 30px; padding: 5px 6px; } }
	/* Narrow phones: give the tool name room so it is not cut to "Station…". */
	@media (max-width: 400px) { .cy-langs a { min-width: 0; padding: 6px 5px; } .cy-app-actions { gap: 3px; } }
</style>
