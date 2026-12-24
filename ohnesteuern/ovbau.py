import json, re
W=json.load(open('ohnesteuern/voice/worte.json',encoding='utf-8')); S=json.load(open('ohnesteuern/voice/saetze.json',encoding='utf-8'))['satz']; B=lambda n:S[n][0]; E=lambda n:S[n][1]
def wort(satz,w,n=0):
    a,b=S[satz]; q=[x for x in W if a-.01<=x['a']<=b+.01 and x['text'].lower().startswith(w)]; return q[n]['a']
# Titel: a, b = Zeiten; jeder Block endet kurz bevor der nächste beginnt
T=[('t',-1,B('frage')-.18,'<b class="h">Deutschland<br>ohne Steuern</b>'),
('t',B('frage')-.02,B('lohn')-.12,'Wie lange<br>geht das gut?'),
('n',wort('lohn','siebenhundert')-.05,E('lohn')+.18,'740<i class="r">€</i><small>Lohnsteuer im Monat gespart</small>'),
('t',B('kasse')-.02,E('kasse')+.22,'Die Staatskasse<br>schrumpft'),
('t',B('theater')-.02,wort('theater','gut')-.18,'Dem Stadttheater<br>fehlt Geld'),
('n',wort('theater','gut')-.02,E('theater')+.15,'190<i class="r">€</i><small>Zuschuss pro Besuch im Schnitt</small>'),
('t',B('feuer')+.10,wort('feuer','aber')-.12,'Die meisten<br>helfen freiwillig'),
('t',wort('feuer','aber')+.04,E('feuer')+.75,'Wache und Fahrzeug<small>bezahlt vor allem die Gemeinde</small>'),
('t',B('rtw')-.05,E('rtw')+.22,'Der Rettungswagen<br>fährt weiter'),
('t',B('warum')-.05,E('warum')+.22,'Warum der?'),
('t',B('kassen')-.02,wort('kassen','und')-.12,'Ihn bezahlen<br>die Krankenkassen'),
('t',wort('kassen','und')+.02,E('kassen')+.2,'Beiträge sind<br>keine Steuern'),
('t',B('klinik')-.02,E('klinik')+.18,'Das Krankenhaus<br>bleibt offen<small>zunächst</small>'),
('t',B('muell')-.02,E('muell')+.2,'Die Müllabfuhr<br>kommt noch<small>bezahlt aus Gebühren</small>'),
('t',B('gerettet')-.05,E('gerettet')+.95,'Ist die Stadt<br>gerettet?'),
('t',B('nein')-.05,E('nein')+.14,'Nicht ganz!'),
('t',B('strasse')-.02,E('strasse')+.18,'Für Straßen fehlt<br>das Steuergeld'),
('t',B('schule')+.10,wort('schule','zehn')-.22,'Warum ist Schule<br>kostenlos?'),
('n',wort('schule','zehn')-.05,E('schule')+.75,'10.500<i class="r">€</i><small>pro Kind und Jahr im Schnitt</small>'),
('t',B('polizei')-.05,E('polizei')+.2,'Auch die Polizei<br>lebt von Steuern'),
('t',B('rathaus')-.02,E('rathaus')+1.0,'Am Ende<br>fällt das Rathaus'),
('t',B('antwort')+.05,wort('antwort','ein')-.14,'Die Kasse<br>wäre leer'),
('n',wort('antwort','ein')-.02,E('antwort')+.5,'1 bis 2<i class="r">Monate</i><small>rein rechnerisch, ohne neue Schulden</small>'),
('t',B('welches')-.05,wort('welches','oder')-.12,'Was baust du<br>zuerst wieder auf?'),
('t',wort('welches','oder')+.02,E('welches')+.28,'Oder behältst du<br>das Geld?'),
('t',B('denn')+.02,99,'<b class="h">Deutschland<br>ohne Steuern</b>')]
for p,q in zip(T,T[1:]): assert p[2]<=q[1]+1e-6,(p[3],p[2],q[1])
bl=',\n   '.join(f"{{ k: '{k}', a: {a:.2f}, b: {b:.2f}, h: '{h}' }}" for k,a,b,h in T)
# Untertitel: natürliche Stücke, Beginn und Ende aus den Wortzeiten
U=["Ab morgen zahlst du","keinen einzigen Cent Steuern mehr.","Wie lange würde Deutschland funktionieren?","Als Single mit Durchschnittslohn","sparst du rund|siebenhundertvierzig=740 Euro Lohnsteuer im Monat.","Dafür schrumpft die Staatskasse.","Dem Stadttheater fehlen dann im Schnitt","gut|hundertneunzig=190 Euro pro Besuch.","Und bei der Feuerwehr","helfen die meisten freiwillig,","aber Wache und Löschfahrzeug","bezahlt vor allem die Gemeinde.","Nur der Rettungswagen nebenan","fährt erst mal weiter.","Warum ausgerechnet der?","Den bezahlen vor allem die Krankenkassen,","und Kassenbeiträge sind keine Steuern.","Deshalb bleibt auch das Krankenhaus zunächst offen.","Sogar die Müllabfuhr kommt vorerst noch,","weil du dafür Gebühren zahlst.","Ist die Stadt gerettet?","Nicht ganz.","Für kaputte Straßen fehlt das Steuergeld.","Und die Schule ist nur kostenlos,","weil Länder und Gemeinden im Schnitt","|zehntausendfünfhundert=10.500 Euro pro Kind und Jahr bezahlen.","Auch die Polizei lebt von Steuern,","und am Ende sackt das Rathaus zusammen.","Ohne neue Schulden wäre die Staatskasse","rein rechnerisch nach ein bis zwei Monaten leer.","Welches Haus baust du zuerst wieder auf,","oder behältst du lieber das Geld?","Überleg nicht zu lange, denn"]
k=0; sub=[]
for u in U:
    ge=re.sub(r'\|(\S+)=(\S+)',r' \1',u).split(); an=re.sub(r'\|(\S+)=(\S+)',r' \2',u).strip().replace('  ',' '); n=len(ge)
    for a,b in zip(ge,W[k:k+n]): assert a.lower().strip('.,?')==b['text'].lower().strip('.,?'),(a,b)
    sub.append([W[k]['a'],W[k+n-1]['b'],an]); k+=n
