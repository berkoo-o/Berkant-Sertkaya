// Remotion-Komposition: Bühne (Canvas, GSAP-Zeitleisten, Teilbilder für Bewegungsunschärfe) + gemeinsame Textebene schrift/
import React, {useLayoutEffect, useRef, useState} from 'react'; import {AbsoluteFill, useCurrentFrame, useVideoConfig, delayRender, continueRender} from 'remotion';
import '../../../schrift/schrift.css';
let buehne = null;
export const Film = ({n}) => {
  const bild = useCurrentFrame(), {fps} = useVideoConfig(), [bereit, setBereit] = useState(false), [griff] = useState(() => delayRender('Bühne und Schrift laden')), wurzel = useRef(null);
  useLayoutEffect(() => {document.body.className = 'bild-schwarz'; (async () => {buehne = await import('./film.js'); setBereit(true);})();}, []);
  useLayoutEffect(() => {if (!bereit) return; buehne.zeichne(bild / fps, n, bild); continueRender(griff);}, [bereit, bild, n]);
  return <AbsoluteFill ref={wurzel} style={{background: '#0b1017'}}>
    <style>{'#tx .n small{margin-top:calc(39px - var(--g)*.137)}'}</style>
    <canvas id="c" width={1080} height={1920} style={{position: 'absolute', inset: 0, width: 1080, height: 1920}} />
    <div id="ov" style={{position: 'absolute', inset: 0}}><div id="tx" /><div id="subw"><span id="sub" /></div><div id="src" />
      <div id="cta"><span className="plus"><svg viewBox="0 0 60 60"><path d="M30 17v26M17 30h26" stroke="#fff" strokeWidth="5.5" strokeLinecap="round" fill="none" /></svg></span><span>Folgen</span></div></div>
  </AbsoluteFill>;
};
