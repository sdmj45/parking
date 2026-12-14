#!/usr/bin/env python3
"""把大城市（图卢兹、斯特拉斯堡、南特、雷恩、波尔多）官方开放数据里的路边收费/免费/蓝区并入"路边停车"图层。
用法: python3 -I scripts/build_city_streets.py [--restore <旧 street 目录>]      （必须在 build_osm_street.py 之后运行；可重复运行）
  ZONE_CACHE=<目录> 可指向预下载的 geojson（文件名见 SOURCES）。
只采用数据里明确写出的状态；价格数据集没有就不写价格（卡片显示来源，价格"待核实"）。详见 docs/data-sources.md「大城市路边数据」。"""
import json, math, os, sys, urllib.parse
from collections import defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_zone_streets as z
from build_osm_street import simplify, length_m, CELL

SRC_IDS = ("tls", "str", "nan", "ren", "bdx")

def ods(host, ds, **q):
    qs = ("?" + urllib.parse.urlencode(q)) if q else ""
    return f"https://{host}/api/explore/v2.1/catalog/datasets/{ds}/exports/geojson{qs}"

# 文件名 → 下载地址（只下载需要的行/字段，减小体积）
SOURCES = {
    "tls_voirie.geojson": ods("data.toulouse-metropole.fr", "stationnement-sur-voierie", where="payant='T'", select="motdir,commune,insee,reglementation,payant"),
    "str_payant.geojson": ods("data.strasbourg.eu", "stationnement-payant"),
    "str_voirie.geojson": ods("data.strasbourg.eu", "vo_st_stationmnt_vehi", where="occupation in ('gratuit','zone bleue')", select="occupation,rue,commune"),
    "nan_zones.geojson": ods("data.nantesmetropole.fr", "244400404_stationnement-nantes-zones"),
    "ren_payant.geojson": ods("data.rennesmetropole.fr", "stationnement_payant_rennes"),
    "ren_limit.geojson": ods("data.rennesmetropole.fr", "stationnement_duree_limitee", where="type_limitation='Zone bleue'"),
    "bdx_payant.geojson": ods("opendata.bordeaux-metropole.fr", "bor_sigstapayant"),
}
EV = {
    "tls": "Stationnement sur voirie (Toulouse Métropole, Licence Ouverte)",
    "str": "Eurométropole de Strasbourg, data.strasbourg.eu (Licence Ouverte)",
    "nan": "Stationnement Nantes zones (Nantes Métropole, Licence Ouverte)",
    "ren": "Rennes Métropole, data.rennesmetropole.fr (ODbL)",
    "bdx": "Stationnement payant (Bordeaux Métropole, Licence Ouverte)",
}

def load(name):
    return z.fetch(SOURCES[name], name)["features"]

def street_name(s):
    """'4175 - RUE DE LA REPUBLIQUE' → 'Rue De La Republique'"""
    if not s: return None
    s = s.split(" - ", 1)[-1] if s[:1].isdigit() else s
    return s.strip().title() or None