assert k==len(W); L=31*240/110
for a,b in zip(sub,sub[1:]): a[1]=min(a[1]+.22,b[0]-.05)
sub[0][0]=-.2; sub[-1][1]=round(L,2)
su=', '.join(f"[{a:.2f}, {b:.2f}, '{x}']" for a,b,x in sub)
src=[(-1,'Einstürze sinnbildlich'),(B('lohn')-.25,'BMF-Lohnsteuerrechner 2026 · 4.851 € brutto, Steuerklasse I'),(B('theater')-.3,'Theaterstatistik 2023/24, miz.org'),(B('feuer')-.2,'Feuerwehrverband, BHKG NRW'),(B('rtw')-.2,'Deutscher Bundestag, Drucksache 21/7027'),(B('klinik')-.2,'Bundesgesundheitsministerium'),(B('muell')-.2,'Kommunalabgabengesetz NRW'),(B('nein')-.2,'Straßengesetze der Länder'),(B('schule')-.2,'Destatis 2024, alle öffentlichen Schulen'),(B('polizei')-.2,'Eurostat 2024'),(B('antwort')-.3,'eigene Rechnung, Daten: Destatis, Ende 2025'),(B('welches')-.3,'Einstürze sinnbildlich')]
sr=', '.join(f"[{a:.2f}, '{x}']" for a,x in src); c0,c1=E('klinik')-.6,E('muell')-.4
h=open('symbole/ov.html',encoding='utf-8').read(); i=h.index('const C = {'); j=h.index("const P = new URLSearchParams")
h=h[:i]+f"const C = {{\n V: {{ c: '14,18,24', a: [0.66, 0.66], m: .66, ct: [{c0:.2f}, {c1:.2f}], src: [{sr}],\n  blocks: [{bl}],\n  sub: [{su}] }} }};\n"+h[j:]
h=h.replace("C[P.get('c') || 'V1']","C.V").replace("// Textebene beider Videos","// Textebene").replace("`Quelle: ${S.src[k][1]} · Modell vereinfacht`","S.src[k][1].startsWith('Einstürze') ? 'Gedankenspiel · Einstürze sinnbildlich' : `Gedankenspiel · Quelle: ${S.src[k][1]}`")
h=h.replace('max-width:900px','max-width:780px').replace('top:1400px','top:1340px')      # Untertitel frei von den TikTok-Knöpfen rechts und der Beschreibung unten
open('ohnesteuern/ov.html','w',encoding='utf-8',newline='\n').write(h)
# ov.mjs schreibt die Textbilder mit kit/textebene.mjs (startet den Browser neu, wenn eine Aufnahme misslingt)
open('ohnesteuern/ov.mjs','w',encoding='utf-8',newline='\n').write('''// Textebene als durchsichtige PNG-Bilder: node ohnesteuern/ov.mjs V <ordner> <bilder> [fps] [erstes]      (geschrieben von ovbau.py)
import { textebene } from '../kit/textebene.mjs'; const [c, dir, n, fps = 50, f0 = 0] = process.argv.slice(2);
await textebene(`ohnesteuern/ov.html?c=${c}`, ['tx', 'sub', 'src', 'cta', 'shade'], dir, n, fps, f0);
''')
print(len(T),'Titel',len(sub),'Untertitel')
