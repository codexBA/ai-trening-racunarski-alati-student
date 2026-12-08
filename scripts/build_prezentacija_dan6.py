"""Generiše docs/prezentacija-dan6.html — slideshow za Poglavlje 6 (RAG)."""

from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "prezentacija-dan6.html"

# CSS — baziran na prezentacija-dan0.html + dijagram stilovi
CSS = r"""
    :root {
      --bg-primary: #0d1117;
      --bg-secondary: #161b22;
      --bg-tertiary: #21262d;
      --bg-card: #1c2128;
      --color-accent: #4ade80;
      --color-accent2: #60a5fa;
      --color-accent3: #c084fc;
      --color-accent-dim: rgba(74, 222, 128, 0.15);
      --color-accent2-dim: rgba(96, 165, 250, 0.15);
      --color-accent3-dim: rgba(192, 132, 252, 0.15);
      --color-warning: #f59e0b;
      --color-error: #ef4444;
      --text-primary: #e6edf3;
      --text-secondary: #8b949e;
      --text-muted: #6e7681;
      --border-color: #30363d;
      --font-text: 'Inter', 'Segoe UI', system-ui, -apple-system, sans-serif;
      --font-code: 'JetBrains Mono', 'Fira Code', 'Cascadia Code', 'Consolas', monospace;
    }
    *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }
    html, body { width: 100%; height: 100%; overflow: hidden; font-family: var(--font-text);
      background: var(--bg-primary); color: var(--text-primary); -webkit-font-smoothing: antialiased; }
    ::selection { background: rgba(74, 222, 128, 0.3); color: #fff; }
    .progress-bar { position: fixed; top: 0; left: 0; height: 4px;
      background: linear-gradient(90deg, var(--color-accent), var(--color-accent2), var(--color-accent3));
      z-index: 1000; transition: width 0.4s cubic-bezier(0.25, 0.46, 0.45, 0.94); }
    .deck { width: 100%; height: 100%; position: relative; }
    .slide { position: absolute; inset: 0; display: flex; flex-direction: column;
      justify-content: center; align-items: center; padding: 60px 80px; opacity: 0;
      transform: translateX(60px); pointer-events: none; transition: opacity 0.5s ease, transform 0.5s ease;
      overflow-y: auto; }
    .slide.active { opacity: 1; transform: translateX(0); pointer-events: auto; }
    .slide.exit-left { opacity: 0; transform: translateX(-60px); }
    .slide-inner { max-width: 1100px; width: 100%; }
    .slide h1 { font-size: 3rem; font-weight: 800; line-height: 1.15; margin-bottom: 0.5em;
      background: linear-gradient(135deg, var(--color-accent), var(--color-accent2));
      -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
    .slide h2 { font-size: 2.2rem; font-weight: 700; line-height: 1.2; margin-bottom: 0.6em;
      background: linear-gradient(135deg, var(--color-accent), var(--color-accent2));
      -webkit-background-clip: text; -webkit-text-fill-color: transparent; background-clip: text; }
    .slide h3 { font-size: 1.5rem; font-weight: 600; color: var(--color-accent2); margin-bottom: 0.5em; }
    .slide p { font-size: 1.25rem; line-height: 1.7; color: var(--text-secondary); margin-bottom: 0.8em; max-width: 850px; }
    .slide .lead { font-size: 1.5rem; color: var(--text-primary); font-weight: 300; line-height: 1.6; }
    .slide .subtitle { font-size: 1.35rem; color: var(--text-secondary); font-weight: 400; }
    .slide .small { font-size: 1rem; color: var(--text-muted); }
    .frag { opacity: 0; transform: translateY(20px); transition: opacity 0.5s ease, transform 0.5s ease; }
    .frag.visible { opacity: 1; transform: translateY(0); }
    .grid-2 { display: grid; grid-template-columns: 1fr 1fr; gap: 1.5rem; margin: 1.5rem 0; }
    .grid-3 { display: grid; grid-template-columns: repeat(3, 1fr); gap: 1.25rem; margin: 1.5rem 0; }
    .s-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 12px;
      padding: 1.5rem; transition: border-color 0.3s ease, transform 0.3s ease; }
    .s-card h4 { font-size: 1.1rem; font-weight: 600; color: var(--text-primary); margin-bottom: 0.4em; }
    .s-card p { font-size: 0.95rem; line-height: 1.5; color: var(--text-secondary); margin: 0; max-width: none; }
    .s-card.accent { border-color: var(--color-accent); background: var(--color-accent-dim); }
    .s-card.accent2 { border-color: var(--color-accent2); background: var(--color-accent2-dim); }
    .s-card.accent3 { border-color: var(--color-accent3); background: var(--color-accent3-dim); }
    .s-card.warn { border-color: var(--color-warning); background: rgba(245, 158, 11, 0.08); }
    .s-card.err { border-color: var(--color-error); background: rgba(239, 68, 68, 0.08); }
    .compare-table { width: 100%; border-collapse: collapse; margin: 1rem 0; font-size: 0.9rem; }
    .compare-table th { padding: 0.65rem 0.9rem; background: var(--bg-secondary);
      border: 1px solid var(--border-color); color: var(--color-accent); font-weight: 600; text-align: left;
      font-size: 0.8rem; text-transform: uppercase; }
    .compare-table td { padding: 0.55rem 0.9rem; border: 1px solid var(--border-color);
      color: var(--text-secondary); vertical-align: top; }
    .compare-table strong { color: var(--text-primary); }
    .tag { display: inline-block; padding: 0.2em 0.65em; font-size: 0.8rem; font-weight: 600;
      border-radius: 999px; }
    .tag-green { background: var(--color-accent-dim); color: var(--color-accent); }
    .tag-blue { background: var(--color-accent2-dim); color: var(--color-accent2); }
    .tag-purple { background: var(--color-accent3-dim); color: var(--color-accent3); }
    .tag-yellow { background: rgba(245, 158, 11, 0.15); color: var(--color-warning); }
    .check-list { list-style: none; padding: 0; }
    .check-list li { font-size: 1.1rem; padding: 0.55rem 0; color: var(--text-secondary);
      display: flex; align-items: flex-start; gap: 0.75rem; }
    .check-list li::before { content: '\\2713'; display: inline-flex; align-items: center;
      justify-content: center; width: 1.5rem; height: 1.5rem; background: var(--color-accent-dim);
      color: var(--color-accent); border-radius: 50%; font-size: 0.85rem; font-weight: 700; flex-shrink: 0; }
    .quote-block { border-left: 4px solid var(--color-accent2); padding: 1rem 1.5rem;
      background: var(--color-accent2-dim); border-radius: 0 12px 12px 0; margin: 1.5rem 0; }
    .quote-block p { font-size: 1.15rem; font-style: italic; color: var(--text-primary); font-weight: 300; max-width: none; }
    .roadmap-grid { display: grid; grid-template-columns: repeat(4, 1fr); gap: 1rem; margin: 1rem 0; }
    .rm-card { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 12px;
      padding: 1rem; text-align: center; }
    .rm-card.current { border-color: var(--color-accent); background: var(--color-accent-dim); }
    .rm-card.done { border-color: var(--color-accent2); opacity: 0.85; }
    .rm-day { font-family: var(--font-code); font-size: 0.72rem; color: var(--color-accent); font-weight: 600; }
    .rm-title { font-size: 0.9rem; font-weight: 600; color: var(--text-primary); margin: 0.25rem 0; }
    .rm-desc { font-size: 0.75rem; color: var(--text-muted); line-height: 1.35; }
    .rm-port { font-family: var(--font-code); font-size: 0.68rem; color: var(--text-muted); margin-top: 0.3rem; }
    .slide-title-bg { position: absolute; inset: 0;
      background: radial-gradient(ellipse at 20% 50%, rgba(74,222,128,0.06) 0%, transparent 60%),
        radial-gradient(ellipse at 80% 30%, rgba(96,165,250,0.06) 0%, transparent 60%); pointer-events: none; }
    .slide-accent-bg { position: absolute; inset: 0;
      background: radial-gradient(ellipse at 70% 60%, rgba(192,132,252,0.04) 0%, transparent 50%),
        radial-gradient(ellipse at 20% 30%, rgba(74,222,128,0.04) 0%, transparent 50%); pointer-events: none; }
    .diag-wrap { background: var(--bg-secondary); border: 1px solid var(--border-color);
      border-radius: 14px; padding: 1rem; margin: 1rem 0; overflow-x: auto; }
    .diag-wrap svg { display: block; width: 100%; max-width: 1000px; height: auto; margin: 0 auto; }
    .diag-caption { font-size: 0.85rem; color: var(--text-muted); text-align: center; margin-top: 0.5rem; }
    .ascii-flow { font-family: var(--font-code); font-size: 0.72rem; line-height: 1.45;
      background: var(--bg-secondary); border: 1px solid var(--border-color); border-radius: 10px;
      padding: 1rem 1.25rem; color: var(--text-secondary); overflow-x: auto; white-space: pre; margin: 1rem 0; }
    .nav-bar { position: fixed; bottom: 0; left: 0; right: 0; height: 56px;
      background: rgba(22,27,34,0.9); backdrop-filter: blur(16px); border-top: 1px solid var(--border-color);
      display: flex; align-items: center; justify-content: space-between; padding: 0 2rem; z-index: 500; }
    .nav-bar .slide-counter { font-family: var(--font-code); font-size: 0.85rem; color: var(--text-muted); min-width: 80px; }
    .nav-bar .nav-center { display: flex; gap: 0.5rem; }
    .nav-btn { display: inline-flex; align-items: center; justify-content: center; width: 40px; height: 40px;
      background: var(--bg-tertiary); border: 1px solid var(--border-color); border-radius: 8px;
      color: var(--text-secondary); font-size: 1.2rem; cursor: pointer; transition: all 0.2s ease; }
    .nav-btn:hover { border-color: var(--color-accent); color: var(--color-accent); background: var(--color-accent-dim); }
    .nav-bar .nav-hint { font-size: 0.78rem; color: var(--text-muted); min-width: 80px; text-align: right; }
    .nav-bar .nav-hint kbd { display: inline-block; padding: 0.1em 0.4em; font-family: var(--font-code);
      font-size: 0.72rem; background: var(--bg-tertiary); border: 1px solid var(--border-color);
      border-radius: 4px; color: var(--text-secondary); }
    .fs-btn, .overview-toggle { position: fixed; top: 16px; width: 36px; height: 36px; display: flex;
      align-items: center; justify-content: center; background: var(--bg-secondary);
      border: 1px solid var(--border-color); border-radius: 8px; color: var(--text-muted);
      cursor: pointer; z-index: 600; font-size: 1rem; transition: all 0.2s ease; }
    .overview-toggle { left: 16px; }
    .fs-btn { right: 16px; }
    .fs-btn:hover, .overview-toggle:hover { border-color: var(--color-accent); color: var(--color-accent); }
    .overview-panel { position: fixed; inset: 0; background: rgba(13,17,23,0.95); backdrop-filter: blur(20px);
      z-index: 900; display: none; padding: 60px 40px; overflow-y: auto; }
    .overview-panel.open { display: block; }
    .overview-panel h2 { font-size: 1.5rem; color: var(--color-accent); margin-bottom: 1.5rem;
      font-weight: 700; text-align: center; }
    .overview-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(200px, 1fr));
      gap: 1rem; max-width: 1200px; margin: 0 auto; }
    .overview-item { background: var(--bg-card); border: 1px solid var(--border-color); border-radius: 8px;
      padding: 1rem; cursor: pointer; transition: all 0.2s ease; font-size: 0.85rem; color: var(--text-secondary); }
    .overview-item:hover, .overview-item.current { border-color: var(--color-accent); background: var(--color-accent-dim); }
    .overview-item .ov-num { font-family: var(--font-code); font-size: 0.7rem; color: var(--color-accent); font-weight: 600; }
    .overview-item .ov-title { font-size: 0.9rem; color: var(--text-primary); font-weight: 600; margin-top: 0.3rem; }
    @media (max-width: 1024px) {
      .slide { padding: 40px 40px 70px; } .slide h1 { font-size: 2.2rem; } .slide h2 { font-size: 1.7rem; }
      .grid-3, .roadmap-grid { grid-template-columns: 1fr 1fr; }
    }
    @media (max-width: 768px) {
      .slide { padding: 30px 20px 70px; } .grid-2, .grid-3, .roadmap-grid { grid-template-columns: 1fr; }
    }
"""

