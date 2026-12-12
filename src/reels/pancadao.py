"""Som do pancadão (Regra 15 do LEIA-ME): gera um WAV estéreo 48 kHz com subida curta + impacto
(sub grave + estalo + cauda). Uso: python3 src/reels/pancadao.py <saida.wav> <duracao_total_s> <segundo_da_batida>
Mixar com a música baixando ~0,6 s antes da batida (ffmpeg volume com eval=frame) e amix normalize=0."""
import sys, wave, numpy as np
out, T, HT = sys.argv[1], float(sys.argv[2]), float(sys.argv[3])
sr = 48000; n = int(sr * T); hit = np.zeros(n); i0 = int(HT * sr)
t = np.arange(int(sr * 2.5)) / sr
f = 35 + 45 * np.exp(-t * 6); boom = np.sin(2 * np.pi * np.cumsum(f) / sr) * np.exp(-t * 2.2)
rng = np.random.default_rng(1); nz = rng.standard_normal(len(t))
punch = np.convolve(nz, np.ones(12) / 12, 'same') * np.exp(-t * 35) * 0.9
crack = nz * np.exp(-t * 60) * 0.35
tail = np.convolve(nz * np.exp(-t * 3), np.ones(40) / 40, 'same') * 0.08
s = boom + punch + crack + tail; hit[i0:i0 + len(s)] += s[:n - i0]
rl = int(0.6 * sr); rt = np.arange(rl) / rl
hit[i0 - rl:i0] += np.convolve(rng.standard_normal(rl), np.ones(6) / 6, 'same') * rt ** 2.5 * 0.35
hit = np.tanh(hit * 1.4) / np.tanh(1.4); st = np.stack([hit, hit], 1)
w = wave.open(out, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(sr)
w.writeframes((st * 0.9 * 32767).astype('<i2').tobytes()); w.close()
