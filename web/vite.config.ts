import adapter from '@sveltejs/adapter-static';
import { sveltekit } from '@sveltejs/kit/vite';
import { defineConfig } from 'vitest/config';

// 站点挂在母站 couyaya.com 的 /parking/ 子目录下（Workers 路由 couyaya.com/parking/*）
declare const process: { env: Record<string, string | undefined> };
const BASE = (process.env.BASE_PATH ?? '/parking') as '' | `/${string}`;
process.env.VITE_BASE_PATH = BASE; // 供 $lib/base 使用

export default defineConfig({
	test: { exclude: ['e2e/**', 'node_modules/**'] },
	plugins: [sveltekit({ alias: { '$lib': 'src/lib' }, paths: { base: BASE }, adapter: adapter({ fallback: '404.html' }), prerender: { handleHttpError: 'warn' }, inlineStyleThreshold: 20000 })]
});