JS = r"""
(function() {
  const slides = Array.from(document.querySelectorAll('.slide'));
  const total = slides.length;
  let current = 0;
  const progressBar = document.getElementById('progressBar');
  const currentLabel = document.getElementById('currentSlide');
  const totalLabel = document.getElementById('totalSlides');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');
  const fsBtn = document.getElementById('fsBtn');
  const overviewBtn = document.getElementById('overviewBtn');
  const overviewPanel = document.getElementById('overviewPanel');
  const overviewGrid = document.getElementById('overviewGrid');
  totalLabel.textContent = total;
  function buildOverview() {
    overviewGrid.innerHTML = '';
    slides.forEach(function(s, i) {
      var div = document.createElement('div');
      div.className = 'overview-item' + (i === current ? ' current' : '');
      div.innerHTML = '<div class="ov-num">Slajd ' + (i + 1) + '</div><div class="ov-title">' + (s.dataset.title || '') + '</div>';
      div.addEventListener('click', function() { goTo(i); overviewPanel.classList.remove('open'); });
      overviewGrid.appendChild(div);
    });
  }
  function revealFragments(slide) {
    slide.querySelectorAll('.frag').forEach(function(f, i) {
      setTimeout(function() { f.classList.add('visible'); }, 80 * i);
    });
  }
  function hideFragments(slide) { slide.querySelectorAll('.frag').forEach(function(f) { f.classList.remove('visible'); }); }
  function goTo(index) {
    if (index < 0 || index >= total || index === current) return;
    var oldSlide = slides[current];
    var newSlide = slides[index];
    hideFragments(oldSlide);
    if (index > current) {
      oldSlide.classList.remove('active');
      oldSlide.classList.add('exit-left');
      setTimeout(function() { oldSlide.classList.remove('exit-left'); }, 500);
    } else {
      oldSlide.classList.remove('active');
      oldSlide.style.transform = 'translateX(60px)';
      oldSlide.style.opacity = '0';
      setTimeout(function() { oldSlide.style.transform = ''; oldSlide.style.opacity = ''; }, 500);
    }
    current = index;
    newSlide.classList.add('active');
    revealFragments(newSlide);
    progressBar.style.width = ((current + 1) / total * 100) + '%';
    currentLabel.textContent = current + 1;
  }
  function next() { goTo(current + 1); }
  function prev() { goTo(current - 1); }
  slides[0].classList.add('active');
  revealFragments(slides[0]);
  progressBar.style.width = (1 / total * 100) + '%';
  prevBtn.addEventListener('click', prev);
  nextBtn.addEventListener('click', next);
  document.addEventListener('keydown', function(e) {
    if (overviewPanel.classList.contains('open')) {
      if (e.key === 'Escape' || e.key === 'g') overviewPanel.classList.remove('open');
      return;
    }
    switch(e.key) {
      case 'ArrowRight': case ' ': case 'PageDown': e.preventDefault(); next(); break;
      case 'ArrowLeft': case 'PageUp': e.preventDefault(); prev(); break;
      case 'Home': e.preventDefault(); goTo(0); break;
      case 'End': e.preventDefault(); goTo(total - 1); break;
      case 'f':
        if (!document.fullscreenElement) document.documentElement.requestFullscreen();
        else document.exitFullscreen();
        break;
      case 'g': buildOverview(); overviewPanel.classList.toggle('open'); break;
      case 'Escape': overviewPanel.classList.remove('open'); break;
    }
  });
  var touchStartX = 0;
  document.addEventListener('touchstart', function(e) { touchStartX = e.changedTouches[0].screenX; });
  document.addEventListener('touchend', function(e) {
    var diff = e.changedTouches[0].screenX - touchStartX;
    if (Math.abs(diff) > 60) { if (diff < 0) next(); else prev(); }
  });
  fsBtn.addEventListener('click', function() {
    if (!document.fullscreenElement) document.documentElement.requestFullscreen();
    else document.exitFullscreen();
  });
  overviewBtn.addEventListener('click', function() { buildOverview(); overviewPanel.classList.toggle('open'); });
})();
"""

