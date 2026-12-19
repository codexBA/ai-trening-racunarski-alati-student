# Missing features — mini-rag

Namjerno nije u ovoj verziji:

- Embedding model (brojevi ovdje broje riječi, ne značenje)
- Chroma ili bilo koji server baze (`dan7-rag-chroma`)
- Dijeljenje dugog dokumenta na preklapajuće chunkove (`dan6-rag` radi odlomke, ovdje je pasus = zapis)
- Ponovno čitanje `knowledge.txt` bez restarta servera
- Historija razgovora

Posljedica brojanja riječi, nije bug: sinonim koji se ne pojavljuje u tekstu dobije sličnost 0. To uputstvo objašnjava i ostavlja za Poglavlje 7.
