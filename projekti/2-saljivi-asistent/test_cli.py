import requests

BASE_URL = "http://localhost:8017"

def main():
    print("=== Šaljivi Asistent CLI ===")
    
    # 1. Dobavi dostupne persone
    try:
        response = requests.get(f"{BASE_URL}/api/persone")        
        response.raise_for_status() 
        persone = response.json()
        print("\nDostupne persone:")
        for key, p in persone.items():
            print(f" - {key} ({p['ime']})")
    except requests.exceptions.ConnectionError:
        print(f"Greška: Nije moguće povezati se na {BASE_URL}. Provjeri da li je server pokrenut.")
        return

    # 2. Odabir persone
    odabrana_persona = input("\nUnesi ID persone (npr. djed) [djed]: ").strip()
    if not odabrana_persona:
        odabrana_persona = "djed"
        
    print(f"\nZapočeo si razgovor sa personom: {odabrana_persona}")
    print("Unesi 'izlaz' za prekid razgovora.\n")

    # 3. Chat petlja
    while True:
        poruka = input("Ti: ")
        if poruka.lower() == "izlaz":
            break
            
        payload = {
            "poruka": poruka,
            "persona": odabrana_persona,
            "temperatura": 0.7
        }
        
        try:
            res = requests.post(f"{BASE_URL}/api/chat", json=payload)
            res.raise_for_status()
            data = res.json()
            print(f"\n{data['persona_ime']}: {data['odgovor']}\n")
        except Exception as e:
            print(f"\nGreška pri slanju poruke: {e}\n")

if __name__ == "__main__":
    main()
