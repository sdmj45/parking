// Workers 入口（替代 Cloudflare Pages Functions）。只有 /parking/api/* 会进到这里（wrangler 的 assets.run_worker_first），
// 其余请求全部由静态资源直接返回，不计入 Workers 请求额度。
// 原 functions/ 下的处理函数原样复用：同样的 context（request、env、data、next、params、waitUntil），
// 同样的方法分派（onRequestGet / onRequestPost / onRequest），/api/admin/* 先经过 _middleware。
// 传给函数的 request 已去掉站点前缀（/parking），函数内部看到的路径与 Pages 时一致。
// 新增或删除 functions/api 下的文件后，需同步本文件的路由表（worker.test.ts 会检查）。
import * as r0 from '../functions/api/admin/callback';
import * as r1 from '../functions/api/admin/features';
import * as r2 from '../functions/api/admin/feedback';
import * as r3 from '../functions/api/admin/login';
import * as r4 from '../functions/api/admin/logout';
import * as r5 from '../functions/api/admin/photos';
import * as r6 from '../functions/api/admin/places';
import * as r7 from '../functions/api/admin/publish';
import * as r8 from '../functions/api/admin/reviews';
import * as r9 from '../functions/api/admin/streets';
import * as r10 from '../functions/api/auth/callback';
import * as r11 from '../functions/api/auth/login';
import * as r12 from '../functions/api/auth/logout';
import * as r13 from '../functions/api/auth/me';
import * as r14 from '../functions/api/feedback';
import * as r15 from '../functions/api/photos/file';
import * as r16 from '../functions/api/photos';
import * as r17 from '../functions/api/reviews';
import * as r18 from '../functions/api/route-rank';
import * as adminMiddleware from '../functions/api/admin/_middleware';

export const BASE = '/parking';

type Handler = (ctx: Record<string, unknown>) => Response | Promise<Response>;
type Mod = Record<string, unknown>;

export const ROUTES: Record<string, Mod> = {
	'/api/admin/callback': r0,
	'/api/admin/features': r1,
	'/api/admin/feedback': r2,
	'/api/admin/login': r3,
	'/api/admin/logout': r4,
	'/api/admin/photos': r5,
	'/api/admin/places': r6,
	'/api/admin/publish': r7,
	'/api/admin/reviews': r8,
	'/api/admin/streets': r9,
	'/api/auth/callback': r10,
	'/api/auth/login': r11,
	'/api/auth/logout': r12,
	'/api/auth/me': r13,
	'/api/feedback': r14,
	'/api/photos/file': r15,
	'/api/photos': r16,
	'/api/reviews': r17,
	'/api/route-rank': r18,
};

const pick = (mod: Mod, method: string): Handler | undefined =>
	(mod[`onRequest${method[0]}${method.slice(1).toLowerCase()}`] ?? mod.onRequest) as Handler | undefined;

export async function handle(request: Request, env: Record<string, unknown>, ctx: { waitUntil(p: Promise<unknown>): void }): Promise<Response> {
	const url = new URL(request.url);
	if (!url.pathname.startsWith(BASE + '/')) return new Response('Not found', { status: 404 });
	const path = url.pathname.slice(BASE.length).replace(/\/$/, '') || '/';
	const mod = ROUTES[path];
	if (!mod) return new Response(JSON.stringify({ error: 'not_found' }), { status: 404, headers: { 'content-type': 'application/json' } });
	const handler = pick(mod, request.method);
	if (!handler) return new Response(JSON.stringify({ error: 'method_not_allowed' }), { status: 405, headers: { 'content-type': 'application/json' } });
	url.pathname = path;
	const inner = new Request(url.toString(), request);
	const data: Record<string, unknown> = {};
	const base = { request: inner, env, data, params: {}, waitUntil: (p: Promise<unknown>) => ctx.waitUntil(p), passThroughOnException: () => {}, functionPath: path };
	const run = () => Promise.resolve(handler({ ...base, next: () => Promise.resolve(new Response('Not found', { status: 404 })) }));
	if (path.startsWith('/api/admin/')) {
		const mw = adminMiddleware.onRequest as unknown as Handler;
		return mw({ ...base, next: run });
	}
	return run();
}

export default { fetch: handle };
