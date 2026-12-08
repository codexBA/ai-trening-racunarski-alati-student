# Python i Ollama — kratko uputstvo

Kratki vodič za pripremu rada: Python, virtualno okruženje (`venv`) i lokalni Ollama server. Komande su za **Windows PowerShell**.

## Python

Provjera da je Python na PATH-u:

```powershell
python --version
```

Ako komanda ne radi, preuzmite Python 3.11 ili noviji sa [python.org/downloads](https://www.python.org/downloads/) i pri instalaciji uključite **Add python.exe to PATH**.

## Virtualno okruženje (venv)

`venv` drži pakete jednog projekta odvojene od ostatka sistema. Kreirajte ga u folderu projekta.

**Kreiranje:**

```powershell
cd X:\Projects\racunarski-alati-python-ai
python -m venv venv
```

Nastaje folder `venv`. Njega ne commitujte.

**Aktivacija (PowerShell):**

```powershell
.\venv\Scripts\Activate.ps1
```

U promptu se pojavi `(venv)`. Ako PowerShell blokira skriptu:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\venv\Scripts\Activate.ps1
```

**Aktivacija (Command Prompt):**

```bat
venv\Scripts\activate.bat
```

**Deaktivacija** (u istom terminalu, dok je `(venv)` uključen):

```powershell
deactivate
```

Nakon toga prompt više nema `(venv)`. Okruženje ostaje na disku; sljedeći put ga samo ponovo aktivirajte.

**Paketi** (dok je venv aktivan):

```powershell
python -m pip install --upgrade pip
pip install -r requirements.txt
```

## Ollama

Ollama pokreće jezičke modele lokalno, na vašem računaru.

1. Preuzmite installer sa [ollama.com/download](https://ollama.com/download/windows).
2. Pokrenite `OllamaSetup.exe` i završite instalaciju. Ollama ostaje u system trayu.
3. Zatvorite i ponovo otvorite terminal, pa provjerite:

```powershell
ollama --version
```

4. Preuzmite model (prvi put traje duže; `llama3.2` je manji model za početak):

```powershell
ollama pull llama3.2
```

5. Probni razgovor u terminalu:

```powershell
ollama run llama3.2
```

Izađite sa `/bye`. Server sluša na `http://localhost:11434`. Lista preuzetih modela:

```powershell
ollama list
```
