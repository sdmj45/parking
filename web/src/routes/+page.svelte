<script lang="ts">
	import { onMount } from 'svelte';
	import { goto } from '$app/navigation';
	import { base } from '$lib/base';
	import { LANGS, SLUG, type Lang } from '$lib/i18n';

	onMount(() => {
		const pref = navigator.language.slice(0, 2) as Lang;
		goto(`${base}/${SLUG[LANGS.includes(pref) ? pref : 'fr']}`, { replaceState: true });
	});
</script>

<svelte:head><meta http-equiv="refresh" content="0; url={base}/fr" /></svelte:head>
<p style="padding:1rem"><a href="{base}/fr">Français</a> · <a href="{base}/en">English</a> · <a href="{base}/zh-Hans">中文</a></p>