# SVG helper — boje teme
G = "#4ade80"
B = "#60a5fa"
P = "#c084fc"
Y = "#f59e0b"
R = "#ef4444"
BG = "#161b22"
BD = "#30363d"
TX = "#e6edf3"
TS = "#8b949e"

def arrow(x1, y1, x2, y2, color=TS):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="2" marker-end="url(#arr)"/>'

def box(x, y, w, h, label, sub="", fill=BG, stroke=BD, tc=TX, fs=13):
    sub_y = y + h/2 + (8 if sub else 0)
    sub_el = f'<text x="{x+w/2}" y="{sub_y+16}" text-anchor="middle" fill="{TS}" font-size="10" font-family="JetBrains Mono,monospace">{sub}</text>' if sub else ""
    return f'''<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>
<text x="{x+w/2}" y="{sub_y}" text-anchor="middle" fill="{tc}" font-size="{fs}" font-weight="600" font-family="Inter,sans-serif">{label}</text>{sub_el}'''

def svg_header(w, h):
    return f'<svg viewBox="0 0 {w} {h}" xmlns="http://www.w3.org/2000/svg"><defs><marker id="arr" markerWidth="8" markerHeight="8" refX="6" refY="3" orient="auto"><path d="M0,0 L6,3 L0,6 Z" fill="{TS}"/></marker></defs>'

DIAG_PROBLEM = svg_header(920, 220) + f'''
  {box(20, 70, 130, 50, "Korisnik", "pitanje")}
  {arrow(150, 95, 200, 95)}
  {box(200, 55, 140, 80, "LLM", "bez konteksta", "#2d1f1f", R)}
  {arrow(340, 95, 390, 95, R)}
  {box(390, 55, 160, 80, "Odgovor", "halucinacija?", "#2d1f1f", R, R)}
  <text x="460" y="40" text-anchor="middle" fill="{R}" font-size="12" font-weight="700">BEZ RAG-a</text>
  <line x1="580" y1="30" x2="580" y2="190" stroke="{BD}" stroke-width="2" stroke-dasharray="6,4"/>
  {box(610, 70, 130, 50, "Korisnik", "pitanje")}
  {arrow(740, 95, 790, 95)}
  {box(790, 55, 110, 80, "RAG", "retrieval", "rgba(74,222,128,0.12)", G, G)}
  {arrow(900, 95, 920, 95)}
  <text x="460" y="175" text-anchor="middle" fill="{G}" font-size="11">Dokument → relevantni odlomci → LLM → tačan odgovor + izvor</text>
</svg>'''

DIAG_OFFLINE = svg_header(960, 160) + f'''
  <text x="480" y="22" text-anchor="middle" fill="{G}" font-size="13" font-weight="700">OFFLINE — indeksiranje (jednom / povremeno)</text>
  {box(10, 50, 120, 55, "Izvori", "PDF, TXT, web")}
  {arrow(130, 77, 175, 77)}
  {box(175, 50, 120, 55, "Chunking", "paragrafi")}
  {arrow(295, 77, 340, 77)}
  {box(340, 50, 140, 55, "Embedding", "tekst → vektor", "rgba(96,165,250,0.1)", B, B)}
  {arrow(480, 77, 525, 77)}
  {box(525, 50, 150, 55, "Vektorska baza", "Chroma / pgvector", "rgba(192,132,252,0.1)", P, P)}
  <text x="480" y="140" text-anchor="middle" fill="{Y}" font-size="11" font-family="JetBrains Mono,monospace">Poglavlje 6: preskačemo embedding — čuvamo listu stringova u Pythonu (dokument.py)</text>
</svg>'''

DIAG_ONLINE = svg_header(960, 200) + f'''
  <text x="480" y="22" text-anchor="middle" fill="{B}" font-size="13" font-weight="700">ONLINE — svako korisničko pitanje</text>
  {box(30, 45, 150, 45, "Korisnik", "Šta je Hutovo Blato?")}
  {arrow(180, 67, 230, 67)}
  {box(230, 40, 130, 55, "RETRIEVAL", "top-k = 2", "rgba(74,222,128,0.12)", G, G)}
  {arrow(360, 67, 410, 67)}
  {box(410, 40, 140, 55, "AUGMENTATION", "prompt + kontekst", "rgba(96,165,250,0.1)", B, B)}
  {arrow(550, 67, 600, 67)}
  {box(600, 40, 130, 55, "GENERATION", "DeepSeek/Ollama", "rgba(192,132,252,0.1)", P, P)}
  {arrow(730, 67, 780, 67)}
  {box(780, 45, 150, 45, "Odgovor", "+ prikaz izvora")}
  <text x="480" y="130" text-anchor="middle" fill="{TS}" font-size="11">Poglavlje 6: keyword bodovi  |  Poglavlje 7: cosine na embeddingu</text>
  <rect x="60" y="150" width="840" height="40" rx="8" fill="{BG}" stroke="{BD}"/>
  <text x="80" y="175" fill="{TS}" font-size="10" font-family="JetBrains Mono,monospace">SYSTEM: "Odgovaraj SAMO iz konteksta"  |  USER: "KONTEKST: ... PITANJE: ..."</text>
</svg>'''

