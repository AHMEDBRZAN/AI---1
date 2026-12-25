"""يرسم مشهداً على كروت Modal بالتوازي، ثم يجمعه فيديو.
modal run farm.py --frames 180 --pct 100 --samples 64      صورة واحدة لقياس الوقت
modal run farm.py --frames 1-192 --pct 100 --samples 64    اللقطة كاملة"""
import math, pathlib, subprocess, time
import modal
R = pathlib.Path(__file__).resolve().parent; GPU, RATE, MAX = "T4", 0.59 + 0.0473 * 4 + 0.008 * 12, 8  # دولار للساعة تقريباً، شاملاً المعالج والذاكرة
app = modal.App("alf3d")
image = (modal.Image.debian_slim().apt_install("curl", "xz-utils", "libxi6", "libxxf86vm1", "libxfixes3", "libxrender1", "libgl1", "libegl1", "libxkbcommon0", "libsm6", "libice6")
    .add_local_file(R / "setup.sh", "/w/setup.sh", copy=True).add_local_file(R / "tools/assets.py", "/w/tools/assets.py", copy=True).run_commands("bash /w/setup.sh")
    .add_local_dir(R / "scenes", "/w/scenes"))
@app.function(image=image, gpu=GPU, cpu=4, memory=12288, max_containers=MAX, timeout=1500, retries=0, scaledown_window=5)
def draw(scene, frames, pct, samples):
    t = time.time(); p = subprocess.run(["/w/tools/bin/blender/blender", "-b", "-P", f"/w/scenes/{scene}.py", "--", "still", ",".join(map(str, frames)), "out/f_%.jpg", str(pct), str(samples), "gpu"], capture_output=True, text=True)
    log = [l for l in (p.stdout + p.stderr).splitlines() if any(k in l for k in ("TIME", "Error", "error"))]
    return {f: q.read_bytes() for f in frames if (q := pathlib.Path(f"/w/out/f_{f}.jpg")).exists()}, log, time.time() - t
@app.local_entrypoint()
def main(scene="watch", frames="180", pct=100, samples=64, cap=2.0):
    a, _, b = frames.partition("-"); F = list(range(int(a), int(b or a) + 1)); n = min(MAX, math.ceil(len(F) / 6)); C = [F[i::n] for i in range(n)]
    O = R / "out" / scene; O.mkdir(parents=True, exist_ok=True); t = time.time(); sec = 0
    for got, log, s in draw.starmap([(scene, c, pct, samples) for c in C]):
        sec += s; [(O / f"{f:04d}.jpg").write_bytes(d) for f, d in got.items()]; print("\n".join(log[:4]), f"\n{len(got)} frames")
        if sec / 3600 * RATE > cap: print("CAP reached"); break
    print(f"DONE {time.time() - t:.0f}s wall, {sec:.0f}s GPU, about ${sec / 3600 * RATE:.3f}")
    if len(F) > 1: subprocess.run(["ffmpeg", "-y", "-v", "error", "-framerate", "24", "-start_number", str(F[0]), "-i", str(O / "%04d.jpg"), "-c:v", "libx264", "-crf", "17", "-pix_fmt", "yuv420p", "-movflags", "+faststart", str(R / "out" / f"{scene}.mp4")])
