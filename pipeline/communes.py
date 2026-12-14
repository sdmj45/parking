"""INSEE 市镇名单：geo.api.gouv.fr（开放，免 key）。"""
import json, time, urllib.request


def load_dept(store, dept):
    url = f"https://geo.api.gouv.fr/departements/{dept}/communes?fields=nom,code&format=json"
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "parkimo-pipeline/1.0"}), timeout=60) as r:
        rows = json.loads(r.read())
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    for c in rows:
        store.query("INSERT OR IGNORE INTO communes (insee, name, dept, status, updated_at) VALUES (?,?,?,'pending',?)", (c["code"], c["nom"], dept, now))
    return len(rows)


def load_communes(store, codes):
    """按 INSEE 加入指定市镇（大城市本身，不整省铺开）；部门取 geo.api.gouv.fr 返回的 codeDepartement。"""
    now = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()); n = 0
    for code in codes:
        url = f"https://geo.api.gouv.fr/communes/{code}?fields=nom,code,codeDepartement&format=json"
        with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "parkimo-pipeline/1.0"}), timeout=60) as r:
            c = json.loads(r.read())
        store.query("INSERT OR IGNORE INTO communes (insee, name, dept, status, updated_at) VALUES (?,?,?,'pending',?)", (c["code"], c["nom"], c["codeDepartement"], now)); n += 1
    return n