DIAG_RAG = svg_header(900, 180) + f'''
  <text x="450" y="25" text-anchor="middle" fill="{TX}" font-size="14" font-weight="700">RAG = Retrieval + Augmented + Generation</text>
  {box(40, 60, 200, 70, "RETRIEVAL", "Pronađi relevantne odlomke", "rgba(74,222,128,0.12)", G, G, 14)}
  {arrow(240, 95, 310, 95)}
  {box(310, 60, 220, 70, "AUGMENTED", "Proširi prompt kontekstom", "rgba(96,165,250,0.1)", B, B, 14)}
  {arrow(530, 95, 600, 95)}
  {box(600, 60, 200, 70, "GENERATION", "LLM generiše odgovor", "rgba(192,132,252,0.1)", P, P, 14)}
  <text x="450" y="165" text-anchor="middle" fill="{TS}" font-size="11">Dva svijeta: offline indeksiranje + online odgovaranje</text>
</svg>'''

DIAG_KEYWORD_VS_SEM = svg_header(920, 240) + f'''
  <text x="230" y="25" text-anchor="middle" fill="{G}" font-size="12" font-weight="700">Keyword (Poglavlje 6)</text>
  <text x="690" y="25" text-anchor="middle" fill="{B}" font-size="12" font-weight="700">Semantic / Embedding (Poglavlje 7)</text>
  <line x1="460" y1="35" x2="460" y2="220" stroke="{BD}" stroke-width="2"/>
  {box(80, 50, 300, 40, "Upit: glavni grad Bosne")}
  {box(80, 110, 300, 40, "Traži ZAJEDNIČKE RIJEČI", "", "rgba(74,222,128,0.08)", G)}
  {box(80, 170, 300, 40, "✗ Propusti 'Sarajevo'", "nema match riječi", "#2d1f1f", R, R)}
  {box(540, 50, 300, 40, "Upit: glavni grad Bosne")}
  {box(540, 110, 300, 40, "Pretvori u VEKTOR značenja", "", "rgba(96,165,250,0.08)", B)}
  {box(540, 170, 300, 40, "✓ Pronađe 'Sarajevo'", "visok cosine score", "rgba(74,222,128,0.08)", G, G)}
</svg>'''

DIAG_EMBED = svg_header(500, 280) + f'''
  <text x="250" y="22" text-anchor="middle" fill="{TX}" font-size="12" font-weight="600">Prostor značenja (2D skica — stvarno 384–1536 dim.)</text>
  <rect x="40" y="40" width="420" height="220" rx="12" fill="{BG}" stroke="{BD}"/>
  <circle cx="120" cy="100" r="8" fill="{G}"/><text x="135" y="104" fill="{G}" font-size="11">Sutjeska</text>
  <circle cx="160" cy="130" r="8" fill="{G}"/><text x="175" y="134" fill="{G}" font-size="11">nacionalni park</text>
  <circle cx="300" cy="90" r="8" fill="{B}"/><text x="315" y="94" fill="{B}" font-size="11">Mostar</text>
  <circle cx="330" cy="120" r="8" fill="{B}"/><text x="345" y="124" fill="{B}" font-size="11">Stari Most</text>
  <circle cx="380" cy="200" r="8" fill="{P}"/><text x="280" y="210" fill="{P}" font-size="11">ćevapi / gastronomija</text>
  <circle cx="80" cy="210" r="8" fill="{R}"/><text x="95" y="214" fill="{R}" font-size="11">server port</text>
  <line x1="120" y1="100" x2="160" y2="130" stroke="{G}" stroke-width="1" stroke-dasharray="4,3" opacity="0.6"/>
  <line x1="300" y1="90" x2="330" y2="120" stroke="{B}" stroke-width="1" stroke-dasharray="4,3" opacity="0.6"/>
  <text x="250" y="265" text-anchor="middle" fill="{TS}" font-size="10">Slični koncepti = bliski vektori → visok cosine similarity</text>
</svg>'''

DIAG_COSINE = svg_header(480, 200) + f'''
  <text x="240" y="22" text-anchor="middle" fill="{TX}" font-size="12" font-weight="600">Cosine similarity — mjerimo UGAO između vektora</text>
  <line x1="80" y1="160" x2="400" y2="160" stroke="{BD}" stroke-width="1"/>
  <line x1="80" y1="160" x2="80" y2="50" stroke="{BD}" stroke-width="1"/>
  <line x1="80" y1="160" x2="320" y2="70" stroke="{G}" stroke-width="3"/>
  <line x1="80" y1="160" x2="280" y2="85" stroke="{B}" stroke-width="3"/>
  <text x="330" y="68" fill="{G}" font-size="11">pitanje</text>
  <text x="290" y="82" fill="{B}" font-size="11">chunk</text>
  <path d="M 110 160 A 35 35 0 0 0 105 135" fill="none" stroke="{Y}" stroke-width="2"/>
  <text x="125" y="145" fill="{Y}" font-size="12" font-weight="700">θ mali → visok cos</text>
  <text x="240" y="185" text-anchor="middle" fill="{TS}" font-size="10" font-family="JetBrains Mono,monospace">cos(θ) = (A·B) / (||A|| × ||B||)  →  top-k najviših score-ova</text>
</svg>'''

DIAG_ARCH_BASIC = svg_header(960, 220) + f'''
  <text x="480" y="22" text-anchor="middle" fill="{G}" font-size="13" font-weight="700">dan6-rag — arhitektura (port 8006)</text>
  {box(10, 55, 130, 50, "bih_turizam.txt", "podaci/")}
  {arrow(140, 80, 185, 80)}
  {box(185, 55, 120, 50, "dokument.py", "chunking")}
  {arrow(305, 80, 350, 80)}
  {box(350, 55, 120, 50, "pretraga.py", "keyword bodovi")}
  {arrow(470, 80, 515, 80)}
  {box(515, 45, 130, 70, "main.py", "FastAPI RAG", "rgba(74,222,128,0.12)", G, G)}
  {arrow(645, 80, 690, 80)}
  {box(690, 55, 120, 50, "LLM API", "DeepSeek")}
  <rect x="515" y="130" width="295" height="70" rx="10" fill="{BG}" stroke="{BD}"/>
  {box(530, 140, 100, 50, "static/", "web UI")}
  {box(650, 140, 90, 50, "cli/", "chat.py")}
  <text x="480" y="210" text-anchor="middle" fill="{TS}" font-size="10">GET /api/pretraga (bez LLM)  |  POST /api/chat (puni RAG)</text>
</svg>'''

