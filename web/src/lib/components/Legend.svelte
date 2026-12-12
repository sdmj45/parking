<script lang="ts">
	import { onMount } from 'svelte';
	import { t, type Lang } from '$lib/i18n';
	import { FEE_COLOR } from '$lib/places';
	import { FEES, FEE_MARK, KINDS, drawIcon, type Kind } from '$lib/mapIcons';
	let { lang }: { lang: Lang } = $props();
	let imgs = $state<Partial<Record<Kind, string>>>({});
	// 与地图使用同一套绘制函数，图例和地图图标保证一致
	onMount(() => {
		for (const k of KINDS) {
			const d = drawIcon(k, '#687786', 1), c = document.createElement('canvas');
			c.width = d.width; c.height = d.height; c.getContext('2d')!.putImageData(d, 0, 0);
			imgs[k] = c.toDataURL();
		}
	});
</script>

<details class="legend">
	<summary>
		<span class="title">{t(lang, 'legend')}</span>
		<span class="fees">{#each FEES as f}<span><i style="background:{FEE_COLOR[f]}" aria-hidden="true">{FEE_MARK[f]}</i>{t(lang, f)}</span>{/each}</span>
	</summary>
	<ul>
		<li><i class="q" style="background:{FEE_COLOR.unknown}" aria-hidden="true">{FEE_MARK.unknown}</i>{t(lang, 'legendUnknownFee')}</li>
		{#each KINDS as k}<li>{#if imgs[k]}<img src={imgs[k]} width="22" height="22" alt="" />{:else}<span class="ph"></span>{/if}{t(lang, 'kind_' + k)}</li>{/each}
		<li><span class="cl">12</span>{t(lang, 'legendCluster')}</li>
		<li><span class="seg"><i style="background:#16a34a"></i><i style="background:#ea580c"></i><i style="background:#687786"></i></span>{t(lang, 'legendSeg')}</li>
		<li><span class="seg"><i style="background:#ea580c;opacity:.55"></i></span>{t(lang, 'legendPart')}</li>
		<li><span class="area"></span>{t(lang, 'legendArea')}</li>
		<li><span class="seg"><i style="background:repeating-linear-gradient(90deg,#687786 0 5px,transparent 5px 9px)"></i></span>{t(lang, 'legendInfer')}</li>
		<li><span class="dot"></span>{t(lang, 'legendDot')}</li>
		<li><span class="me"></span>{t(lang, 'legendMe')}</li>
	</ul>
</details>

<style>
	.legend { position: absolute; left: 0.5rem; top: 0.5rem; max-height: 70%; overflow: auto; z-index: 2; background: #fff; border: 1px solid #e5eaf1; border-radius: 0.75rem; padding: 0.45rem 0.65rem; box-shadow: 0 6px 18px -8px rgb(23 43 77 / 0.4); font-size: 0.8rem; max-width: 18rem; }
	.seg { display: inline-flex; flex-direction: column; gap: 2px; width: 22px; flex: none; }
	.seg i { height: 4px; border-radius: 2px; display: block; }
	.area { width: 22px; height: 14px; flex: none; background: rgb(234 88 12 / 0.4); border: 2px solid #ea580c; box-sizing: border-box; }
	.dot { width: 12px; height: 12px; margin: 0 5px; flex: none; border-radius: 50%; background: #16a34a; border: 2px solid #fff; box-shadow: 0 0 2px rgb(0 0 0 / 0.4); }
	.me { width: 14px; height: 14px; margin: 0 4px; flex: none; border-radius: 50%; background: #172b4d; border: 3px solid #fff; box-shadow: 0 0 0 4px rgb(37 99 235 / 0.25); }
	summary { cursor: pointer; list-style: none; }
	summary::-webkit-details-marker { display: none; }
	.title { display: block; font-weight: 700; color: #172b4d; margin-bottom: 0.25rem; }
	.title::after { content: ' ▾'; }
	details[open] .title::after { content: ' ▴'; }
	ul { list-style: none; margin: 0.4rem 0; padding: 0; display: grid; gap: 0.2rem; }
	li { display: flex; align-items: center; gap: 0.4rem; }
	.ph { width: 22px; height: 22px; }
	.cl { width: 22px; height: 22px; border-radius: 50%; background: #172b4d; color: #fff; display: inline-flex; align-items: center; justify-content: center; font-size: 0.7rem; border: 2px solid #fff; box-sizing: border-box; box-shadow: 0 0 2px rgb(0 0 0 / 0.4); }
	.fees { display: grid; grid-template-columns: auto auto; gap: 0.25rem 0.7rem; }
	@media (max-width: 640px) { .legend { max-width: calc(100% - 11rem); } .fees { grid-template-columns: auto; } }
	.q { width: 1.05rem; height: 1.05rem; flex: none; border-radius: 50%; display: inline-grid; place-items: center; color: #fff; font-style: normal; font-size: 0.7rem; font-weight: 800; margin: 0 0.15rem; }
	.fees span { display: inline-flex; align-items: center; gap: 0.3rem; }
	.fees i { width: 1.05rem; height: 1.05rem; flex: none; border-radius: 50%; display: inline-grid; place-items: center; color: #fff; font-style: normal; font-size: 0.7rem; font-weight: 800; }
</style>
