import { base } from '$lib/base';
// 按视野加载停车地点：0.1° 网格分块（构建时由 scripts/build-place-tiles.mjs 生成）
import type { Place } from './places';

export const PLACES_MIN_ZOOM = 10;
type Index = { cell: number; cells: string[] };
let indexP: Promise<Index> | null = null;
let failures = 0;
let failed = false;
/** 最近一次 placesIn 是否有数据拉取失败（供界面提示） */
export const placesFailed = () => failed;
const index = () =>
	(indexP ??= fetch(base + '/places/index.json')
		.then((r) => { if (!r.ok) throw new Error(String(r.status)); return r.json() as Promise<Index>; })
		.catch(() => { indexP = null; failures++; return { cell: 1, cells: [] } as Index; }));
const cache = new Map<string, Promise<Place[]>>();

export function loadTile(key: string): Promise<Place[]> {
	let p = cache.get(key);
	if (!p) {
		p = fetch(`${base}/places/${key}.json`).then((r) => (r.ok ? r.json() : Promise.reject(new Error(String(r.status))))).catch(() => { cache.delete(key); failures++; return []; });
		cache.set(key, p);
	}
	return p;
}

/** 视野 [w,s,e,n] 内、确有数据的格子里的全部地点 */
export async function placesIn(b: [number, number, number, number]): Promise<Place[]> {
	const f0 = failures;
	const idx = await index();
	const have = new Set(idx.cells);
	const keys: string[] = [];
	for (let cx = Math.floor(b[0] / idx.cell); cx <= Math.floor(b[2] / idx.cell); cx++)
		for (let cy = Math.floor(b[1] / idx.cell); cy <= Math.floor(b[3] / idx.cell); cy++) if (have.has(`${cx}_${cy}`)) keys.push(`${cx}_${cy}`);
	const out = (await Promise.all(keys.map(loadTile))).flat();
	if (failures > f0) failed = true;
	else if (keys.length) failed = false; // 空视野不清除已有失败提示
	return out;
}
