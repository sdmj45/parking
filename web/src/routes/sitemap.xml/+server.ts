import { SITE_URL } from '$lib/config';
import { LANGS, SLUG } from '$lib/i18n';
import { indexedCommune } from '$lib/seo';
import { communes } from '$lib/server/communes';

export const prerender = true;
export const GET = () => {
	const paths = ['', '/legal', '/faq', '/data', ...communes.filter((c) => indexedCommune(c.slug)).map((c) => `/parking/${c.slug}`)] // 详情页不进 sitemap（noindex）;
	const esc = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
	const urls = paths.flatMap((p) => LANGS.map((l) => `<url><loc>${esc(`${SITE_URL}/${SLUG[l]}${p}`)}</loc>${LANGS.map((a) => `<xhtml:link rel="alternate" hreflang="${SLUG[a]}" href="${esc(`${SITE_URL}/${SLUG[a]}${p}`)}"/>`).join('')}</url>`));
	return new Response(`<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">${urls.join('')}</urlset>`, { headers: { 'content-type': 'application/xml' } });
};
