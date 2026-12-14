import sys, subprocess, os, numpy as np, cv2
sys.path.insert(0, "/tmp/robo2/avatares"); import avatar as AV
OUT = sys.argv[1]; W, H, FPS = 1080, 1920, 30
TUN = AV.cena("TUNEL")
P = [AV.norm_pessoa(x) for x in ({"avatar":"F","cor":"violeta","pele":"media"},{"avatar":"M","cor":"laranja","pele":"escura"},{"avatar":"F","cor":"verde","pele":"clara"},{"avatar":"M","cor":"azul","pele":"media"})]
XS = [540 + (j - 1.5) * 235 for j in range(4)]
pr = subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","18","-pix_fmt","yuv420p",OUT], stdin=subprocess.PIPE)
for i in range(90):
    t = i / FPS; im = AV.cena_quadro(TUN, t + 0.5)
    for j, p in enumerate(P): AV.cola(im, AV.pessoa_quadro(p, "aquec", t + j * 0.4, loop=False, com_cabelo=False), XS[j], 1800 - (j % 2) * 20, 760)
    pr.stdin.write(np.clip(im, 0, 255).astype(np.uint8)[:, :, ::-1].tobytes())
pr.stdin.close(); pr.wait(); print("OK")
