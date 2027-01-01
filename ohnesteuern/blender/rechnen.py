"""nur den Einsturz rechnen und speichern (ohne Bild): python rechnen.py schule feuerwehr …"""
import sys; from zeig import *
for g in sys.argv[1:]:
    mod = 'g_' + g; f = os.path.join(LAGER, f'lagen_{mod}_{abdruck(mod)}.npz')
    if os.path.exists(f): print(g, 'schon da', flush=True); continue
    if len(sys.argv) > 2: import subprocess; subprocess.run([sys.executable, __file__, g]); continue      # je Gebäude ein eigenes Programm
    with Sperre('bau', 2):
        from umfeld import *
        reset(270, 480, 1, 50); G = importlib.import_module(mod); H = G.bauen(); X = physik(H, G.start, **G.PHYSIK); np.savez_compressed(f, x=X); v = np.linalg.norm(np.diff(X[:, :, :3], axis=0), axis=2) * 50; print(g, 'fertig; noch in Bewegung (> 0,3 m/s) je Sekunde:', [int((v[i:i + 10].max(0) > .3).sum()) for i in range(0, len(v) - 9, 50)], flush=True)
