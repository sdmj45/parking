<script lang="ts">
	/** Texte indexable sous la carte : d'où viennent les données, combien de lieux, avec des chiffres comptés au build. */
	import { SITE_URL } from '$lib/config';
	import { t, type Lang } from '$lib/i18n';
	export interface AboutStats { places: number; detailed: number; layers: Record<string, number>; updated: string }
	let { lang, stats }: { lang: Lang; stats: AboutStats } = $props();
	const loc = $derived(lang === 'zh' ? 'zh-CN' : lang);
	const n = (x: number) => x.toLocaleString(loc);
	const layerText = $derived(
		['ev', 'pmr', 'delivery', 'street'].filter((k) => stats.layers[k]).map((k) => `${t(lang, 'layer_' + k)} : ${n(stats.layers[k])}`).join(' · ')
	);
	const L = $derived({
		fr: {
			h: 'À propos de ces données',
			a: `La carte recense ${n(stats.places)} lieux de stationnement en France métropolitaine, dont ${n(stats.detailed)} en Île-de-France avec une fiche détaillée (tarifs, horaires, places). Les autres viennent d’OpenStreetMap et ne sont pas tous renseignés.`,
			b: `Couches affichables sur la carte : ${layerText}.`,
			c: `Sources : Ville de Paris, Île-de-France Mobilités, data.gouv.fr et OpenStreetMap (ODbL).${stats.updated ? ` Dernière vérification enregistrée : ${stats.updated}.` : ''} Aucune place libre en temps réel n’est affichée.`,
			more: 'Voir aussi', cards: 'Cartes cadeaux'
		},
		en: {
			h: 'About this data',
			a: `The map lists ${n(stats.places)} parking places across mainland France, including ${n(stats.detailed)} in Île-de-France with a detailed page (fees, hours, spaces). The others come from OpenStreetMap and are not all fully described.`,
			b: `Map layers: ${layerText}.`,
			c: `Sources: City of Paris, Île-de-France Mobilités, data.gouv.fr and OpenStreetMap (ODbL).${stats.updated ? ` Latest recorded check: ${stats.updated}.` : ''} No real-time free spaces are shown.`,
			more: 'See also', cards: 'Gift cards'
		},
		zh: {
			h: '关于这些数据',
			a: `地图收录法国本土 ${n(stats.places)} 个停车地点，其中法兰西岛 ${n(stats.detailed)} 个有详情页（收费、时间、车位）。其余来自 OpenStreetMap，信息不一定完整。`,
			b: `地图图层：${layerText}。`,
			c: `数据来源：巴黎市政府、法兰西岛交通局、data.gouv.fr 和 OpenStreetMap（ODbL）。${stats.updated ? `最近一次记录的核对日期：${stats.updated}。` : ''}不显示实时空位。`,
			more: '另见', cards: '礼品卡'
		}
	}[lang]);
	const home = $derived(lang === 'zh' ? 'zh-Hans' : lang);
	// SITE_URL ends in /parking; the home page and Cards live at the domain root.
	const root = new URL(SITE_URL).origin;
</script>

<details class="about" id="about">
	<summary>{L.h}</summary>
	<p>{L.a}</p>
	<p>{L.b}</p>
	<p>{L.c}</p>
	<p>{L.more} : <a href="{root}/{home}/">Couyaya</a> · <a href="{root}/cards/">{L.cards}</a> · <a href="https://learn.couyaya.com/decouvrir">Couyaya Learn</a> · <a href="https://learn.couyaya.com/code">Code de la route</a></p>
</details>

<style>
	.about { padding: 0.4rem 0.8rem 0.8rem; font-size: 0.82rem; line-height: 1.5; color: #687786; border-top: 1px solid #e5eaf1; }
	.about summary { cursor: pointer; font-weight: 600; color: #172b4d; }
	.about p { margin: 0.35rem 0; }
	.about a { color: #0e7490; }
</style>