DIAG_TWO_PROJECTS = svg_header(920, 260) + f'''
  <text x="460" y="22" text-anchor="middle" fill="{TX}" font-size="13" font-weight="700">Dva projekta — isti RAG tok, različit nivo</text>
  {box(330, 45, 260, 45, "Zajednički RAG obrazac", "Retrieval → Augmentation → Generation")}
  <line x1="460" y1="90" x2="460" y2="115" stroke="{TS}" stroke-width="2" marker-end="url(#arr)"/>
  {box(80, 120, 320, 110, "dan6-rag", "port 8006", "rgba(74,222,128,0.1)", G, G, 15)}
  <text x="240" y="155" text-anchor="middle" fill="{TS}" font-size="10">• 1 dokument (bih_turizam.txt)</text>
  <text x="240" y="175" text-anchor="middle" fill="{TS}" font-size="10">• integer bodovi, top_k=2</text>
  <text x="240" y="195" text-anchor="middle" fill="{TS}" font-size="10">• osnovni FastAPI + web + CLI</text>
  {box(520, 120, 320, 110, "dan6-rag-prosireni", "port 8016", "rgba(96,165,250,0.1)", B, B, 15)}
  <text x="680" y="155" text-anchor="middle" fill="{TS}" font-size="10">• svi .txt iz podaci/</text>
  <text x="680" y="175" text-anchor="middle" fill="{TS}" font-size="10">• normalizirani bodovi + prag + izvor</text>
  <text x="680" y="195" text-anchor="middle" fill="{TS}" font-size="10">• evaluacija.py — test kvalitete</text>
  <text x="460" y="250" text-anchor="middle" fill="{Y}" font-size="11">Prvo završite osnovni → zatim prošireni (ili kopirajte folder)</text>
</svg>'''

DIAG_PROSIRENI = svg_header(960, 200) + f'''
  <text x="480" y="22" text-anchor="middle" fill="{B}" font-size="13" font-weight="700">dan6-rag-prosireni — dodatni slojevi</text>
  {box(20, 50, 140, 55, "podaci/*.txt", "multi-dokument")}
  {arrow(160, 77, 205, 77)}
  {box(205, 50, 150, 55, "dokument.py", "izvor po chunku")}
  {arrow(355, 77, 400, 77)}
  {box(400, 50, 150, 55, "pretraga.py", "float bod 0–1")}
  {arrow(550, 77, 595, 77)}
  {box(595, 50, 130, 55, "main.py", ":8016")}
  {arrow(725, 77, 770, 77)}
  {box(770, 50, 170, 55, "evaluacija.py", "10+ test pitanja")}
  <text x="480" y="140" text-anchor="middle" fill="{TS}" font-size="10">Pokazuje gdje keyword radi — i gdje zakazuje (sinonimi, padeži)</text>
  <text x="480" y="175" text-anchor="middle" fill="{Y}" font-size="11" font-family="JetBrains Mono,monospace">python evaluacija.py  →  motivacija za embeddings (Poglavlje 7)</text>
</svg>'''

DIAG_CHUNK = svg_header(920, 180) + f'''
  <text x="460" y="22" text-anchor="middle" fill="{TX}" font-size="12" font-weight="600">Chunking — od cijelog dokumenta do pretraživih odlomaka</text>
  <rect x="30" y="45" width="200" height="110" rx="8" fill="{BG}" stroke="{BD}"/>
  <text x="130" y="70" text-anchor="middle" fill="{TS}" font-size="10">bih_turizam.txt</text>
  <text x="130" y="90" text-anchor="middle" fill="{TS}" font-size="9">paragraf 1...</text>
  <text x="130" y="108" text-anchor="middle" fill="{TS}" font-size="9">paragraf 2...</text>
  <text x="130" y="126" text-anchor="middle" fill="{TS}" font-size="9">paragraf N...</text>
  {arrow(230, 100, 280, 100)}
  <rect x="280" y="55" width="120" height="90" rx="8" fill="rgba(74,222,128,0.08)" stroke="{G}"/>
  <text x="340" y="85" text-anchor="middle" fill="{G}" font-size="10" font-weight="600">split</text>
  <text x="340" y="105" text-anchor="middle" fill="{TS}" font-size="9">\\n\\n</text>
  {arrow(400, 100, 450, 100)}
  <rect x="450" y="50" width="90" height="35" rx="6" fill="{BG}" stroke="{G}"/><text x="495" y="72" text-anchor="middle" fill="{TX}" font-size="9">chunk 1</text>
  <rect x="450" y="95" width="90" height="35" rx="6" fill="{BG}" stroke="{G}"/><text x="495" y="117" text-anchor="middle" fill="{TX}" font-size="9">chunk 2</text>
  <rect x="450" y="140" width="90" height="35" rx="6" fill="{BG}" stroke="{G}"/><text x="495" y="162" text-anchor="middle" fill="{TX}" font-size="9">chunk N</text>
  {arrow(540, 100, 590, 100)}
  {box(590, 70, 140, 60, "DIJELOVI[]", "lista u RAM-u")}
  <text x="460" y="175" text-anchor="middle" fill="{TS}" font-size="10">Poglavlje 7: svaki chunk → embedding → Chroma kolekcija</text>
</svg>'''

SLIDES = []

def slide(title, body):
    SLIDES.append(f'  <div class="slide" data-title="{title}">\n{body}\n  </div>')

# 1 Naslov
slide("Naslovni slajd", '''
    <div class="slide-title-bg"></div>
    <div class="slide-inner" style="text-align:center;">
      <div class="frag"><p class="small" style="margin-bottom:1rem;">AI u praksi &mdash; Primjena LLM-ova i AI alata u IT-u</p></div>
      <div class="frag"><h1 style="font-size:3.2rem;">Poglavlje 6</h1></div>
      <div class="frag"><p class="lead" style="max-width:750px;margin:0 auto 1.5rem;">RAG &mdash; Retrieval Augmented Generation</p></div>
      <div class="frag"><p class="subtitle">Od LLM chata do pretrage dokumenata &bull; teorija + dva praktična projekta</p></div>
      <div class="frag" style="margin-top:2rem;display:flex;gap:1rem;justify-content:center;flex-wrap:wrap;">
        <span class="tag tag-green">7&ndash;8 sati</span>
        <span class="tag tag-blue">dan6-rag + prosireni</span>
        <span class="tag tag-purple">Portovi 8006 / 8016</span>
      </div>
      <div class="frag" style="margin-top:2.5rem;"><p class="small">Pripremio: doc. dr. Erkan Islamović</p></div>
    </div>''')

# 2 Ciljevi
slide("Ciljevi Poglavlja 6", '''
    <div class="slide-inner">
      <div class="frag"><h2>&#127919; Teme dana 6</h2></div>
      <ul class="check-list">
        <li class="frag"><strong style="color:var(--color-accent)">Šta je RAG</strong> i zašto LLM sam po sebi nije baza znanja</li>
        <li class="frag">Vizualizovati <strong style="color:var(--color-accent2)">offline i online fazu</strong> RAG pipeline-a</li>
        <li class="frag">Razumjeti <strong>embeddings</strong>, cosine similarity i chunking (teorija)</li>
        <li class="frag">Implementirati <strong style="color:var(--color-accent)">keyword RAG</strong> u projektu <code style="font-family:var(--font-code);color:#e9967a;">dan6-rag</code></li>
        <li class="frag">Proširiti na <strong style="color:var(--color-accent2)">multi-dokument</strong> i evaluaciju u <code style="font-family:var(--font-code);color:#e9967a;">dan6-rag-prosireni</code></li>
        <li class="frag">Prepoznati <strong>halucinacije</strong> i kako grounding kontekstom smanjuje rizik</li>
        <li class="frag">Pripremiti teren za <strong>Poglavlje 7</strong> &mdash; pravi embeddings + ChromaDB</li>
      </ul>
    </div>''')

