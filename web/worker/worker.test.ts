import { describe, expect, it } from 'vitest';
import { readdirSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { ROUTES, handle } from './index';

const ctx = { waitUntil: () => {} };
const list = (dir: string): string[] =>
	readdirSync(dir).flatMap((f) => (statSync(join(dir, f)).isDirectory() ? list(join(dir, f)) : [join(dir, f)]));

describe('worker router', () => {
	it('registers every function file under functions/api', () => {
		const files = list('functions/api')
			.filter((f) => f.endsWith('.ts') && !f.includes('.test.') && !f.endsWith('_middleware.ts'))
			.map((f) => '/' + f.replace(/^functions\//, '').replace(/\.ts$/, ''));
		expect(Object.keys(ROUTES).sort()).toEqual(files.sort());
	});

	it('only serves under /parking and 404s unknown API paths', async () => {
		expect((await handle(new Request('https://x/api/feedback', { method: 'POST' }), {}, ctx)).status).toBe(404);
		expect((await handle(new Request('https://x/parking/api/nope'), {}, ctx)).status).toBe(404);
	});

	it('405s a method the function does not export', async () => {
		expect((await handle(new Request('https://x/parking/api/route-rank'), {}, ctx)).status).toBe(405);
	});

	it('runs the admin middleware before admin handlers (unconfigured → not 200)', async () => {
		const r = await handle(new Request('https://x/parking/api/admin/publish'), {}, ctx);
		expect(r.status).not.toBe(200);
		expect([401, 403, 503]).toContain(r.status);
	});
});
