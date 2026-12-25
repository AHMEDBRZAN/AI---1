"""ينزّل مجسمات وخامات Poly Haven (رخصة CC0) إلى assets/."""
import hashlib, json, pathlib, urllib.request
R = pathlib.Path(__file__).resolve().parents[1] / "assets"; H = {"User-Agent": "alf-3d-studio/0.1 (github.com/AHMEDBRZAN)"}
WANT = {"vintage_pocket_watch": "4k", "wooden_lantern_01": "2k", "book_encyclopedia_set_01": "2k", "wood_table_001": "2k", "brass_vase_01": "1k"}
def get(u): return urllib.request.urlopen(urllib.request.Request(u, headers=H), timeout=120).read()
def put(p, q):
    if p.exists() and hashlib.md5(p.read_bytes()).hexdigest() == q["md5"]: return
    p.parent.mkdir(parents=True, exist_ok=True); d = get(q["url"]); assert hashlib.md5(d).hexdigest() == q["md5"], p; p.write_bytes(d)
for a, res in WANT.items():
    try:
        f = json.loads(get("https://api.polyhaven.com/files/" + a))["blend"]; f = f.get(res) or f[sorted(f)[0]]; f = f["blend"]
        put(R / a / (a + ".blend"), f)
        for k, q in f.get("include", {}).items():
            assert ".." not in k; put(R / a / k, q)
        print("ok", a)
    except Exception as e: print("FAIL", a, repr(e)[:120])
