import { describe, expect, it } from 'vitest';
import { indexedCommune } from './seo';

describe('indexedCommune', () => {
	it('only the 20 Paris arrondissements', () => {
		for (let i = 1; i <= 20; i++) expect(indexedCommune(`paris-${i}`)).toBe(true);
		for (const s of ['paris', 'paris-0', 'paris-21', 'paris-94', 'boulogne-billancourt', 'paris-15-x']) expect(indexedCommune(s)).toBe(false);
	});
});
