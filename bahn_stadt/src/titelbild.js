// Galerie A aus thumbs/galerie.html mit einem transparenten 3D-Motiv.
export function setCover(img,canvas){
 const W=1080,H=1920,g=canvas.getContext('2d'),INK='#3d3a36',MUTE='#8d867c',RED='#E01E2B';
 const [topic,t1,t2]=['Verkehr','Warum kommt die Bahn','so oft zu spät?'];
 let seed=714;const rnd=()=>((seed=seed*16807%2147483647)/2147483647);
const BB = (() => {const c = document.createElement('canvas'); c.width = img.width; c.height = img.height; const x = c.getContext('2d'); x.drawImage(img, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data; let x0 = 1e9, y0 = 1e9, x1 = -1, y1 = -1;
  for (let y = 0; y < c.height; y += 2) for (let xx = 0; xx < c.width; xx += 2) if (d[(y * c.width + xx) * 4 + 3] > 60) {x0 = Math.min(x0, xx); x1 = Math.max(x1, xx); y0 = Math.min(y0, y); y1 = Math.max(y1, y);}
  return {x0, y0, w: x1 - x0, h: y1 - y0};})();
const T = (t, x, y, font, col, o = {}) => {g.save(); g.font = font; g.fillStyle = col; g.textAlign = o.align || 'left'; g.letterSpacing = o.ls || '0px'; g.fillText(t, x, y); g.restore();};
// background: warm light grey with a soft light in the middle and a little grain
{const gr = g.createRadialGradient(540, 960, 0, 540, 960, 1300); gr.addColorStop(0, '#F4F2EE'); gr.addColorStop(1, '#DEDAD3'); g.fillStyle = gr; g.fillRect(0, 0, W, H);}
// text top left
T(topic.toUpperCase(), 90, 392, '600 28px "Inter Tight"', MUTE, {ls: '4px'});
T(t1, 90, 462, '600 48px "Inter Tight"', INK); T(t2, 90, 518, '600 48px "Inter Tight"', INK);
// motif: as large as fits between the title and the logo, centred, with a soft contact shadow
{const top = 600, bottom = 1490, maxW = 960, maxH = bottom - top, s = Math.min(maxW / BB.w, maxH / BB.h), w = BB.w * s, h = BB.h * s, cx = 540, by = bottom - (maxH - h) * 0.35;
  g.save(); g.filter = 'blur(28px)'; g.fillStyle = 'rgba(40,35,30,0.22)'; g.beginPath(); g.ellipse(cx, by - 6, w * 0.44, 34, 0, 0, Math.PI * 2); g.fill(); g.restore();
  g.drawImage(img, BB.x0, BB.y0, BB.w, BB.h, cx - w / 2, by - h, w, h);}
// logo in red at the bottom
T('function.', 540, 1588, '500 40px Poppins', RED, {align: 'center', ls: '-0.8px'});
{const n = document.createElement('canvas'); n.width = 256; n.height = 256; const x = n.getContext('2d'), d = x.createImageData(256, 256);
  for (let i = 0; i < d.data.length; i += 4) {d.data[i] = d.data[i + 1] = d.data[i + 2] = 0; d.data[i + 3] = 255 * 0.035 * rnd();} x.putImageData(d, 0, 0); g.fillStyle = g.createPattern(n, 'repeat'); g.fillRect(0, 0, W, H);}

}
