# Instrukcije za agenta

- README u korijenu drži pregled repozitorija, DeepSeek i tabelu foldera `projekti/` na bosanskom.
- Python, venv i pokretanje na Windowsu i Macu su u `docs/python-uputstvo.html`. Ollama na Windowsu i Macu je u `docs/ollama-uputstvo.html`.
- Folderi u `projekti/` imaju prefiks `1-`, `2-`, … od najjednostavnijeg do najkompleksnijeg. Ne mijenjaj redoslijed bez razloga.
- Ne širi README u puni kursni vodič; detalji ostaju u `projekti/` i u `docs/`.
- `uputstvo.html` u `projekti/` je studentsko uputstvo: šta aplikacija radi i komande za pokretanje (Python, a Docker samo ako projekat ima compose). Nije predavački scenario. Kod jednostavnijih vježbi ostaje kratko. Kod složenijih (`16-rag-pdf`, `17-rag-prosireni`, `18-rag-chroma`) ostaju koraci testiranja, rute, osvrt na ključne dijelove koda i šta student treba da vidi.
- `16-rag-pdf` čita jedan dokument: podrazumijevano `podaci/svakodnevni_zivot.txt`. PDF se učitava na `/upload` ili izmjenom putanje u `dokument.py`. `17-rag-prosireni` čita opšte `.txt` i `.pdf` fajlove iz `podaci/` i preskače fajlove čije ime počinje sa `bih_`. `18-rag-chroma` je isti tok kao 16, ali retrieval radi Chroma + embedding (`paraphrase-multilingual-MiniLM-L12-v2`), kolekcija `rag_chroma_18`, port 8008.
