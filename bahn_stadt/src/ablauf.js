// Sprache, Text und Quellen. Zeiten ohne den Vorlauf des fertigen Mixes.
const W=1080,H=1920,PI=Math.PI,$=id=>document.getElementById(id);
await Promise.all(['600 60px "Inter Tight"', '700 60px "Inter Tight"', '800 76px "Inter Tight"', '400 43px Poppins', '500 170px Poppins', '600 21px Poppins', '700 40px Poppins'].map(f=>document.fonts.load(f)));
const take=await fetch('../bahn/voice/words.json');
if(!take.ok)throw Error('Wortzeiten zu Take 1 fehlen');
const {words:WORDS}=await take.json();
export const clamp = u => Math.max(0, Math.min(1, u)), seg = (t, a, b) => clamp((t - a) / (b - a));
export const sm = u => u * u * (3 - 2 * u), smr = u => u * u * u * (u * (u * 6 - 15) + 10), eo = u => 1 - Math.pow(1 - u, 3), eio = u => u < 0.5 ? 4 * u * u * u : 1 - Math.pow(-2 * u + 2, 3) / 2;
const back = u => {if (u <= 0) return 0; if (u >= 1) return 1; const c1 = 1.9, c3 = c1 + 1; return 1 + c3 * Math.pow(u - 1, 3) + c1 * Math.pow(u - 1, 2);};
const fadeIn = (v, a, b, f = 0.25) => Math.min(seg(v, a, a + f), 1 - seg(v, b - f, b));

export const TM = {};
if (WORDS) {const W_ = WORDS.filter(w => !/^\[|\]$/.test(w.text)), norm = s => s.toLowerCase().replace(/[^a-zäöüß0-9]/g, '');
  const at = (word, n = 0, end = false) => {let k = -1; for (const w of W_) if (norm(w.text).startsWith(word) && ++k === n) return end ? w.end : w.start; console.error('word not found', word, n); return null;};
  Object.assign(TM, {fuenf: at('fünf'), punkt1: at('pünktlich'), sechs: at('sechs'), ausfall: at('ausfallen'), novem: at('november'), f55: at('fünfundfünfzig'), woran: at('woran'), netz: at('netz', 0, true),
    achtzig: at('achtzig'), kritik: at('kritiker'), hoch: at('hoch', 0, true), stellw: at('stellwerke'), hebeln: at('hebeln'), draht: at('drahtseilen', 0, true), bau: at('achtundzwanzigtausend'),
    fern: at('fernzüge'), regio: at('regionalzüge'), gueter: at('güterzüge'), verspaeteter: at('verspäteter'), naechsten: at('nächsten'), besser: at('spürbar'), y2029: at('zweitausendneunundzwanzig'),
    frage: at('was'), end: W_[W_.length - 1].end});}
const OUT0 = TM.end + 0.45, END_V = OUT0 + 3.0;


export const end=END_V+.15;
export function frameTime(f,fps){return f/fps-.15}
const SUBS = (() => {if (!WORDS) return []; const groups = ['Dieser Zug ist fünf Minuten zu spät.', 'Für die Bahn ist er trotzdem pünktlich.', 'Denn pünktlich heißt bei der Bahn:', 'weniger als sechs Minuten Verspätung.',
  'Und Züge, die ganz ausfallen,', 'zählen in dieser Quote gar nicht mit.', 'Trotzdem war im November', 'nur gut jeder zweite Fernzug pünktlich,', ['nämlich 55 Prozent.', 3], 'Woran liegt das?', 'Meistens nicht am Zug,', 'sondern am Netz.',
  ['Laut Bahn gehen rund 80 Prozent', 6], 'der Verspätungen darauf zurück,', 'Kritiker halten den Wert', 'allerdings für zu hoch.', ['Jedes zweite der rund 4.000 Stellwerke', 6], 'müsste erneuert werden,', 'und Hunderte arbeiten noch mechanisch,', 'mit Hebeln und Drahtseilen.',
  'Dazu kommen in diesem Jahr', ['mehr als 28.000 Baustellen.', 4], 'Und weil sich Fernzüge, Regionalzüge', 'und Güterzüge oft dieselben Gleise teilen,', 'zieht ein verspäteter Zug', 'die nächsten mit.', 'Spürbar besser werden soll es', ['erst ab 2029.', 3],
  'Was war deine längste Verspätung?', 'Schreib die Minuten in die Kommentare.'];
  const W_ = WORDS.filter(w => !/^\[|\]$/.test(w.text)); let i = 0;
  const out = groups.map(g => {const txt = Array.isArray(g) ? g[0] : g, n = Array.isArray(g) ? g[1] : g.split(' ').length, a = W_[i].start, b = W_[Math.min(W_.length, i + n) - 1].end; i += n; return [a - 0.05, b + 0.25, txt];})
    .map((s, k, all) => k < all.length - 1 ? [s[0], all[k + 1][0] - s[1] < 0.15 ? all[k + 1][0] : s[1], s[2]] : s);
  if(i!==W_.length) throw Error("Wortanzahl im Take geändert"); return out;})();
