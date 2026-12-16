// Figures for the crawlable "about the data" block: counted at build time, never typed by hand.
import layerIndex from '../../../static/layers/index.json';
import { places, detailPlaces } from '$lib/server/places';

const layers = (layerIndex as { layers: Record<string, { count: number }> }).layers;
const checked = places.map((p) => p.checked ?? '').filter(Boolean).sort();

export const load = () => ({
	about: {
		places: places.length,
		detailed: detailPlaces.length,
		layers: Object.fromEntries(Object.entries(layers).map(([k, v]) => [k, v.count])) as Record<string, number>,
		updated: checked.at(-1) ?? ''
	}
});
