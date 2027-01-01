import sys,csv,io
s=open(sys.argv[1],encoding='utf-8-sig').read().splitlines()
L=[l for l in s if not l.startswith('#')]
R=list(csv.DictReader(io.StringIO('\n'.join(L)),delimiter=';'))
G=['2001-2007','1991-2000','1981-1990','1966-1980','1956-1965','<=1955']
P=['Union','AfD','SPD','GRÜNE','Die Linke','FDP','dar. BSW','Rest']
def row(land,g,j,st='2'):
    r=[x for x in R if x['Land']==land and x['Erst-/Zweitstimme']==st and x['Geschlecht']==g and x['Geburtsjahresgruppe']==j][0]
    v={k:int(r[k] or 0) for k in r if k not in('Land','Erst-/Zweitstimme','Geschlecht','Geburtsjahresgruppe')}
    v['Union']=v['CDU']+v['CSU']; v['Rest']=v['Sonstige']-v['dar. BSW']; v['g']=v['Summe']-v['Ungültig']; return v
def add(gs,js,land='Bund'):
    t={}
    for g in gs:
        for j in js:
            for k,x in row(land,g,j).items(): t[k]=t.get(k,0)+x
    return t
def sl(v,n=630):
    d={p:[v[p]/(2*i+1) for i in range(n)] for p in v}
    a=sorted(((q,p) for p in d for q in d[p]),reverse=True)[:n]
    return {p:sum(1 for _,x in a if x==p) for p in v}
print(sorted({x['Geschlecht'] for x in R}), sorted({x['Land'] for x in R})[:20])
ALL=add(['m|d|o','w'],G)
def show(n,t):
    pr={p:round(100*t[p]/t['g'],2) for p in P}
    ein={p:t[p] for p in P if p not in('Rest',) and t[p]/t['g']>=.05}
    print(f"{n:28s} Wähler {t['Summe']/1e6:5.2f} Mio ({100*t['Summe']/ALL['Summe']:.1f} %)",pr,sl(ein))
M,W=['m|d|o'],['w']
alt=G[3:]; jung=G[:3]
show('alle',ALL); show('Männer ab 45',add(M,alt)); show('Frauen ab 45',add(W,alt)); show('Männer unter 45',add(M,jung)); show('Frauen unter 45',add(W,jung))
show('Männer unter 25',add(M,G[:1])); show('Frauen unter 25',add(W,G[:1])); show('nur Männer',add(M,G)); show('nur Frauen',add(W,G))
for j in G: show('Männer '+j,add(M,[j])); show('Frauen '+j,add(W,[j]))
t=add(M,alt); 
e={p:t[p] for p in['Union','AfD','SPD','GRÜNE','Die Linke']}; print('mit Linke',sl(e))
OST=['Brandenburg','Mecklenburg-Vorpommern','Sachsen','Sachsen-Anhalt','Thüringen']
for l in sorted({x['Land'] for x in R}):
    try: show('M45+ '+l,add(M,alt,l))
    except Exception as ex: print(l,ex)
