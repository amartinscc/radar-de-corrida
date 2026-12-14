"""Gancho de 3 s para a divulgação por prova: o mapa oficial da prova, o avatar chegando e a câmera abrindo o circuito inteiro.
Uso: python gancho.py pedido.json saida.mp4   (pedido igual ao do rua_v4, com um atleta de exemplo)"""
import os, sys, subprocess
import numpy as np, cv2
AQUI = os.path.dirname(os.path.abspath(__file__))
PED, OUT = sys.argv[1], sys.argv[2]
sys.argv = ["rua_v4.py", PED, OUT + ".nada.mp4"]
G = {"__name__": "gancho", "__file__": os.path.join(AQUI, "rua_v4.py")}
exec(compile(open(os.path.join(AQUI, "rua_v4.py"), encoding="utf-8").read(), "rua_v4.py", "exec"), G)
V = G["G"]   # variáveis do rua_v3 (mapa)
W, H, FPS = V["W"], V["H"], 30
t0, t1 = V["T_RUN1"] - 1.3, V["T_ZOOM1"] + 0.6
N = int(3.0 * FPS)
def quadro(i):
    t = t0 + (t1 - t0) * (i / (N - 1))
    im, k = V["mapa_quadro"](t)
    return np.asarray(im)[:, :, ::-1]
if __name__ == "__main__":
    from multiprocessing import Pool
    tmp = OUT + ".tmp.mp4"
    pr = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "bgr24", "-s", f"{W}x{H}", "-r", str(FPS), "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", tmp], stdin=subprocess.PIPE)
    with Pool(2) as p:
        for f in p.imap(quadro, range(N), chunksize=4): pr.stdin.write(np.ascontiguousarray(f).tobytes())
    pr.stdin.close()
    if pr.wait() == 0: os.replace(tmp, OUT); print("OK", OUT)
    for f in (OUT + ".nada.mp4.base.json", OUT + ".nada.mp4.x.mp4"):
        try: os.remove(f)
        except Exception: pass
