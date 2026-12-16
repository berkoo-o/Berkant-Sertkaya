// Texte im Bild für alle sechs Stiltests gleich, damit man die Looks direkt vergleichen kann.
export async function overlay(theme = '', bg = '255,255,255') {
  await Promise.all(['400 40px Poppins', '500 40px Poppins', '600 40px Poppins', '700 40px Poppins', '600 40px "Inter Tight"', '800 100px "Inter Tight"'].map(f => document.fonts.load(f)));
  document.body.className = theme;
  const st = document.body.style; st.setProperty('--bg', `rgba(${bg},.96)`); st.setProperty('--bg8', `rgba(${bg},.82)`); st.setProperty('--bg3', `rgba(${bg},.34)`); st.setProperty('--bg4', `rgba(${bg},.44)`);
  document.getElementById('num').innerHTML = '41,8 Mio. €<small>hat Hamburg 2025 mit Blitzern eingenommen, mehr als jede andere Stadt in der Umfrage.</small>';
  document.getElementById('sub').textContent = 'Ein einziger Blitzer in Bielefeld brachte über 67 Millionen.';
  document.getElementById('src').textContent = 'DAV-Umfrage 2026 · Stadt Bielefeld · Modell vereinfacht';
}