# 3 Roadmap
slide("Gdje smo i kuda idemo", '''
    <div class="slide-inner">
      <div class="frag"><h2>Put kroz kurs &mdash; Poglavlje 6 je most</h2></div>
      <div class="roadmap-grid frag">
        <div class="rm-card done"><div class="rm-day">Poglavlje 4</div><div class="rm-title">Function calling</div><div class="rm-desc">Live podaci, API</div><div class="rm-port">:8019</div></div>
        <div class="rm-card done"><div class="rm-day">Poglavlje 5</div><div class="rm-title">Retrospektiva</div><div class="rm-desc">Stateless chat</div><div class="rm-port">:8005</div></div>
        <div class="rm-card current"><div class="rm-day">Poglavlje 6</div><div class="rm-title">RAG uvod</div><div class="rm-desc">Keyword pretraga</div><div class="rm-port">:8006</div></div>
        <div class="rm-card"><div class="rm-day">Poglavlje 7</div><div class="rm-title">RAG napredni</div><div class="rm-desc">Embeddings + Chroma</div><div class="rm-port">:8000</div></div>
      </div>
      <div class="frag"><p>Poglavlje 6 povezuje <strong>statički chat</strong> (Poglavlja 2 i 5) s <strong>produkcijskom pretragom dokumenata</strong>.</p></div>
    </div>''')

# 4 Problem
slide("Problem: LLM bez vaših dokumenata", '''
    <div class="slide-inner">
      <div class="frag"><h2>Zašto običan chat nije dovoljan?</h2></div>
      <div class="frag diag-wrap">''' + DIAG_PROBLEM + '''<p class="diag-caption">LLM predviđa vjerovatne riječi &mdash; ne „zna" vaše interne pravilnike</p></div>
      <div class="grid-2 frag">
        <div class="s-card err"><h4>Bez izvora</h4><p>Model halucinira &mdash; zvuči uvjerljivo, ali je pogrešno.</p></div>
        <div class="s-card accent"><h4>S RAG-om</h4><p>Prvo dohvatimo relevantne odlomke, pa LLM odgovara iz konteksta + citat.</p></div>
      </div>
    </div>''')

# 5 Definicija RAG
slide("Šta je RAG?", '''
    <div class="slide-accent-bg"></div>
    <div class="slide-inner">
      <div class="frag"><h2>RAG &mdash; Retrieval Augmented Generation</h2></div>
      <div class="frag diag-wrap">''' + DIAG_RAG + '''</div>
      <div class="frag">
        <div class="quote-block"><p>LLM ne odgovara „iz glave" &mdash; prvo <em>dohvati</em> relevantne dijelove vaših dokumenata, pa tek onda generiše odgovor.</p></div>
      </div>
      <div class="frag"><p class="small">Analogija: referent otvori fascikl, označi stranice, pa pozove eksperta da objasni samo na osnovu označenog.</p></div>
    </div>''')

# 6 Zašto RAG
slide("Četiri problema koje RAG rješava", '''
    <div class="slide-inner">
      <div class="frag"><h2>Svrha RAG-a na fakultetu i u firmi</h2></div>
      <div class="grid-2">
        <div class="s-card frag"><h4>1. Nema vaših podataka</h4><p>LLM je treniran na javnom internetu do određenog datuma &mdash; ne zna interne pravilnike.</p></div>
        <div class="s-card frag"><h4>2. Context window</h4><p>Cijeli arhiv ne staje u prompt i košta previše tokena.</p></div>
        <div class="s-card frag"><h4>3. Halucinacije</h4><p>Bez izvora model izmišlja činjenice. RAG smanjuje rizik uz dobar kontekst.</p></div>
        <div class="s-card frag"><h4>4. Odakle dolazi informacija</h4><p>U ozbiljnim sistemima (fakultet, firma, zdravstvo) trebate znati odakle dolazi informacija.</p></div>
      </div>
    </div>''')

# 7 Usporedba
slide("RAG vs Chat vs Function Calling", '''
    <div class="slide-inner">
      <div class="frag"><h2>Kada šta koristiti?</h2></div>
      <div class="frag">
        <table class="compare-table">
          <thead><tr><th>Scenario</th><th>RAG?</th><th>Alternativa</th></tr></thead>
          <tbody>
            <tr><td>FAQ nad pravilnikom / zakonima</td><td><strong style="color:var(--color-accent)">Da</strong></td><td>&mdash;</td></tr>
            <tr><td>Live vrijeme, tečaj, API podaci</td><td>Ne</td><td>Function calling (Poglavlje 4)</td></tr>
            <tr><td>Mali fiksni JSON (10 filmova)</td><td>Ne nužno</td><td>Staviti u prompt (Poglavlje 2)</td></tr>
            <tr><td>Kreativno pisanje</td><td>Rijetko</td><td>Čist chat</td></tr>
          </tbody>
        </table>
      </div>
      <div class="frag">
        <table class="compare-table" style="margin-top:0.5rem;">
          <thead><tr><th>Aspekt</th><th>Poglavlje 5 (chat)</th><th>Poglavlje 6 (RAG)</th></tr></thead>
          <tbody>
            <tr><td>Izvor znanja</td><td>Samo system prompt</td><td><strong>Dokument + prompt</strong></td></tr>
            <tr><td>Pretraga</td><td>Nema</td><td><strong>Keyword (danas)</strong></td></tr>
            <tr><td>Port</td><td>8005</td><td><strong>8006</strong></td></tr>
          </tbody>
        </table>
      </div>
    </div>''')

# 8 Offline
slide("Offline faza — indeksiranje", '''
    <div class="slide-inner">
      <div class="frag"><h2>Faza 1: Priprema dokumenata (offline)</h2></div>
      <div class="frag diag-wrap">''' + DIAG_OFFLINE + '''</div>
      <div class="frag"><p>Izvršava se <strong>jednom ili povremeno</strong> kad se dokumenti promijene &mdash; ne pri svakom pitanju korisnika.</p></div>
    </div>''')

# 9 Online
slide("Online faza — odgovaranje", '''
    <div class="slide-inner">
      <div class="frag"><h2>Faza 2: Svako korisničko pitanje (online)</h2></div>
      <div class="frag diag-wrap">''' + DIAG_ONLINE + '''</div>
    </div>''')

