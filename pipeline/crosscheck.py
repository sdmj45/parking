"""两个模型的提取结果交叉核对：街道、侧、起止、收费类别、分区、最长时长、时段全部一致才采用（verified），其余一律 review（不公开）。"""
from names import key


def sig(s):
    return (key(s["street"]), s["side"], key(s["from"] or ""), key(s["to"] or ""))


def same(a, b):
    return (a["fee"] == b["fee"] and (a["zone"] or "") == (b["zone"] or "") and a["max_minutes"] == b["max_minutes"]
            and sorted((tuple(x["d"]), x["f"], x["t"]) for x in a["hours"]) == sorted((tuple(x["d"]), x["f"], x["t"]) for x in b["hours"]))


def _merge(a, b):
    """街、侧、起止、收费类别一致，但分区/时长/时段有分歧：只发布一致的部分，分歧字段置空并标记 unsure（页面上写“其他细节待核实”）"""
    zone = a["zone"] if (a["zone"] or "") == (b["zone"] or "") else None
    mm = a["max_minutes"] if a["max_minutes"] == b["max_minutes"] else None
    same_h = sorted((tuple(x["d"]), x["f"], x["t"]) for x in a["hours"]) == sorted((tuple(x["d"]), x["f"], x["t"]) for x in b["hours"])
    return {**a, "zone": zone, "max_minutes": mm, "hours": a["hours"] if same_h else [], "quote": a["quote"] or b["quote"], "unsure": True}


def cross(a_list, b_list, relaxed=False):
    """返回 (verified, review)；verified 里的条目取 A 的字段（引文取 A，没有则 B）。relaxed=True 时，第二轮把“收费类别一致、其余字段有分歧”的条目也发布（分歧字段置空）"""
    bm = {}
    for s in b_list: bm.setdefault(sig(s), []).append(s)
    ver, rev, used = [], [], set()
    for a in a_list:
        cands = bm.get(sig(a), [])
        hit = next((b for b in cands if id(b) not in used and same(a, b)), None)
        if hit:
            used.add(id(hit)); ver.append({**a, "quote": a["quote"] or hit["quote"]})
        else: rev.append(a)
    rev += [b for b in b_list if id(b) not in used and not any(same(a, b) and sig(a) == sig(b) for a in a_list)]
    if relaxed:
        rb = [b for b in rev if any(b is x for x in b_list)]; ra = [a for a in rev if any(a is x for x in a_list)]
        for a in ra:
            hit = next((b for b in rb if b is not a and sig(a) == sig(b) and a["fee"] == b["fee"]), None)
            if hit: rb = [x for x in rb if x is not hit]; rev = [x for x in rev if x is not a and x is not hit]; ver.append(_merge(a, hit))
    return ver, rev


def _nums(t): return sorted(__import__("re").findall(r"\d+(?:[.,]\d+)?", t or ""))


def zcross(a_list, b_list):
    """区域：区域名、收费类别、价格数字、时段数字都一致才 verified；返回 (verified, review)"""
    ver, rev, used = [], [], set()
    for a in a_list:
        hit = next((b for b in b_list if id(b) not in used and key(a["zone"]) == key(b["zone"]) and a["fee"] == b["fee"] and _nums(a["price"]) == _nums(b["price"]) and _nums(a["hours"]) == _nums(b["hours"])), None)
        if hit: used.add(id(hit)); ver.append({**a, "quote": a["quote"] or hit["quote"]})
        else: rev.append(a)
    return ver, rev