window.SUBS = SUBS;

const endEl = $('end'), endG = endEl.getContext('2d'), LOGO_FS = 170, LOGO_Y = 1010;
endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px';
const LW = endG.measureText('function').width, DW_ = endG.measureText('.').width, DOT = endG.measureText('.');
const LX = W / 2 - (LW + DW_) / 2, DOTX = LX + LW + (DOT.actualBoundingBoxRight - DOT.actualBoundingBoxLeft) / 2, DOTR = (DOT.actualBoundingBoxAscent + DOT.actualBoundingBoxDescent) / 2, DOTY = LOGO_Y - DOT.actualBoundingBoxAscent + DOTR;
const LETX = []; {let x = LX; for (const ch of 'function') {LETX.push(x); x = LX + endG.measureText('function'.slice(0, LETX.length)).width;}}
function outro(v) {const u = v - OUT0; endG.clearRect(0, 0, W, H); if (u < 0) return;
  const f = sm(seg(u, 0, 0.45)); const bg = endG.createRadialGradient(W / 2, 980, 60, W / 2, 980, 1250); bg.addColorStop(0, '#2a2c38'); bg.addColorStop(0.55, '#191a23'); bg.addColorStop(1, '#08080c');
  endG.globalAlpha = 0.72 * f; endG.fillStyle = bg; endG.fillRect(0, 0, W, H); endG.globalAlpha = 1;
  {const g = endG.createRadialGradient(W / 2, LOGO_Y - 55, 40, W / 2, LOGO_Y - 55, 560); g.addColorStop(0, `rgba(10,10,16,${0.4 * f})`); g.addColorStop(1, 'rgba(10,10,16,0)'); endG.fillStyle = g; endG.fillRect(0, 0, W, H);}
  const dp = back(seg(u, 1.28, 1.62)), land = seg(u, 1.28, 1.62), sq = land > 0 && land < 1 ? Math.sin(PI * land) * 0.18 : 0;
  if (dp > 0) {endG.save(); endG.fillStyle = '#E01E2B'; endG.beginPath(); endG.ellipse(DOTX, DOTY, DOTR * dp * (1 + sq), DOTR * dp * (1 - sq), 0, 0, PI * 2); endG.fill(); endG.restore();}
  endG.font = `500 ${LOGO_FS}px Poppins`; endG.letterSpacing = '-7px'; endG.fillStyle = '#E01E2B'; endG.textAlign = 'left'; endG.textBaseline = 'alphabetic';
  'function'.split('').forEach((ch, i) => {const a = sm(seg(u, 0.4 + i * 0.07, 0.85 + i * 0.07)); if (a <= 0) return; endG.save(); endG.globalAlpha = a; endG.fillText(ch, LETX[i], LOGO_Y + (1 - a) * 34); endG.restore();});}


