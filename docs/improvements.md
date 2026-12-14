# 改进清单（路边停车扩展到大城市之后）

状态：todo / done / watch。做不完的下次接着做。

| # | 项目 | 状态 |
|---|---|---|
| 1 | 南特 Bleue/Piétonne、`localisation-du-stationnement-payant`（22035 个面，含 `type_zone`）语义待核对后再并入；价格另需官方价目表 | todo |
| 2 | 雷恩、波尔多、南特只有区色/"Zone unique"，没有价格：找官方价目 CSV（data.gouv.fr）再补，不猜 | todo |
| 3 | 图卢兹 `stationnement-reglementation-zones`（面）未用；`payant='F'` 路段不等于免费，故不画 | watch |
| 4 | 斯特拉斯堡免费/蓝区约 1.5 万条线使 street 图层变大（单格最大约 0.7 MB）；若加载变慢，改为只在缩放 ≥17 显示或合并相邻线 | watch |
| 5 | 马赛/尼斯/蒙彼利埃/里尔/里昂：流水线首次运行后看人工清单；每季度重查门户是否新增路边数据 | todo |
| 6 | 每周 `build_osm_street` 会重建 street 目录，城市脚本下载失败时这些城市当周缺图层：给城市脚本加"失败则沿用上次 tile"或缓存 | todo |
| 7 | 新城市没有详情页/城市页（详情页只给法兰西岛，受 Cloudflare 20000 文件限制），仅地图卡片；如需 SEO 再评估文件预算 | watch |
| 8 | 地图卡片来源标签已加入 5 城（`+page.svelte` SRC） | done |
