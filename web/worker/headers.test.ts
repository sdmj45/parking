import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';

describe('_headers', () => {
	const h = readFileSync(new URL('../_headers', import.meta.url), 'utf8');
	it('ships a Report-Only CSP for /parking/* (observation only, never enforcing)', () => {
		expect(h).toMatch(/^\/parking\/\*/m);
		expect(h).toContain('Content-Security-Policy-Report-Only:');
		expect(h).toContain('X-Content-Type-Options: nosniff');
		expect(h).toContain('Referrer-Policy: strict-origin-when-cross-origin');
		expect(h).toContain('Permissions-Policy: geolocation=(self)');
		expect(h).not.toMatch(/^\s*Content-Security-Policy:/m);
	});
});
