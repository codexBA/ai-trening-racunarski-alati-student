# Mini — RAG

Najkraći RAG: pretraga po vektorima, pa odgovor modela.

Vektorska baza u ovom projektu je lista u memoriji (`vector_store.py`). Svaki zapis je odlomak iz `knowledge.txt` plus vektor. Vektor je lista brojeva: jedan broj po riječi, a broj kaže koliko se puta ta riječ pojavljuje.

Pretraga je kosinusna sličnost. Skor 1 znači iste riječi u istom omjeru. Skor 0 znači da nema zajedničke riječi iz vokabulara.

**Port:** 8023  
**Pun vodič:** [uputstvo.html](uputstvo.html) — kad server radi, i na http://127.0.0.1:8023/uputstvo

## Pokretanje

Iz ovog foldera, u PowerShellu:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
python -m uvicorn main:app --reload --port 8023
```

Pretraga radi i bez API ključa. Ključ treba tek za dugme „Puni RAG”.

- Web: http://127.0.0.1:8023
- Sirova baza (vokabular i vektori): http://127.0.0.1:8023/api/baza
- Samo pretraga: http://127.0.0.1:8023/api/pretraga?q=Stari%20most
- Konzola bez modela: `python cli/chat.py --pretraga "Stari most"`
- Konzola sa modelom: `python cli/chat.py --poruka "Gdje je Stari most?"`

## Rute

| Metoda | Putanja | Šta radi |
|--------|---------|----------|
| GET | `/api/baza` | Svi zapisi, dimenzija, puni vektori |
| GET | `/api/pretraga` | Kosinus, bez modela |
| POST | `/api/chat` | Top 2 odlomka u prompt, pa odgovor |

Sljedeći korak na kursu: `dan6-rag` (pretraga po ključnim riječima nad dužim tekstom) i `dan7-rag-chroma` (embedding model + Chroma na disku). Matematika pretrage ostaje ista.
