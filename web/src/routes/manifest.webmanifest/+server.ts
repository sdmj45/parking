import { base } from '$lib/base';
import { BRAND, siteName } from '$lib/config';
export const prerender = true;
export const GET = () =>
	new Response(
		JSON.stringify({
			name: siteName('en'),
			short_name: BRAND || 'Parking',
			id: '/',
			start_url: `${base}/`,
			scope: `${base}/`,
			description: 'Parking map: Paris & Île-de-France',
			display: 'standalone',
			background_color: '#ffffff',
			theme_color: '#12365b',
			icons: [
				{ src: `${base}/icon-192.png`, sizes: '192x192', type: 'image/png', purpose: 'any' },
				{ src: `${base}/icon-512.png`, sizes: '512x512', type: 'image/png', purpose: 'any' },
				{ src: `${base}/icon-maskable-512.png`, sizes: '512x512', type: 'image/png', purpose: 'maskable' },
				{ src: `${base}/icon.svg`, sizes: 'any', type: 'image/svg+xml', purpose: 'any' }
			]
		}),
		{ headers: { 'content-type': 'application/manifest+json' } }
	);