def line_recs(src, feats, make):
    out = []
    for n, f in enumerate(feats):
        p = f["properties"]
        m = make(p)
        if not m: continue
        for k, g in enumerate(z.lines(f["geometry"])):
            g = simplify(g)
            if len(g) < 2: continue
            mid = g[len(g) // 2]
            out.append({"id": f"zn-{src}-{n}-{k}", "o": src, "g": g, "l": round(length_m(g)), "y": round(mid[1], 5), "x": round(mid[0], 5),
                        "d": z.DATE, "e": EV[src], **m})
    return out

def poly_recs(src, feats, make):
    return z.polygon_feats(src, feats, make, EV[src])[0]

def build():
    out = defaultdict(list)
    # 图卢兹：payant='T' 的路段（含居民/限时说明）
    out["tls"] += line_recs("tls", load("tls_voirie.geojson"), lambda p: {"f": "paid", "a": street_name(p.get("motdir")), "t": p.get("reglementation")})
    # 斯特拉斯堡：收费区面（带价格文本）+ 明确的免费路段 / 蓝区
    out["str"] += poly_recs("str", load("str_payant.geojson"), lambda p: {"f": "paid", "z": f"zone {p.get('couleur')}", "t": p.get("tarif")})
    def sv(p):
        o = p.get("occupation")
        a = street_name(p.get("rue"))
        if o == "gratuit": return {"f": "free", "a": a}
        if o == "zone bleue": return {"f": "free", "a": a, "z": "zone bleue", "t": "Zone bleue : gratuit avec disque, durée limitée (voir panneau)"}
    out["str"] += line_recs("str", load("str_voirie.geojson"), sv)
    # 南特：红/黄区为收费区；数据集没有价格
    out["nan"] += poly_recs("nan", load("nan_zones.geojson"), lambda p: {"f": "paid", "z": f"zone {p['secteur'].lower()}"} if p.get("secteur") in ("Rouge", "Jaune") else None)
    # 雷恩：收费线（绿/红区）+ 蓝区（限时免费，带时长）
    out["ren"] += line_recs("ren", load("ren_payant.geojson"), lambda p: {"f": "paid", "z": f"zone {(p.get('zone_tarif') or '').lower()}".strip()} if p.get("etat") == "Actif" else None)
    out["ren"] += line_recs("ren", load("ren_limit.geojson"), lambda p: {"f": "free", "a": (p.get("nom_voie") or None), "z": "zone bleue", "t": "Zone bleue : gratuit avec disque" + (f", max {p['duree_text']}" if p.get("duree_text") else "")})
    # 波尔多：收费线（数据集只给"Zone unique"，无价格）
    out["bdx"] += line_recs("bdx", load("bdx_payant.geojson"), lambda p: {"f": "paid", "z": p.get("zonage")})
    return out

def load_prev(prev_dir):
    """从旧的 street 目录取出本脚本上次写入的记录（下载失败时沿用，避免城市图层在当周消失）"""
    out = defaultdict(list)
    for fn in os.listdir(prev_dir):
        if not fn.endswith(".json"): continue
        for f in json.load(open(os.path.join(prev_dir, fn), encoding="utf-8")):
            if f.get("o") in SRC_IDS: out[f["o"]].append(f)
    return out

def main(prev_dir=None):
    if prev_dir:  # --restore <旧 street 目录>
        new = load_prev(prev_dir); print("沿用上次的城市记录：" + "，".join(f"{k} {len(v)}" for k, v in new.items()))
    else:
        new = build()
    for s, fs in new.items(): print(f"{s}: {len(fs)} 条")
    d = os.path.join(z.OUT, "street"); os.makedirs(d, exist_ok=True)
    cells = defaultdict(list)
    for fn in os.listdir(d):
        if fn.endswith(".json"):
            cells[fn[:-5]] = [f for f in json.load(open(os.path.join(d, fn), encoding="utf-8")) if f.get("o") not in SRC_IDS]
    for fs in new.values():
        for f in fs: cells[f"{math.floor(f['x'] / CELL)}_{math.floor(f['y'] / CELL)}"].append(f)
    total = 0
    for c, fs in cells.items():
        p = os.path.join(d, c + ".json")
        if not fs:
            if os.path.exists(p): os.remove(p)
            continue
        json.dump(fs, open(p, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":")); total += len(fs)
    ip = os.path.join(z.OUT, "index.json"); idx = json.load(open(ip))
    idx["layers"]["street"] = {"count": total, "cells": sorted(c for c, fs in cells.items() if fs), "cell": CELL}
    json.dump(idx, open(ip, "w"), separators=(",", ":"))
    print(f"street 图层共 {total} 条")

if __name__ == "__main__":
    main(sys.argv[2] if len(sys.argv) > 2 and sys.argv[1] == "--restore" else None)
