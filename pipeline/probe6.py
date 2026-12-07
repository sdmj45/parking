"""诊断“官网找到了却 0 个候选页”的市镇：对每个市镇只打印数量和状态码（首页状态、robots 是否禁止、链接数、sitemap 状态与条目数、关键词命中数），不打印页面内容。"""
import os, re, sys, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import cf, discover, fetch

st = cf.Store()
rows = st.query("SELECT insee, name FROM communes WHERE status='manual' AND manual_reason='no_pages' ORDER BY insee")
print(f"no_pages 市镇 {len(rows)} 个")
for c in rows:
    home = discover.official_site(c)
    if not home: print(f"{c['insee']}: 没有官网地址"); continue
    host = urllib.parse.urlparse(home).netloc
    allowed = fetch.allowed(home)
    s, ct, data = fetch.get(home)
    links = discover.site_links(home) if s == 200 else []
    key = sum(1 for l, t in links if discover.KEY.search(urllib.parse.unquote(l) + " " + t))
    js = len(re.findall(rb"<script", data)) if s == 200 else 0
    sm = []
    for p in ("/sitemap.xml", "/sitemap_index.xml"):
        ss, cc, d = fetch.get(home.rstrip("/") + p); n = len(re.findall(rb"<loc>", d)) if ss == 200 else 0
        sm.append(f"{p}:{ss}/{n}")
    print(f"{c['insee']}: 首页 {s}（robots {'允许' if allowed else '禁止'}，{len(data)} 字节，脚本标签 {js}），链接 {len(links)}，关键词链接 {key}，{' '.join(sm)}")
