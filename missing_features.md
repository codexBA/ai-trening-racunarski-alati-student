# Moguće dopune

- Stara predavačka uputstva (teorija poglavlja, satnica, šetnja kroz kod) su zamijenjena studentskim `uputstvo.html`. Ako kurs opet treba tu teoriju, ide u zaseban dokument, ne nazad u studentsko uputstvo.
- Kratka `uputstvo.html` u većini projekata i dalje daju samo PowerShell naredbe. Mac naredbe su u `docs/python-uputstvo.html` i `docs/ollama-uputstvo.html`.
- Nema upute za izbor modela prema RAM-u (1b / 3b / 7b) niti za GPU, osim kratke napomene u `10-ollama`.
- Docker varijanta Ollame (`docker/ollama`) je sažeta u `docs/ollama-uputstvo.html`; detalji ostaju u `docker/README.md`.
- Windows Explorer bez prirodnog sortiranja može poređati `10-` prije `2-`. Prefiksi su `1-` … `18-`.
- `17-rag-prosireni` i `9-mini-detektiv` dijele port 8016.
- `15-chroma-pretraga` i dalje čita BiH fajlove.
- `16-rag-pdf`, `17-rag-prosireni` i `18-rag-chroma` čitaju PDF samo ako fajl već ima tekstualni sloj. Skenirani PDF bez OCR-a ostaje prazan. `16-rag-pdf` i `18-rag-chroma` imaju upload jednog PDF-a na `/upload`; `17-rag-prosireni` i dalje čita fajlove iz `podaci/`.
- `18-rag-chroma` nema stranicu koja na istom upitu prikaže keyword pogodak iz 16 i embedding pogodak iz Chroma.
