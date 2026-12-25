"""يعرض مقاطع out/show على منفذ خاص بك (7861). يدعم تشغيل الآيفون."""
import pathlib
from flask import Flask, send_from_directory
D = pathlib.Path(__file__).resolve().parents[1] / "out/show"; app = Flask(__name__)
@app.get("/")
def home(): return "<meta name=viewport content='width=device-width'><meta charset=utf-8><title>معاينة 3D</title><body style='background:#111;color:#eee;font:18px sans-serif;text-align:center' dir=rtl>" + "".join(f"<p>{p.stem}<br><video src='/{p.name}' controls playsinline loop style='width:min(94vw,420px);border-radius:12px'></video>" for p in sorted(D.glob("*.mp4"), key=lambda p: -p.stat().st_mtime))
@app.get("/<n>")
def one(n): return send_from_directory(D, n, conditional=True)
app.run("127.0.0.1", 7861)
