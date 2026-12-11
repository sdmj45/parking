<script lang="ts">
	import { onMount } from 'svelte';
	import { t, type Lang } from '$lib/i18n';
	let { lang }: { lang: Lang } = $props();
	type BIP = Event & { prompt: () => Promise<void>; userChoice: Promise<{ outcome: string }> };
	let deferred = $state<BIP | null>(null);
	let ios = $state(false);
	let hint = $state(false);
	let show = $state(false);
	onMount(() => {
		const standalone = matchMedia('(display-mode: standalone)').matches || (navigator as { standalone?: boolean }).standalone === true;
		if (standalone) return;
		show = true;
		ios = /iphone|ipad|ipod/i.test(navigator.userAgent) || (navigator.platform === 'MacIntel' && navigator.maxTouchPoints > 1);
		const on = (e: Event) => { e.preventDefault(); deferred = e as BIP; };
		const done = () => { deferred = null; show = false; hint = false; };
		addEventListener('beforeinstallprompt', on);
		addEventListener('appinstalled', done);
		return () => { removeEventListener('beforeinstallprompt', on); removeEventListener('appinstalled', done); };
	});
	async function install() {
		if (deferred) { const d = deferred; deferred = null; await d.prompt(); await d.userChoice.catch(() => null); }
		else hint = !hint;
	}
</script>

{#if show}
	<button class="inst" onclick={install} aria-label={t(lang, 'install')} title={t(lang, 'install')}><svg viewBox="0 0 24 24" aria-hidden="true"><path d="M12 15V3M7 10l5 5 5-5M5 21h14"/></svg><span>{t(lang, 'install')}</span></button>
	{#if hint}<div class="hint" role="status">{ios ? t(lang, 'iosInstall') : t(lang, 'installManual')}</div>{/if}
{/if}

<style>
	.inst { display: inline-flex; align-items: center; gap: 6px; min-height: 38px; color: var(--cy-navy); background: var(--cy-surface); border: 1px solid var(--cy-border); border-radius: var(--cy-radius-sm); padding: 0 12px; font: inherit; font-size: 0.88rem; font-weight: 600; cursor: pointer; white-space: nowrap; }
	.inst:hover { background: var(--cy-bg); }
	.inst svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 2; stroke-linecap: round; stroke-linejoin: round; }
	@media (max-width: 640px) { .inst { padding: 0 9px; } .inst span { display: none; } }
	.hint { position: absolute; top: 100%; left: 0.5rem; right: 0.5rem; z-index: 5; background: var(--cy-navy); color: #fff; padding: 0.6rem 0.8rem; border-radius: 0.5rem; font-size: 0.9rem; }
</style>
