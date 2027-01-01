"""Zeitplan des ganzen Videos (Sekunden ab Videobeginn). Alles hängt an den Sätzen: Liegt die echte Stimme vor (../voice/saetze.json), gelten deren Zeiten, bis dahin eine Schätzung nach Toms Sprechtempo.
    SATZ['theater'] = (Beginn, Ende)    B(name), E(name) = Beginn, Ende eines Satzes    L = Länge (ganze Takte bei 110 BPM, nahtloser Loop)
    KARTE['theater'](t) = Sekunde im Einsturz des Theaters zur Videozeit t (Halt, Zeitlupe und Rückwärtslauf inbegriffen)"""
import os, json, math, bisect
TAKT = 240 / 110; FPS = 50
TEXT = (('steuer', 'Ab morgen zahlst du keinen einzigen Cent Steuern mehr.', .22), ('frage', 'Wie lange würde Deutschland funktionieren?', .55),
        ('lohn', 'Als Single mit Durchschnittslohn sparst du rund siebenhundertvierzig Euro Lohnsteuer im Monat.', .20), ('kasse', 'Dafür schrumpft die Staatskasse.', .45),
        ('theater', 'Dem Stadttheater fehlen dann im Schnitt gut hundertneunzig Euro pro Besuch.', .55), ('feuer', 'Und bei der Feuerwehr helfen die meisten freiwillig, aber Wache und Löschfahrzeug bezahlt vor allem die Gemeinde.', 1.0),
        ('rtw', 'Nur der Rettungswagen nebenan fährt erst mal weiter.', .20), ('warum', 'Warum ausgerechnet der?', .40), ('kassen', 'Den bezahlen vor allem die Krankenkassen, und Kassenbeiträge sind keine Steuern.', .25),
        ('klinik', 'Deshalb bleibt auch das Krankenhaus zunächst offen.', .30), ('muell', 'Sogar die Müllabfuhr kommt vorerst noch, weil du dafür Gebühren zahlst.', .25), ('gerettet', 'Ist die Stadt gerettet?', .85),
        ('nein', 'Nicht ganz.', .20), ('strasse', 'Für kaputte Straßen fehlt das Steuergeld.', .40), ('schule', 'Und die Schule ist nur kostenlos, weil Länder und Gemeinden im Schnitt zehntausendfünfhundert Euro pro Kind und Jahr bezahlen.', .9),
        ('polizei', 'Auch die Polizei lebt von Steuern,', .15), ('rathaus', 'und am Ende sackt das Rathaus zusammen.', 1.1), ('antwort', 'Ohne neue Schulden wäre die Staatskasse rein rechnerisch nach ein bis zwei Monaten leer.', .50),
        ('welches', 'Welches Haus baust du zuerst wieder auf, oder behältst du lieber das Geld?', .30), ('denn', 'Überleg nicht zu lange, denn', .06))
_f = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'voice', 'saetze.json'); GESCHAETZT = not os.path.exists(_f)
if GESCHAETZT:
    SATZ, t = {}, .0
    for n, x, p in TEXT: d = len(x) / 17.9; SATZ[n] = (round(t, 2), round(t + d, 2)); t += d + p
    TAKTE = math.ceil(t / TAKT)
else: _d = json.load(open(_f, encoding='utf-8')); SATZ = {k: tuple(v) for k, v in _d['satz'].items()}; TAKTE = _d['takte']
L = TAKTE * TAKT; N = round(L * FPS)
B = lambda n: SATZ[n][0]; E = lambda n: SATZ[n][1]

class Karte:
    """stückweise lineare Zuordnung Videozeit → Sekunde im Einsturz. P = [(t, tau), …] mit steigender Zeit; davor heil, danach steht tau.  zurueck = (t0, t1): in dieser Spanne läuft alles weich bis tau = 0 zurück"""
    def __init__(s, P, zurueck): s.P = P; s.z = zurueck; s.ende = P[-1][1]
    def vor(s, t):
        P = s.P
        if t <= P[0][0]: return 0.
        if t >= P[-1][0]: return P[-1][1]
        i = bisect.bisect_right([p[0] for p in P], t) - 1; (a, x), (b, y) = P[i], P[i + 1]; return x + (y - x) * (t - a) / (b - a)
    def __call__(s, t):
        a, b = s.z
        if t <= a: return s.vor(t)
        if t >= b: return 0.
        u = (t - a) / (b - a); return s.vor(a) * (1 - u * u * (3 - 2 * u))
    def geburt(s, tau):
        """Videozeit, zu der der Einsturz die Sekunde tau erreicht (für Staub und Krümel)"""
        P = s.P
        for (a, x), (b, y) in zip(P, P[1:]):
            if y > x and tau <= y: return a + (b - a) * max(0., tau - x) / (y - x)
        return P[-1][0] + tau - P[-1][1]
    def rueckwaerts(s, t): return t > s.z[0]

# ---------- Ereignisse ----------
ROT_AUS = B('steuer') + .30                     # gleich im ersten Augenblick: Die roten Leitungen erlöschen von der Staatskasse aus
_r0 = B('welches') + .95                        # „… zuerst wieder auf“: alles läuft zurück
def _zur(i, n=6): d = max(2.6, L - .55 - _r0); return (_r0 + i * .16, _r0 + i * .16 + d - (n - 1) * .16)
KARTE = dict(
    theater=Karte([(E('steuer') - 2.55, 0.), (E('steuer') + 1.10, 3.65), (B('theater') + .85, 3.75), (B('theater') + 7.30, 10.2)], _zur(0)),          # Bruch schon nach einer Sekunde, Aufschlag auf „Steuern“; dann hält nur der Saal (stadt.py schiebt 1,2 s ein, in denen die Fassade zur Ruhe kommt) und bricht beim Theatersatz
    feuerwehr=Karte([(B('feuer') + 2.6, 0.), (B('feuer') + 2.6 + 8.8, 8.8)], _zur(2)),
    schule=Karte([(B('schule') + .55, 0.), (B('schule') + 2.25, 1.70), (E('schule') - 1.3, 2.00), (E('schule') - 1.3 + 6.8, 8.8)], _zur(4)),                 # Vorderwand fällt, Blick in die Klassen in Zeitlupe, dann bricht die Mitte
    polizei=Karte([(B('polizei') - .35, 0.), (B('polizei') - .35 + 8.8, 8.8)], _zur(3)),
    rathaus=Karte([(B('rathaus') + .05, 0.), (B('rathaus') + .05 + 8.8, 8.8)], _zur(1)))
STRASSE = E('gerettet') + .12                   # Fahrbahn bricht vor dem Müllwagen weg
STRASSE_ZUR = _zur(5)
RTW_LOS = B('rtw') - .55                        # Rettungswagen rollt aus dem Staub
MUELL_LOS = B('muell') - .2
FOLGEN = (E('klinik') - .2, E('klinik') + 3.6)  # Folgen-Blase, etwa in der Mitte
if __name__ == '__main__':
    print('geschätzt' if GESCHAETZT else 'echte Stimme', '|', TAKTE, 'Takte =', round(L, 2), 's,', N, 'Bilder'); [print(f'{a:6.2f} {b:6.2f}  {n}') for n, (a, b) in SATZ.items()]; print({k: (round(v.P[0][0], 2), tuple(round(q, 2) for q in v.z)) for k, v in KARTE.items()}, 'Straße', round(STRASSE, 2), 'RTW', round(RTW_LOS, 2), 'Müll', round(MUELL_LOS, 2))
