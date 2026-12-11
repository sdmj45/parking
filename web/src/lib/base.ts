// 站点子目录前缀（如 /parking），由 vite.config.ts 从 BASE_PATH 写入 VITE_BASE_PATH；与 kit 的 paths.base 一致
export const base: string = import.meta.env.VITE_BASE_PATH ?? '';
