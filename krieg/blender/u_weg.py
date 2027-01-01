# Kamerafahrt der Szene U als Tabellen (1 ms): Tempo → Weg, Höhe, Neigung, Brennweite, Blende, Schärfe. Alles weich, Anfang und Ende exakt nach wege.py
import numpy as np
from scipy.interpolate import PchipInterpolator
from scipy.ndimage import gaussian_filter1d
import zeiten as Z
A, E = Z.U_AN, Z.U_AUS
T = np.arange(A - .5, E + .5, .001)
def tab(keys, sig=.06):
    """weiche Kurve durch [(t, Wert), …] ohne Überschwingen"""
    k = np.array(keys, float); v = PchipInterpolator(k[:, 0], k[:, 1], extrapolate=False)(np.clip(T, k[0, 0], k[-1, 0])); return gaussian_filter1d(v, sig * 1000, mode='nearest') if sig else v
def an(tabelle, t): return float(np.interp(t, T, tabelle))
H1 = 1.64                                      # Kamerahöhe nach dem Fall
TD, HD, VD = 27.10, 1.34, 1.35                 # Beginn des Abstiegs: Zeit, Höhe, Sinktempo
V = tab([(18.70,0),(19.0,.7),(19.35,1.15),(20.6,1.15),(21.4,1.45),(21.9,2.3),(22.4,3.9),(22.9,5.0),(23.6,5.2),(24.2,4.3),(24.7,2.3),(25.0,1.25),(25.25,1.4),(25.5,3.2),(25.8,7.2),(26.1,9.6),(26.35,8.6),(26.6,5.6),(26.85,3.1),(27.1,1.6),(27.32,.25),(27.42,0)], .05)
Y = np.cumsum(V) * .001; YL = float(Y[-1])     # Weg nach vorn; YL = Mitte des Deckels
KY, KT = YL + .88, 1.12                        # Vorderkante und Tiefe der Kabine
D1Y, D2Y, HB2, D2Z = 7.0, 19.35, .72, 3.35     # Anzeigen: Ort, halbe Schriftbreite, Höhe der zweiten
ZT = tab([(19.3, H1), (21.4, H1), (22.0, 1.75), (22.7, 2.1), (23.4, 2.85), (24.2, 2.95), (24.7, 3.0), (25.05, 3.0), (25.65, 2.0), (26.1, 1.72), (26.7, 1.62), (27.1, 1.34), (27.3, 1.0)])
WT = tab([(18.62, -90), (19.34, -3.), (21.4, -1.), (22.2, -2), (23.2, -9), (24.0, -8), (24.7, -1), (25.2, 0), (25.8, -6), (26.3, -8), (26.7, -14), (27.0, -36), (27.36, -90)], .03)
LT = tab([(18.70, 30), (19.35, 22), (26.7, 22), (27.25, 30)], .05)
