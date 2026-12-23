# Zeitplan des ganzen Videos (Sekunden, 50 Bilder je Sekunde). Stimme: Take 2, 30 Takte bei 110 BPM
ENDE = 65.46                          # 3273 Bilder; Bild 3273 wäre wieder Bild 0 (Schleife)
S1_AUS = 2.72                         # S1 Landung 0 … 2,72: Schnitt im Schwarz unter dem Rumpf
S2_AUS = 17.96                        # S2 Flugplatz, Deckel, Krater, Sturz
U_AN, U_AUS = 17.96, 27.96            # U-Bahnhof
H_AN, H_AUS = 27.96, 34.30            # Schulhof und Krankenhaus
G_AN, G_AUS = 34.30, 40.80            # Doppelgarage und Geldbunker
D_AN, D_AUS = 40.80, 49.96            # Stollen mit Stahlfässern: endet im Schwarz (Fassdeckel schließt sich über der Kamera)
F_AN, F_AUS = 49.96, 65.46            # Stollentor im Abendlicht: beginnt im Schwarz, endet im Filmbild
LOOP = 63.20                          # ab hier (= −2,26 s in S1) läuft im Filmbild schon der Vorlauf von S1
WORTE = """Auf@0.06 dieser@0.23 Autobahn@0.58 sind@1.14 wirklich@1.46 Kampfjets@1.94 gelandet.@2.50-3.14
Die@3.45 Leitplanke@3.54 war@4.18 dafür@4.34 nur@4.58 gesteckt.@4.78-5.54 Und@5.62 das@5.78 ist@5.94 erst@6.06 das@6.26 Erdgeschoss,@6.42 das@7.30 Wertvollste@7.46 liegt@8.14 ganz@8.42 unten.@8.66-9.38
Auch@9.42 dieser@9.59 Gullydeckel@9.86 ist@10.42 keiner.@10.58-11.22 Darunter@11.30 liegt@11.66 ein@11.86 Schacht,@12.02 um@12.46 im@12.58 Krieg@12.82 die@13.06 eigene@13.22 Straße@13.66 zu@14.02 sprengen.@14.18-14.90
Rund@14.94 sechstausend@15.22 Sperren@15.86 waren@16.26 in@16.54 Westdeutschland@16.66 vorbereitet.@17.26-18.14
Auf@18.55 diesem@18.62 Berliner@18.90 Bahnsteig@19.30 wartest@19.86 du@20.22 ein@20.34 paar@20.50 Minuten.@20.66-21.38 Im@21.46 Atomkrieg@21.74 sollten@22.26 hier@22.54 über@22.74 dreitausend@23.06 Menschen@23.74 warten,@24.10 zwei@24.74 Wochen@25.06 lang.@25.50-25.86 Fast@26.37 fünfzig@26.50 pro@27.06 Toilette.@27.26-27.94
Auf@28.31 diesem@28.39 Schulhof@28.66 in@29.10 Rottenburg@29.22 ist@29.78 gerade@29.94 große@30.26 Pause.@30.66-31.38 Direkt@31.46 darunter@31.78 liegt@32.22 ein@32.50 ganzes@32.66 Krankenhaus.@33.06-34.18
Und@34.22 hinter@34.34 dieser@34.63 Doppelgarage@34.86 an@35.58 der@35.70 Mosel@35.86 lag@36.38 ein@36.54 geheimer@36.66 Bunker,@37.25-37.70 mit@37.78 rund@37.90 fünfzehn@38.18 Milliarden@38.66 Mark@39.22 Ersatzgeld.@39.50-40.30
Und@40.63 ganz@40.74 unten,@40.98 in@41.54 einem@41.66 Stollen@41.94 im@42.30 Schwarzwald,@42.42 liegt@43.26 unser@43.50 Gedächtnis:@43.75-44.66 über@44.82 eine@45.06 Milliarde@45.30 Bilder@45.86 auf@46.26 Mikrofilm,@46.42 in@47.30 Stahlfässern@47.46 für@48.26 fünfhundert@48.58 Jahre.@49.22-49.78
Und@50.21 was@50.50 ist@50.74 mit@50.90 uns?@51.14-51.50 Von@51.77 579@51.94 öffentlichen@53.22 Schutzräumen@53.70 ist@54.34 kein@54.58 einziger@54.86 einsatzbereit,@55.34 und@56.42 neue@56.58 sind@56.98 nicht@57.19 geplant.@57.38-57.98
Unsere@58.26 Geschichte@58.66 hat@59.14 also@59.34 einen@59.51 Bunker.@59.70-60.42 Wir@60.54 nicht.@60.70-61.18 Sollte@61.56 Deutschland@61.84 wieder@62.33 welche@62.52 bauen?@62.80-63.28 Und@63.69 jetzt@63.80 schau@64.04 mal@64.20 genau@64.48 hin:@64.88-65.40"""
