"""يرسم مشهداً على كروت Modal بالتوازي، ثم يجمعه فيديو.
modal run farm.py --frames 180 --pct 100 --samples 64      صورة واحدة لقياس الوقت
modal run farm.py --frames 1-192 --pct 100 --samples 64    اللقطة كاملة"""
import math, os, pathlib, subprocess, time
import modal
R = pathlib.Path(__file__).resolve().parent; GPU = os.environ.get("ALF_GPU") or None  # بلا بطاقة دفع: معالجات فقط. ALF_GPU=T4 لكرت الشاشة
CPU, MEM = (4, 12) if GPU else (8, 6); RATE, MAX = (0.59 if GPU else 0) + 0.0473 * CPU + 0.008 * MEM, 8 if GPU else 20  # دولار للساعة تقريباً
app = modal.App("alf3d")
image = (modal.Image.debian_slim().apt_install("curl", "xz-utils", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1", "libxkbcommon0", "libsm6", "libice6")
    .add_local_file(R / "setup.sh", "/w/setup.sh", copy=True).add_local_file(R / "tools/assets.py", "/w/tools/assets.py", copy=True).run_commands("bash /w/setup.sh")
    .add_local_dir(R / "scenes", "/w/scenes"))
@app.function(image=image, gpu=GPU, cpu=CPU, memory=MEM * 1024, max_containers=MAX, timeout=1500, retries=0, scaledown_window=5)
def draw(scene, frames, pct, samples, gpu):
    t = time.time(); p = subprocess.run(["/w/tools/bin/blender/blender", "-b", "-t", str(CPU * 2), "-P", f"/w/scenes/{scene}.py", "--", "still", ",".join(map(str, frames)), "out/f_%.jpg", str(pct), str(samples)] + (["gpu"] if gpu else []), capture_output=True, text=True)
    log = [l for l in (p.stdout + p.stderr).splitlines() if any(k in l for k in ("TIME", "Error", "error"))]
    return {f: q.read_bytes() for f in frames if (q := pathlib.Path(f"/w/out/f_{f}.jpg")).exists()}, log, time.time() - t
def size(p):
    d = p.read_bytes(); i = 2
    while i < len(d):
        if d[i + 1] in (0xC0, 0xC1, 0xC2): return int.from_bytes(d[i + 7:i + 9], "big")
        i += 2 + int.from_bytes(d[i + 2:i + 4], "big")
@app.local_entrypoint()
def main(scene: str = "watch", frames: str = "180", pct: int = 100, samples: int = 64, cap: float = 2.0, fresh: bool = False):
    a, _, b = frames.partition("-"); A = [int(q) for q in frames.split(",")] if "," in frames else list(range(int(a), int(b or a) + 1))
    O = R / "out" / scene; O.mkdir(parents=True, exist_ok=True); at = lambda f: O / f"{f:04d}.jpg"
    F = [f for f in A if fresh or not at(f).exists() or size(at(f)) != 1080 * pct // 100]  # ما رُسم لا يُعاد
    n = max(1, math.ceil(len(F) / 4)); C = [F[i::n] for i in range(n)] if F else []; t = time.time(); sec = k = 0; print(len(F), "frames to draw", flush=True)
    for got, log, s in draw.starmap([(scene, c, pct, samples, bool(GPU)) for c in C], order_outputs=False):
        sec += s; k += len(got); [at(f).write_bytes(d) for f, d in got.items()]; print(k, "/", len(F), *([] if got else log[:5]), flush=True)
        if sec / 3600 * RATE > cap: print("CAP reached"); break
    print(f"DONE {time.time() - t:.0f}s wall, {sec:.0f}s machine, about ${sec / 3600 * RATE:.3f}")
    if b and all(at(f).exists() for f in A): subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-start_number", str(A[0]), "-i", str(O / "%04d.jpg"), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(R / "out" / f"{scene}.mp4")], check=True)
