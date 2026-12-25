"""صوت بسيط للقطة الساعة: تكّة كل ثانية مع العقرب، ونغمة هادئة. python tools/ticks.py in.mp4 out.mp4 ثوانٍ"""
import array, math, random, subprocess, sys, wave
a, b, T = sys.argv[1], sys.argv[2], float(sys.argv[3]); SR = 44100; n = int(T * SR); random.seed(2); x = [0.0] * n; low = 0.0
for i in range(n):
    t = i / SR; e = min(1, t / 2) * min(1, (T - t) / 1.5); low += (random.uniform(-1, 1) - low) * .02
    x[i] = e * (low * .10 + sum(math.sin(2 * math.pi * f * t + p) * .035 * (1 + .3 * math.sin(.7 * t + p)) for f, p in ((110, 0), (164.8, 1), (220, 2), (261.6, 3))))
for k in range(1, int(T)):
    for j, amp, f in ((0, .42, 2600 if k % 2 else 2250), (int(.018 * SR), .2, 4100)):
        for i in range(int(.05 * SR)):
            q = k * SR + j + i
            if q < n: s = i / SR; x[q] += amp * math.exp(-s * 160) * (math.sin(2 * math.pi * f * s) * .6 + random.uniform(-1, 1) * .4 * math.exp(-s * 500))
w = wave.open("/tmp/ticks.wav", "wb"); w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR); w.writeframes(array.array("h", [int(max(-1, min(1, v)) * 30000) for v in x]).tobytes()); w.close()
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", a, "-i", "/tmp/ticks.wav", "-c:v", "copy", "-af", "loudnorm=I=-18:TP=-2", "-ar", "44100", "-c:a", "aac", "-b:a", "160k", "-shortest", "-movflags", "+faststart", b], check=True)
