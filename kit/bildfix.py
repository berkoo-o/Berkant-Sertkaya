# python kit/bildfix.py <ein.mp4> <aus.mp4> 489,779   (braucht opencv, 50 Bilder/s, 1080 × 1920; die Nummern liefert kit/bildpruefung.py)
# ersetzt einzelne Bilder durch das bewegungskompensierte Mittel der Nachbarn
import subprocess, sys, numpy as np, cv2
src, dst, bad = sys.argv[1], sys.argv[2], {int(x) for x in sys.argv[3].split(',')}; W, H = 1080, 1920
rd = subprocess.Popen(['ffmpeg','-v','error','-i',src,'-f','rawvideo','-pix_fmt','yuv444p','-'], stdout=subprocess.PIPE, bufsize=10**8)
wr = subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','yuv444p','-s',f'{W}x{H}','-r','50','-color_range','tv','-colorspace','bt709','-i','-','-i',src,'-map','0:v','-map','1:a','-c:a','copy','-c:v','libx264','-preset','medium','-crf','14','-pix_fmt','yuv420p','-color_range','tv','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-movflags','+faststart',dst], stdin=subprocess.PIPE)
gx, gy = np.meshgrid(np.arange(W,dtype=np.float32), np.arange(H,dtype=np.float32)); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM)
def mitte(a, b):
    A, B = a[0], b[0]; f = cv2.GaussianBlur(dis.calc(A, B, None), (0,0), 6); g = cv2.GaussianBlur(dis.calc(B, A, None), (0,0), 6); o = []
    for c in range(3):
        p = cv2.remap(a[c], gx - f[...,0]*.5, gy - f[...,1]*.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); q = cv2.remap(b[c], gx - g[...,0]*.5, gy - g[...,1]*.5, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REPLICATE).astype(np.float32); o.append((p+q)/2)
    return np.clip(np.stack(o)+.5, 0, 255).astype(np.uint8)
n = W*H*3; prev = None; hold = False; i = 0
while True:
    raw = rd.stdout.read(n)
    if len(raw) < n: break
    fr = np.frombuffer(raw, np.uint8).reshape(3, H, W)
    if i in bad: hold = True; i += 1; continue
    if hold: m = mitte(prev, fr); wr.stdin.write(m.tobytes()); hold = False
    wr.stdin.write(raw); prev = fr; i += 1
wr.stdin.close(); wr.wait(); print('Bilder', i)