// Über dem Titel- und Zahlenbereich wird nie ein zweites Element eingeblendet.
const titles=[
 [-.15,TM.fuenf,'Warum kommt die<br>Bahn so oft zu spät?'],
 [TM.punkt1-.12,TM.sechs,'Zählt als pünktlich'],
 [9,12.58,'Was ist mit Ausfällen?'],
 [12.58,TM.f55,'Pünktlichkeit im<br>DB-Fernverkehr'],
 [TM.woran,TM.achtzig,'Wo entsteht die<br>Verspätung?'],
 [28.68,30.08,'Viele Stellwerke<br>sind veraltet'],
 [32.45,36.08,'Mit Hebeln und<br>Drahtseilen<small>523 mechanische Stellwerke im Jahr 2025</small>'],
 [36.08,TM.bau,'Bauen im laufenden<br>Betrieb'],
 [39.84,TM.besser,'Drei Züge, ein Gleis'],
 [TM.besser,TM.y2029,'Wann wird es besser?'],
 [TM.frage,OUT0+.3,'Was war deine längste<br>Verspätung?']
];
const numbers=[
 [TM.fuenf,TM.punkt1-.12,'+5 Min.','Verspätung bei der Ankunft'],
 [TM.sechs,9,'5:59','Minuten Verspätung gelten noch als pünktlich'],
 [TM.f55,TM.woran,'55 %','der gemessenen Ankünfte waren pünktlich<br>DB-Fernverkehr · November 2026'],
 [TM.achtzig,28.68,'rund 80 %','der Verspätungen durch das Netz<br>Schätzung von Bahnchefin Palla · umstritten'],
 [30.08,32.45,'rund 4.000','Stellwerke im Netz der Deutschen Bahn<br>Gut die Hälfte braucht eine Erneuerung'],
 [TM.bau,39.84,'über 28.000','Baustellen für 2026 geplant'],
 [TM.y2029,TM.frage,'2029','Ab dann erwartet DB InfraGO eine Besserung']
];
const sources=[
 [-.15,12.58,'Quelle: Deutsche Bahn · Pünktlichkeitsmessung · Beispiel'],
 [12.58,TM.woran,'Quelle: Deutsche Bahn · November 2026 · vorläufig'],
 [TM.woran,TM.achtzig,'Quelle: Deutsche Bahn · Zwischenbericht 2026'],
 [TM.achtzig,28.68,'Quellen: Evelyn Palla und Christian Böttger, zitiert bei echo24'],
 [28.68,32.45,'Quelle: DB InfraGO · Zustandsbericht 2025, Tabelle 5'],
 [32.45,36.08,'Quelle: Eisenbahn-Bundesamt · Infrastrukturbericht 2025, S. 176'],
 [36.08,39.84,'Quelle: DB InfraGO · Bauplanung für 2026'],
 [39.84,TM.besser,'Quelle: Bundesnetzagentur · Sommer 2026 · Modell vereinfacht'],
 [TM.besser,TM.frage,'Quelle: InfraGO-Chef Philipp Nagl, dpa · 22.10.2026'],
 [TM.frage,OUT0+.3,'Stand: 17.12.2026 · Modell vereinfacht']
];
const num=$('num'),title=$('title'),subEl=$('sub'),src=$('src');
const update=(el,content,alpha,y=0)=>{
 if(el.dataset.value!==content){el.innerHTML=content;el.dataset.value=content}
 el.style.opacity=alpha;el.style.transform='translateY('+y+'px)';
};
export function ui(t){
 const here=([a,b])=>t>=a&&t<b, q=numbers.find(here), h=titles.find(here);
 const tail=1-seg(t,OUT0,OUT0+.3);
 update(num,q?q[2]+'<small>'+q[3]+'</small>':'',q?(1-seg(t,q[1]-.25,q[1]))*tail:0);
 update(title,h?h[2]:'',h?fadeIn(t,h[0],h[1])*tail:0,h?14*(1-eo(seg(t,h[0],h[0]+.4))):0);
 const i=SUBS.findIndex(here), s=SUBS[i], linked=i>0&&Math.abs(s[0]-SUBS[i-1][1])<.001;
 const next=s&&i+1<SUBS.length&&Math.abs(SUBS[i+1][0]-s[1])<.001;
 const fade=s?(linked?1:seg(t,s[0],s[0]+.15)):0;
 update(subEl,s?s[2]:'',s?fade*(next?1:1-seg(t,s[1]-.12,s[1]))*tail:0,8*(1-fade));
 const srcRow=sources.find(here);
 update(src,srcRow?srcRow[2]:'',srcRow?fadeIn(t,srcRow[0],srcRow[1])*tail:0);
 outro(t);
}
