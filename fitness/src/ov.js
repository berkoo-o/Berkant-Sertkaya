// Texte im Bild für alle drei Stiltests gleich, damit man die Looks direkt vergleichen kann.
export async function overlay(theme = '', bg = '255,255,255') {
  await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
  document.body.className = theme;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('num').innerHTML = '1.080 €<small>kostet dich ein Training, wenn du in zwei Jahren Vertrag nur ein einziges Mal hingehst.</small>';
  document.getElementById('sub').textContent = '45 Euro im Monat, zwei Jahre lang.';
  document.getElementById('src').textContent = 'Beitrag gerundet nach DSSV und Deloitte · eigene Rechnung · Modell vereinfacht';
}
