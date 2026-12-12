import { describe, it, expect, vi, beforeEach } from 'vitest';

vi.mock('$lib/base', () => ({ base: '/parking' }));

const reply = (routes: Record<string, { ok: boolean; body?: unknown }>) =>
	vi.fn(async (url: string) => {
		const r = routes[url.replace('/parking/places/', '')] ?? { ok: false };
		return { ok: r.ok, json: async () => r.body } as Response;
	});

describe('placesIn failure reporting', () => {
	beforeEach(() => vi.resetModules());

	it('reports a failure when the index cannot be loaded, then recovers', async () => {
		vi.stubGlobal('fetch', reply({ 'index.json': { ok: false } }));
		const m = await import('./placeTiles');
		expect(await m.placesIn([2, 48, 3, 49])).toEqual([]);
		expect(m.placesFailed()).toBe(true);
		vi.stubGlobal('fetch', reply({ 'index.json': { ok: true, body: { cell: 1, cells: ['2_48'] } }, '2_48.json': { ok: true, body: [{ id: 'a' }] } }));
		expect(await m.placesIn([2.1, 48.1, 2.2, 48.2])).toHaveLength(1);
		expect(m.placesFailed()).toBe(false);
	});

	it('reports a failure when a tile cannot be loaded', async () => {
		vi.stubGlobal('fetch', reply({ 'index.json': { ok: true, body: { cell: 1, cells: ['2_48'] } }, '2_48.json': { ok: false } }));
		const m = await import('./placeTiles');
		expect(await m.placesIn([2.1, 48.1, 2.2, 48.2])).toEqual([]);
		expect(m.placesFailed()).toBe(true);
	});
});