# 10 Chunking
slide("Chunking strategije", '''
    <div class="slide-inner">
      <div class="frag"><h2>Kako dijelimo veliki dokument?</h2></div>
      <div class="frag diag-wrap">''' + DIAG_CHUNK + '''</div>
      <div class="frag">
        <table class="compare-table">
          <thead><tr><th>Strategija</th><th>Poglavlje 6</th><th>Produkcija</th></tr></thead>
          <tbody>
            <tr><td>Po paragrafu (<code>\\n\\n</code>)</td><td><strong>da</strong></td><td>Mali dokumenti</td></tr>
            <tr><td>Fiksna veličina + overlap</td><td>ne</td><td>Dugi PDF-ovi</td></tr>
            <tr><td>Po naslovu (H1/H2)</td><td>ne</td><td>Strukturirani docs</td></tr>
          </tbody>
        </table>
      </div>
    </div>''')

# 11 Keyword
slide("Keyword pretraga (Poglavlje 6)", '''
    <div class="slide-inner">
      <div class="frag"><h2>Retrieval danas: zajedničke riječi</h2></div>
      <div class="frag diag-wrap">''' + DIAG_KEYWORD_VS_SEM + '''</div>
      <div class="frag">
        <div class="ascii-flow">pitanje: "Gdje je Sutjeska?"
  → ocisti_rijeci() → {sutjeska}
  → za svaki odlomak: bod = |pitanje ∩ odlomak|
  → sortiraj → top_k = 2</div>
      </div>
    </div>''')

# 12 Embeddings
slide("Embeddings — teorija", '''
    <div class="slide-inner">
      <div class="frag"><h2>Tekst kao vektor u prostoru značenja</h2></div>
      <div class="grid-2">
        <div class="frag diag-wrap">''' + DIAG_EMBED + '''</div>
        <div class="frag diag-wrap">''' + DIAG_COSINE + '''</div>
      </div>
      <div class="frag"><p class="small"><span class="tag tag-yellow">Poglavlje 6</span> ne računamo embeddinge u kodu &mdash; <span class="tag tag-blue">Poglavlje 7</span> dodaje pravi pipeline i Chroma kolekciju.</p></div>
    </div>''')

# 13 Vektorske baze
slide("Vektorske baze i ChromaDB", '''
    <div class="slide-inner">
      <div class="frag"><h2>Gdje čuvamo chunkove?</h2></div>
      <div class="grid-2 frag">
        <div class="s-card accent"><h4>Poglavlje 6: Python lista</h4><p><code>DIJELOVI[]</code> u RAM-u &mdash; transparentno, nula infrastrukture, idealno za učenje.</p></div>
        <div class="s-card accent2"><h4>Poglavlje 7: ChromaDB</h4><p>Vektorska baza u Dockeru na portu <strong>8000</strong> &mdash; HNSW pretraga miliona vektora.</p></div>
      </div>
      <div class="s-card warn frag" style="margin-top:1rem;">
        <h4>&#9888; Dva porta &mdash; ne miješajte!</h4>
        <p><strong>8006</strong> = vaš RAG chat (dan6-rag) &nbsp;|&nbsp; <strong>8000</strong> = ChromaDB u Dockeru (teorija + notebook)</p>
      </div>
    </div>''')

# 14 Dva projekta
slide("Dva projekta danas", '''
    <div class="slide-accent-bg"></div>
    <div class="slide-inner">
      <div class="frag"><h2>Gradimo dva projekta &mdash; isti koncept, različit nivo</h2></div>
      <div class="frag diag-wrap">''' + DIAG_TWO_PROJECTS + '''</div>
    </div>''')

# 15 dan6-rag arhitektura
slide("Projekt 1: dan6-rag", '''
    <div class="slide-inner">
      <div class="frag"><h2>dan6-rag &mdash; osnovni keyword RAG</h2></div>
      <div class="frag diag-wrap">''' + DIAG_ARCH_BASIC + '''</div>
      <div class="frag">
        <div class="ascii-flow">cd projekti\\dan6-rag
uvicorn main:app --reload --port 8006
→ http://localhost:8006</div>
      </div>
    </div>''')

# 16 Implementacija koraci
slide("Implementacija dan6-rag — korak po korak", '''
    <div class="slide-inner">
      <div class="frag"><h2>Kako gradimo RAG u kodu</h2></div>
      <ol class="check-list frag" style="list-style:none;">
        <li class="frag"><strong>dokument.py</strong> &mdash; učitaj <code>bih_turizam.txt</code>, podijeli na paragrafe (<code>DIJELOVI</code>)</li>
        <li class="frag"><strong>pretraga.py</strong> &mdash; <code>pronadi_relevantne(pitanje, dijelovi, top_k=2)</code></li>
        <li class="frag"><strong>main.py</strong> &mdash; spoji kontekst u prompt, pozovi LLM, vrati <code>pronadeni_dijelovi</code></li>
        <li class="frag"><strong>static/index.html</strong> &mdash; prikaži pronađene odlomke + odgovor</li>
        <li class="frag"><strong>cli/chat.py</strong> &mdash; <code>--pretraga</code> (bez LLM) ili <code>--poruka</code> (puni RAG)</li>
      </ol>
      <div class="s-card accent2 frag" style="margin-top:1rem;">
        <h4>System prompt (grounding)</h4>
        <p style="font-family:var(--font-code);font-size:0.85rem;">"Odgovaraj SAMO na osnovu KONTEKSTA... Ako nije u kontekstu, reci: U dokumentu nemam tu informaciju."</p>
      </div>
    </div>''')

# 17 pitaj_rag tok
slide("Tok funkcije pitaj_rag()", '''
    <div class="slide-inner">
      <div class="frag"><h2>Šta se dešava u main.py pri svakom pitanju?</h2></div>
      <div class="frag">
        <div class="ascii-flow">POST /api/chat  { poruka: "Šta je Hutovo Blato?" }
        │
        ├─► pronadi_relevantne()     →  top 2 odlomka + bodovi
        │
        ├─► kontekst = join(odlomci)
        │
        ├─► user_msg = "KONTEKST:\\n...\\n\\nPITANJE: ..."
        │
        ├─► client.chat.completions.create(system + user)
        │
        └─► JSON { odgovor, pronadeni_dijelovi }</div>
      </div>
      <div class="frag"><p><code>GET /api/pretraga?q=...</code> testira samo retrieval &mdash; <strong>bez LLM troška</strong>.</p></div>
    </div>''')

# 18 prosireni
slide("Projekt 2: dan6-rag-prosireni", '''
    <div class="slide-inner">
      <div class="frag"><h2>dan6-rag-prosireni &mdash; produkcijski koraci</h2></div>
      <div class="frag diag-wrap">''' + DIAG_PROSIRENI + '''</div>
      <div class="frag">
        <table class="compare-table">
          <thead><tr><th>Aspekt</th><th>dan6-rag</th><th>dan6-rag-prosireni</th></tr></thead>
          <tbody>
            <tr><td>Dokumenti</td><td>1 TXT</td><td><strong>Svi .txt u podaci/</strong></td></tr>
            <tr><td>Bod</td><td>integer (broj riječi)</td><td><strong>float 0.0–1.0 + prag</strong></td></tr>
            <tr><td>Izvor</td><td>ne</td><td><strong>izvor po chunku</strong></td></tr>
            <tr><td>Evaluacija</td><td>ne</td><td><strong>evaluacija.py</strong></td></tr>
            <tr><td>Port</td><td>8006</td><td><strong>8016</strong></td></tr>
          </tbody>
        </table>
      </div>
    </div>''')

