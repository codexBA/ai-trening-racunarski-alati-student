"""Inject Poglavlje 4 recap slides into prezentacija-dan4-uvod.html."""
from pathlib import Path

SLIDES = r'''  <!-- ==================== SLIDE 1: NASLOV ==================== -->
  <div class="slide" data-title="Naslovni slajd">
    <div class="slide-title-bg"></div>
    <div class="slide-inner" style="text-align:center;">
      <div class="frag"><p class="small" style="margin-bottom:1rem;">AI u praksi &mdash; Primjena LLM-ova i AI alata u IT-u</p></div>
      <div class="frag"><h1 style="font-size:3rem;">Poglavlje 4</h1></div>
      <div class="frag"><p class="lead" style="max-width:750px;margin:0 auto 1.5rem;">Od chata do agenata koji koriste alate</p></div>
      <div class="frag"><p class="subtitle">Recap Poglavlja 1&ndash;3 &bull; Uvod u function calling</p></div>
      <div class="frag" style="margin-top:2.5rem;display:flex;gap:1.5rem;justify-content:center;flex-wrap:wrap;">
        <span class="tag tag-green">~20 min</span>
        <span class="tag tag-blue">Otvaranje sesije</span>
        <span class="tag tag-purple">mini-adresar + dan4-prognoza</span>
      </div>
      <div class="frag" style="margin-top:3rem;"><p class="small">Pripremio: doc. dr. Erkan Islamović</p></div>
    </div>
  </div>

  <!-- ==================== SLIDE 2: CILJ ==================== -->
  <div class="slide" data-title="Cilj otvaranja">
    <div class="slide-inner">
      <div class="frag"><h2>&#127919; Cilj ovog otvaranja</h2></div>
      <ul class="check-list">
        <li class="frag">Povezati <strong style="color:var(--color-accent2);">Poglavlje 1, 2 i 3</strong> u jednu sliku &mdash; šta smo već gradili</li>
        <li class="frag">Podsjetiti se na <strong style="color:var(--color-accent);">zajednički pattern</strong> svih projekata</li>
        <li class="frag">Objasniti <strong style="color:var(--color-accent);">zašto danas</strong> prelazimo na function calling</li>
        <li class="frag">Predstaviti <strong style="color:var(--color-accent3);">dva projekta</strong>: <code style="font-family:var(--font-code);color:#e9967a;">mini-adresar</code> i <code style="font-family:var(--font-code);color:#e9967a;">dan4-prognoza</code></li>
        <li class="frag">Pripremiti vas za današnji rad &mdash; teorija, demo, kod</li>
      </ul>
    </div>
  </div>

  <!-- ==================== SLIDE 3: PUT ==================== -->
  <div class="slide" data-title="Put kroz kurs">
    <div class="slide-accent-bg"></div>
    <div class="slide-inner">
      <div class="frag"><h2>&#128204; Gdje smo &mdash; Poglavlje 0 do Poglavlja 4</h2></div>
      <div class="frag"><p>Tri dana prakse iza nas. Danas AI prelazi od <strong style="color:var(--color-accent2);">čistog chata</strong> u <strong style="color:var(--color-accent);">agenta s alatima</strong>.</p></div>
      <div class="roadmap-grid">
        <div class="rm-card done frag"><div class="rm-day">Poglavlje 0</div><div class="rm-title">Uvod u AI</div><div class="rm-desc">Teorija, historija</div><div class="rm-port">Teorija</div></div>
        <div class="rm-card done frag"><div class="rm-day">Poglavlje 1</div><div class="rm-title">Tokeni &amp; LLM</div><div class="rm-desc">API, temperatura</div><div class="rm-port">:8001</div></div>
        <div class="rm-card done frag"><div class="rm-day">Poglavlje 2</div><div class="rm-title">Chat &amp; JSON</div><div class="rm-desc">Messages, prompt</div><div class="rm-port">:8002</div></div>
        <div class="rm-card done frag"><div class="rm-day">Poglavlje 3</div><div class="rm-title">Lokalni LLM</div><div class="rm-desc">Ollama, GDPR</div><div class="rm-port">:8003</div></div>
        <div class="rm-card current frag"><div class="rm-day">Poglavlje 4</div><div class="rm-title">Function Calling</div><div class="rm-desc">Alati, JSON Schema</div><div class="rm-port">:8004 / :8019</div></div>
        <div class="rm-card frag"><div class="rm-day">Poglavlje 5</div><div class="rm-title">RAG</div><div class="rm-desc">Embeddings</div><div class="rm-port">:8005</div></div>
        <div class="rm-card frag"><div class="rm-day">Poglavlje 6</div><div class="rm-title">RAG uvod</div><div class="rm-desc">Embeddings, chunking</div><div class="rm-port">:8006</div></div>
        <div class="rm-card frag"><div class="rm-day">Poglavlje 7</div><div class="rm-title">Finalni</div><div class="rm-desc">Prezentacije</div><div class="rm-port">:8007</div></div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 4: POGLAVLJE 1 TEORIJA ==================== -->
  <div class="slide" data-title="Poglavlje 1 — teorija">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 1 &mdash; Tokeni, temperatura, LLM osnove</h2></div>
      <div class="grid-2">
        <div class="s-card accent frag">
          <h4>Šta je LLM?</h4>
          <p>Model treniran da predviđa sljedeći token. Inference &ne; treniranje.</p>
        </div>
        <div class="s-card accent2 frag">
          <h4>Tokeni</h4>
          <p>Jedinica naplate i konteksta. ~0.75 riječi po tokenu. Kontekst prozor.</p>
        </div>
        <div class="s-card frag">
          <h4>Temperatura</h4>
          <p>0.0 = deterministički, 0.7+ = kreativno. Posao: ~0.3</p>
        </div>
        <div class="s-card frag">
          <h4>Cijena API-ja</h4>
          <p>Input + output tokeni. DeepSeek jeftin; računamo trošak poziva.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 5: POGLAVLJE 1 PROJEKT ==================== -->
  <div class="slide" data-title="Poglavlje 1 — projekt">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 1 &mdash; Projekt <code style="font-family:var(--font-code);color:#e9967a;">dan1-tokeni</code></h2></div>
      <div class="frag"><p>Port <span class="tag tag-green">:8001</span> &mdash; prvi puni FastAPI + LLM projekat.</p></div>
      <div class="grid-2">
        <div class="s-card accent frag">
          <h4>&#127760; Web</h4>
          <p>Token vizualizator, slider temperature, live API pozivi u browseru.</p>
        </div>
        <div class="s-card accent2 frag">
          <h4>&#128187; CLI</h4>
          <p><code style="font-family:var(--font-code);font-size:0.85em;color:#e9967a;">token_count.py</code> &mdash; tiktoken bez browsera.</p>
        </div>
      </div>
      <div class="frag">
        <div class="s-card" style="margin-top:1rem;">
          <p style="margin:0;"><strong>Wow moment:</strong> Vidjeli ste da isti tekst na bosanskom i engleskom košta različit broj tokena &mdash; i da temperatura mijenja odgovor.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 6: POGLAVLJE 1 PATTERN ==================== -->
  <div class="slide" data-title="Poglavlje 1 — pattern">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 1 &mdash; Pattern koji koristimo i danas</h2></div>
      <ul class="check-list">
        <li class="frag"><code style="font-family:var(--font-code);color:#e9967a;">.env</code> + <code style="font-family:var(--font-code);color:#e9967a;">get_llm_client()</code> &mdash; DeepSeek ako ima ključ, inače Ollama</li>
        <li class="frag">FastAPI <code style="font-family:var(--font-code);color:#e9967a;">main.py</code> kao backend</li>
        <li class="frag"><code style="font-family:var(--font-code);color:#e9967a;">static/</code> web + <code style="font-family:var(--font-code);color:#e9967a;">cli/</code> konzola + <code style="font-family:var(--font-code);color:#e9967a;">notebooks/</code></li>
        <li class="frag">OpenAI SDK &mdash; isti kod za cloud i lokalni Ollama (<code style="font-family:var(--font-code);color:#e9967a;">base_url</code>)</li>
      </ul>
      <div class="frag">
        <div class="quote-block">
          <p>Naučili ste strukturu jednom. Svako sljedeće poglavlje dodaje novi koncept, ne novu arhitekturu.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 7: POGLAVLJE 2 CHAT ==================== -->
  <div class="slide" data-title="Poglavlje 2 — chat API">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 2 &mdash; Chat API i stateless backend</h2></div>
      <div class="frag"><p>LLM chat nije magija &mdash; to je niz poruka <code style="font-family:var(--font-code);color:#e9967a;">messages[]</code> s ulogama:</p></div>
      <div class="grid-3">
        <div class="s-card accent2 frag"><h4>system</h4><p>Pravila, persona, kontekst</p></div>
        <div class="s-card accent frag"><h4>user</h4><p>Pitanje korisnika</p></div>
        <div class="s-card accent3 frag"><h4>assistant</h4><p>Odgovor modela</p></div>
      </div>
      <div class="frag">
        <div class="s-card warn" style="margin-top:1rem;">
          <p style="margin:0;"><strong>Ključno:</strong> Backend ne pamti razgovor. Frontend (ili vi u CLI) šaljete <em>cijelu historiju</em> pri svakom pozivu.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 8: POGLAVLJE 2 TRI PROJEKTA ==================== -->
  <div class="slide" data-title="Poglavlje 2 — tri projekta">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 2 &mdash; Progresija kroz tri projekta</h2></div>
      <div class="ascii-flow frag">A: Šaljivi Asistent (:8017)  →  B: Kviz Majstor (:8018)  →  C: Film Chat (:8002)
   chat + prompt              JSON output + Pydantic         historija + JSON baza</div>
      <div class="grid-3">
        <div class="s-card frag"><h4>A &mdash; 8017</h4><p>Chat, temperatura, persona. Bez historije.</p></div>
        <div class="s-card frag"><h4>B &mdash; 8018</h4><p>Strukturirani JSON odgovor, validacija.</p></div>
        <div class="s-card accent frag"><h4>C &mdash; 8002</h4><p>Historija, katalog filmova, RAG-lite.</p></div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 9: POGLAVLJE 2 JSON ==================== -->
  <div class="slide" data-title="Poglavlje 2 — system prompt i JSON">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 2 &mdash; System prompt i strukturirani output</h2></div>
      <div class="grid-2">
        <div class="s-card accent2 frag">
          <h4>System prompt</h4>
          <p>Definiše ponašanje: ton, jezik, format, granice. Zero-shot, few-shot, chain-of-thought.</p>
        </div>
        <div class="s-card accent frag">
          <h4>JSON output</h4>
          <p><code style="font-family:var(--font-code);color:#e9967a;">response_format</code> + Pydantic model. AI vraća podatke, ne samo tekst.</p>
        </div>
      </div>
      <div class="frag">
        <p>Ovo je temelj za Poglavlje 4: alati su također definisani kao <strong style="color:var(--color-accent);">strukturirani JSON</strong> (JSON Schema).</p>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 10: POGLAVLJE 2 FILM ==================== -->
  <div class="slide" data-title="Poglavlje 2 — film chat">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 2 &mdash; Kulminacija: <code style="font-family:var(--font-code);color:#e9967a;">dan2-film-chat</code></h2></div>
      <ul class="check-list">
        <li class="frag">Chat s <strong>historijom</strong> &mdash; frontend drži <code style="font-family:var(--font-code);color:#e9967a;">poruke[]</code></li>
        <li class="frag">JSON katalog <code style="font-family:var(--font-code);color:#e9967a;">filmovi.json</code> ubačen u kontekst</li>
        <li class="frag"><strong>RAG-lite</strong> &mdash; podaci u promptu, ne u bazi vektora (to je Poglavlje 5)</li>
        <li class="frag">Token counting &mdash; historija raste, trošak raste</li>
        <li class="frag">Web + CLI &mdash; isti backend, dva klijenta</li>
      </ul>
    </div>
  </div>

  <!-- ==================== SLIDE 11: POGLAVLJE 3 ZASTO ==================== -->
  <div class="slide" data-title="Poglavlje 3 — zašto lokalno">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 3 &mdash; Zašto lokalni LLM?</h2></div>
      <div class="grid-2">
        <div class="s-card accent frag">
          <h4>&#128274; Privatnost</h4>
          <p>JMBG, zdravstveni podaci, interni dokumenti &mdash; ne idu na cloud.</p>
        </div>
        <div class="s-card accent2 frag">
          <h4>&#128187; Offline</h4>
          <p>Radi bez interneta kad je model preuzet.</p>
        </div>
        <div class="s-card frag">
          <h4>&#9878;&#65039; GDPR</h4>
          <p>Potpuna kontrola nad podacima (fakultet, firma).</p>
        </div>
        <div class="s-card frag">
          <h4>&#128176; Trošak</h4>
          <p>Nema naplate po tokenu &mdash; samo hardver i struja.</p>
        </div>
      </div>
      <div class="frag"><p style="margin-top:1rem;">U Poglavlju 1 i 2 podaci su putovali na DeepSeek. U Poglavlju 3: <strong style="color:var(--color-accent);">sve ostaje na vašem računaru</strong>.</p></div>
    </div>
  </div>

  <!-- ==================== SLIDE 12: POGLAVLJE 3 OLLAMA ==================== -->
  <div class="slide" data-title="Poglavlje 3 — Ollama">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 3 &mdash; Ollama i kvantizacija</h2></div>
      <div class="grid-2">
        <div class="s-card accent2 frag">
          <h4>Ollama :11434</h4>
          <p>Docker kontejner, <code style="font-family:var(--font-code);color:#e9967a;">ollama pull llama3.2:1b</code>, OpenAI-kompatibilan <code style="font-family:var(--font-code);color:#e9967a;">/v1/chat/completions</code></p>
        </div>
        <div class="s-card frag">
          <h4>Kvantizacija</h4>
          <p>1b / 3b / 8b &mdash; manji modeli za slabiji RAM. Q4 stane na laptop od 8 GB.</p>
        </div>
      </div>
      <div class="frag">
        <div class="s-card accent" style="margin-top:1rem;">
          <p style="margin:0;"><strong>Isti SDK:</strong> promijenite samo <code style="font-family:var(--font-code);color:#e9967a;">base_url</code> &mdash; Python kod ostaje isti.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 13: POGLAVLJE 3 PROJEKT ==================== -->
  <div class="slide" data-title="Poglavlje 3 — projekt">
    <div class="slide-inner">
      <div class="frag"><h2>Poglavlje 3 &mdash; Projekt <code style="font-family:var(--font-code);color:#e9967a;">dan3-ollama</code> (:8003)</h2></div>
      <div class="grid-2">
        <div class="s-card frag"><h4>Lokalni chat</h4><p>Samo Ollama &mdash; 0 podataka van mreže</p></div>
        <div class="s-card frag"><h4>Usporedba</h4><p>DeepSeek vs Ollama na bosanskom (paralelno)</p></div>
        <div class="s-card frag"><h4>SSE streaming</h4><p>Token po token u browseru</p></div>
        <div class="s-card frag"><h4>Modelfile</h4><p>Vlastiti system prompt u Ollama modelu</p></div>
      </div>
      <div class="frag"><p style="margin-top:1rem;">Spremni ste za Poglavlje 4: imate i cloud i lokalni LLM u istom <code style="font-family:var(--font-code);color:#e9967a;">get_llm_client()</code> patternu.</p></div>
    </div>
  </div>

  <!-- ==================== SLIDE 14: ARHITEKTURA ==================== -->
  <div class="slide" data-title="Zajednička arhitektura">
    <div class="slide-inner">
      <div class="frag"><h2>&#128736;&#65039; Zajednička arhitektura (Poglavlje 1&ndash;4)</h2></div>
      <div class="grid-2">
        <div class="frag">
          <div class="s-card accent2">
            <h4>Tehnologije</h4>
            <ul style="list-style:none;padding:0;">
              <li style="padding:0.3rem 0;color:var(--text-secondary);">&#9654; <strong style="color:var(--text-primary);">Backend:</strong> Python + FastAPI</li>
              <li style="padding:0.3rem 0;color:var(--text-secondary);">&#9654; <strong style="color:var(--text-primary);">Web:</strong> <code style="font-family:var(--font-code);font-size:0.85em;color:#e9967a;">static/</code></li>
              <li style="padding:0.3rem 0;color:var(--text-secondary);">&#9654; <strong style="color:var(--text-primary);">CLI:</strong> <code style="font-family:var(--font-code);font-size:0.85em;color:#e9967a;">cli/</code></li>
              <li style="padding:0.3rem 0;color:var(--text-secondary);">&#9654; <strong style="color:var(--text-primary);">Notebook:</strong> Jupyter</li>
              <li style="padding:0.3rem 0;color:var(--text-secondary);">&#9654; <strong style="color:var(--text-primary);">LLM:</strong> DeepSeek &rarr; Ollama fallback</li>
            </ul>
          </div>
        </div>
        <div class="frag">
          <div class="s-card accent">
            <h4>Danas dodajemo</h4>
            <p><code style="font-family:var(--font-code);color:#e9967a;">tools/</code> folder, JSON Schema alata, <code style="font-family:var(--font-code);color:#e9967a;">run_tool_loop()</code>, tool trace u UI i CLI.</p>
          </div>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 15: LIMIT ==================== -->
  <div class="slide" data-title="Šta chatbot ne može">
    <div class="slide-inner">
      <div class="frag"><h2>&#10060; Šta čisti chatbot još ne može</h2></div>
      <div class="grid-2">
        <div class="s-card err frag"><h4>Vanjski podaci</h4><p>Ne zna današnje vrijeme, stanje baze, API odgovor.</p></div>
        <div class="s-card err frag"><h4>Precizna matematika</h4><p>LLM je pričalica, ne kalkulator.</p></div>
        <div class="s-card err frag"><h4>Ažurne činjenice</h4><p>Halucinira uvjerljive ali netačne podatke.</p></div>
        <div class="s-card err frag"><h4>Destruktivne akcije</h4><p>Brisanje, slanje emaila &mdash; treba čovjek u petlji.</p></div>
      </div>
      <div class="frag">
        <div class="s-card accent" style="margin-top:1rem;">
          <p style="margin:0;"><strong>Rješenje danas:</strong> AI <em>odlučuje</em> koji alat pozvati &mdash; <strong>mi</strong> izvršavamo kod i vraćamo rezultat.</p>
        </div>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 16: FUNCTION CALLING ==================== -->
  <div class="slide" data-title="Function calling">
    <div class="slide-inner">
      <div class="frag"><h2>&#9881;&#65039; Poglavlje 4 &mdash; Function calling</h2></div>
      <div class="ascii-flow frag">Korisnik → LLM (+ TOOLS schema)
              ↓
         tool_call?  →  DA: Python izvršava funkciju (HTTP, JSON, DB…)
              ↓              ↓
         NE: tekst      rezultat → nazad LLM-u → finalni odgovor</div>
      <div class="frag">
        <ul class="check-list">
          <li>AI <strong>ne izvršava</strong> kod &mdash; samo vraća ime alata + argumente</li>
          <li>Alati definisani JSON Schema (<code style="font-family:var(--font-code);color:#e9967a;">name</code>, <code style="font-family:var(--font-code);color:#e9967a;">description</code>, <code style="font-family:var(--font-code);color:#e9967a;">parameters</code>)</li>
          <li><strong>Human-in-the-loop</strong> za opasne operacije</li>
        </ul>
      </div>
    </div>
  </div>

  <!-- ==================== SLIDE 17: DVA PROJEKTA ==================== -->
  <div class="slide" data-title="Dva projekta danas">
    <div class="slide-inner">
      <div class="frag"><h2>&#128640; Dva projekta &mdash; isti pattern, različit izvor</h2></div>
      <table class="compare-table frag">
        <thead><tr><th>Aspekt</th><th>mini-adresar :8019</th><th>dan4-prognoza :8004</th></tr></thead>
        <tbody>
          <tr><td><strong>Vanjski izvor</strong></td><td>Sim-API (lokalni JSON)</td><td>Open-Meteo (pravi HTTP)</td></tr>
          <tr><td><strong>Chat</strong></td><td>Stateless <code>/api/ask</code></td><td>Historija + function calling</td></tr>
          <tr><td><strong>Alati</strong></td><td><code>lookup_person</code>, <code>list_people</code></td><td><code>get_weather_forecast</code></td></tr>
          <tr><td><strong>Fokus</strong></td><td>Uvod bez interneta</td><td>Produkcijski pattern</td></tr>
        </tbody>
      </table>
      <div class="frag"><p style="margin-top:1rem;">Prvo <strong style="color:var(--color-accent2);">mini-adresar</strong>, zatim <strong style="color:var(--color-accent);">dan4-prognoza</strong> s pravim API-jem.</p></div>
    </div>
  </div>

  <!-- ==================== SLIDE 18: PLAN ==================== -->
  <div class="slide" data-title="Plan dana i pitanja">
    <div class="slide-title-bg"></div>
    <div class="slide-inner" style="text-align:center;">
      <div class="frag"><h2 style="font-size:2.5rem;">Plan Poglavlja 4</h2></div>
      <div class="frag">
        <div class="s-card" style="max-width:700px;margin:0 auto;text-align:left;">
          <p style="margin:0 0 0.5rem;"><span class="tag tag-green">9:00</span> Recap (ova prezentacija)</p>
          <p style="margin:0 0 0.5rem;"><span class="tag tag-blue">9:05</span> Demo prognoze s tool trace</p>
          <p style="margin:0 0 0.5rem;"><span class="tag tag-purple">9:15</span> Teorija function calling</p>
          <p style="margin:0 0 0.5rem;"><span class="tag tag-green">11:00</span> Praksa: mini-adresar + dan4-prognoza</p>
          <p style="margin:0;"><span class="tag tag-yellow">16:00</span> Diskusija + preview RAG (Poglavlje 5)</p>
        </div>
      </div>
      <div class="frag" style="margin-top:2rem;"><h1 style="font-size:2.5rem;">Pitanja prije dema?</h1></div>
      <div class="frag" style="margin-top:1.5rem;">
        <p class="small">Dokumentacija: <code style="font-family:var(--font-code);color:#e9967a;">docs/dan4.html</code> &middot; Pripremio: doc. dr. Erkan Islamović</p>
      </div>
    </div>
  </div>
'''

def main():
    path = Path(__file__).resolve().parents[1] / "docs" / "prezentacija-dan4-uvod.html"
    text = path.read_text(encoding="utf-8")
    start = text.index('<div class="deck" id="deck">')
    end = text.index("</div><!-- /deck -->")
    deck_open = '<div class="deck" id="deck">\n\n'
    new_text = text[:start] + deck_open + SLIDES + "\n" + text[end:]
    path.write_text(new_text, encoding="utf-8")
    print(f"Updated {path} ({new_text.count('class=\"slide\"')} slides)")


if __name__ == "__main__":
    main()