# 19 Satnica
slide("Satnica dana", '''
    <div class="slide-inner">
      <div class="frag"><h2>Plan sesije (9:00 &ndash; 15:45)</h2></div>
      <div class="frag">
        <table class="compare-table">
          <thead><tr><th>Vrijeme</th><th>Aktivnost</th></tr></thead>
          <tbody>
            <tr><td>09:00&ndash;09:15</td><td>Dobrodošlica, ciljevi, mapa RAG-a (ova prezentacija)</td></tr>
            <tr><td>09:15&ndash;10:00</td><td>Teorija: šta je RAG i zašto</td></tr>
            <tr><td>10:15&ndash;11:15</td><td>Embeddings, cosine, chunking</td></tr>
            <tr><td>11:15&ndash;12:15</td><td>Vektorske baze, Chroma demo</td></tr>
            <tr><td>13:15&ndash;14:55</td><td><strong>Gradnja dan6-rag</strong> (keyword RAG)</td></tr>
            <tr><td>15:10&ndash;15:45</td><td>Vježbe, prosireni, zaključak</td></tr>
          </tbody>
        </table>
      </div>
      <div class="frag"><p class="small">Puni vodič: <code>projekti/dan6-rag/uputstvo.html</code> &bull; Kurikulum: <code>docs/dan6.html</code></p></div>
    </div>''')

# 20 Demo checklist
slide("Checkpointi za studente", '''
    <div class="slide-inner">
      <div class="frag"><h2>Šta student mora uspjeti pokrenuti?</h2></div>
      <ul class="check-list">
        <li class="frag"><code>python -c "from dokument import DIJELOVI; print(len(DIJELOVI))"</code> &rarr; nije 0</li>
        <li class="frag"><code>GET /api/pretraga?q=Sutjeska</code> &rarr; vidi bodove i odlomke</li>
        <li class="frag">Web UI prikazuje <strong>pronadene_dijelovi</strong> prije odgovora</li>
        <li class="frag">Pitanje izvan dokumenta &rarr; „U dokumentu nemam tu informaciju"</li>
        <li class="frag">CLI: <code>python cli/chat.py --pretraga "Mostar"</code></li>
        <li class="frag">(Napredno) <code>python evaluacija.py</code> u prosireni projektu</li>
      </ul>
    </div>''')

# 21 Poglavlje 7 preview
slide("Šta dolazi u Poglavlju 7?", '''
    <div class="slide-inner">
      <div class="frag"><h2>Od keyword-a do pravog RAG-a</h2></div>
      <div class="grid-3 frag">
        <div class="s-card accent"><h4>Danas (Poglavlje 6)</h4><p>Keyword bodovi<br>Python lista<br>Transparentan tok</p></div>
        <div class="s-card" style="text-align:center;padding:2rem 1rem;"><h4 style="font-size:2rem;">&#10142;</h4></div>
        <div class="s-card accent2"><h4>Sljedeće: Poglavlje 7</h4><p>Embedding model<br>Chroma kolekcija<br>Cosine pretraga</p></div>
      </div>
      <div class="frag">
        <div class="quote-block"><p>evaluacija.py pokazuje gdje keyword zakazuje &mdash; „glavni grad Bosne" ne pronalazi „Sarajevo". To je motivacija za embeddings.</p></div>
      </div>
    </div>''')

# 22 Greške
slide("Česte greške", '''
    <div class="slide-inner">
      <div class="frag"><h2>Na šta paziti?</h2></div>
      <div class="grid-2">
        <div class="s-card err frag"><h4>Port 8000 vs 8006</h4><p>Chroma nije vaš chat. RAG app je uvijek na 8006 (ili 8016).</p></div>
        <div class="s-card err frag"><h4>DIJELOVI = 0</h4><p>Putanja do <code>podaci/bih_turizam.txt</code> nije ispravna.</p></div>
        <div class="s-card warn frag"><h4>LLM ignorira kontekst</h4><p>System prompt mora eksplicitno reći „SAMO iz konteksta".</p></div>
        <div class="s-card warn frag"><h4>Prevelik TOP_K</h4><p>Previše chunkova = šum u promptu. Poglavlje 6: <code>TOP_K = 2</code>.</p></div>
      </div>
    </div>''')

# 23 Završni
slide("Pitanja i diskusija", '''
    <div class="slide-title-bg"></div>
    <div class="slide-inner" style="text-align:center;">
      <div class="frag"><h1 style="font-size:3rem;">Pitanja?</h1></div>
      <div class="frag"><p class="lead" style="margin:0 auto 2rem;">Teorija je jasna &mdash; sada gradimo RAG u kodu!</p></div>
      <div class="frag">
        <div class="s-card" style="max-width:650px;margin:0 auto;text-align:left;">
          <h4>Diskusija</h4>
          <ol style="padding-left:1.2em;color:var(--text-secondary);font-size:1rem;">
            <li style="padding:0.3rem 0;">Koji dokumenti na vašem fakultetu ili u firmi bi bili idealni za RAG?</li>
            <li style="padding:0.3rem 0;">Keyword ili embedding &mdash; kada biste riskirali keyword u produkciji?</li>
            <li style="padding:0.3rem 0;">Kako biste provjerili da AI ne halucinira odgovor?</li>
          </ol>
        </div>
      </div>
      <div class="frag" style="margin-top:2rem;">
        <p class="small">docs/dan6.html &bull; projekti/dan6-rag/uputstvo.html &bull; prezentacija-dan6.html</p>
      </div>
    </div>''')

html = f'''<!DOCTYPE html>
<html lang="bs">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>Poglavlje 6 — RAG Prezentacija | AI u praksi</title>
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&family=JetBrains+Mono:wght@400;500;600&display=swap" rel="stylesheet">
  <style>
    /* AI u praksi — Prezentacija Poglavlje 6 — RAG */
{CSS}
  </style>
</head>
<body>

<div class="progress-bar" id="progressBar"></div>
<button class="overview-toggle" id="overviewBtn" title="Pregled slajdova (G)">&#9783;</button>
<button class="fs-btn" id="fsBtn" title="Fullscreen (F)">&#x26F6;</button>

<div class="overview-panel" id="overviewPanel">
  <h2>Pregled slajdova</h2>
  <div class="overview-grid" id="overviewGrid"></div>
</div>

<div class="deck" id="deck">
{chr(10).join(SLIDES)}
</div>

<div class="nav-bar">
  <div class="slide-counter"><span id="currentSlide">1</span> / <span id="totalSlides"></span></div>
  <div class="nav-center">
    <button class="nav-btn" id="prevBtn" title="Prethodni">&#8592;</button>
    <button class="nav-btn" id="nextBtn" title="Sljedeći">&#8594;</button>
  </div>
  <div class="nav-hint"><kbd>&#8592;</kbd> <kbd>&#8594;</kbd> ili <kbd>Space</kbd></div>
</div>

<script>
{JS}
</script>
</body>
</html>
'''

OUT.write_text(html, encoding="utf-8")
print(f"Wrote {OUT} ({len(SLIDES)} slides, {len(html)} bytes)")
