"""
Poboljšana keyword pretraga — normalizirani bodovi i prag.

Proširenje dan6-rag:
  - bod je sada float 0.0–1.0 (postotak podudaranja riječi iz pitanja)
  - prag (threshold) filtrira slabe rezultate
  - svaki rezultat čuva izvor dokumenta
Ovaj modul služi za pronalaženje najrelevantnijih odlomaka teksta u odnosu na korisničko pitanje
korištenjem poređenja i prebrojavanja zajedničkih riječi (TF/IDF-like pristup u svojoj najosnovnijoj formi).
"""

import re

# Set riječi (stop words) koje su vrlo česte i ne nose specifično značenje.
# Ignorišemo ih kako ne bismo dodjeljivali bodove za poklapanja na veznicima i prijedlozima.
STOP_RIJECI = {
    "a", "i", "u", "na", "je", "su", "za", "od", "do", "se", "da", "ne",
    "li", "šta", "sta", "koji", "koja", "koje", "kako", "gdje", "gde",
    "the", "is", "in", "to", "of", "and", "or",
}


def ocisti_rijeci(tekst: str) -> set[str]:
    """
    Pretvara tekst u skup (set) unikatnih smislenih riječi.
    Sva slova se pretvaraju u mala, a brojevi i interpunkcija se uklanjaju.
    
    Args:
        tekst: Bilo koji string (npr. korisničko pitanje ili odlomak teksta).
        
    Returns:
        Set stringova koji predstavlja "čiste" riječi iz teksta. 
        Korištenje seta automatski uklanja duplikate.
    """
    # re.findall pronalazi sve sekvence slova (uključujući naša slova sa kvačicama).
    # .lower() osigurava da pretraga nije osjetljiva na velika i mala slova (case-insensitive).
    # Crtica se uklanja da Wi-Fi i slicne rijeci ostanu jedan token (wifi).
    rijeci = re.findall(r"[a-zA-ZčćžšđČĆŽŠĐ]+", tekst.lower().replace("-", ""))
    
    # Zadržavamo samo one riječi koje:
    # 1. Nisu u listi stop-riječi
    # 2. Imaju više od 2 karaktera (kako bismo izbjegli greške sa ostalim kratkim prijedlozima)
    return {r for r in rijeci if r not in STOP_RIJECI and len(r) > 2}


def izracunaj_bod(pitanje: str, odlomak: str) -> float:
    """
    Računa normaliziranu ocjenu (bod) sličnosti između korisničkog pitanja i jednog odlomka.
    Normalizirani bod: udio riječi iz pitanja pronađen u odlomku (0.0–1.0).
    
    Args:
        pitanje: Korisnikov upit.
        odlomak: Jedan chunk teksta iz naše baze podataka.
        
    Returns:
        Broj s pomičnim zarezom (float) od 0.0 do 1.0 koji predstavlja postotak
        riječi iz pitanja koje se pojavljuju i u odlomku.
    """
    p_rijeci = ocisti_rijeci(pitanje)
    
    # Zaštita od dijeljenja sa nulom ukoliko se pitanje sastojalo samo od stop riječi
    if not p_rijeci:
        return 0.0
        
    o_rijeci = ocisti_rijeci(odlomak)
    
    # Znak '&' između dva Python seta (skupa) računa njihov presjek (intersection),
    # odnosno vraća samo one riječi koje se nalaze u oba seta.
    # Dijeljenjem dužine presjeka s dužinom pitanja dobijamo udio (postotak) pronađenih riječi.
    return len(p_rijeci & o_rijeci) / len(p_rijeci)


def pronadi_relevantne(
    pitanje: str,
    dijelovi: list[dict],
    top_k: int = 3,
    prag: float = 0.0,
) -> list[dict]:
    """
    Pretražuje sve odlomke dokumenta i vraća 'top_k' najrelevantnijih
    za zadano pitanje, filtrirajući sve koji su ispod definiranog 'praga'.
    Ovo je napredniji 'R' (Retrieval) korak u RAG arhitekturi.

    Svaki element povratne liste je rječnik: {"tekst": str, "izvor": str, "bod": float}
    
    Args:
        pitanje: Upit koji je postavio korisnik.
        dijelovi: Lista svih odlomaka (chunkova) teksta.
        top_k: Maksimalan broj najrelevantnijih odlomaka koje želimo vratiti (podrazumijeva 3).
        prag: Minimalni bod (0.0 - 1.0) koji odlomak mora imati da bi bio razmatran.
        
    Returns:
        Lista rječnika sortirana tako da su najrelevantniji odlomci na vrhu.
    """
    rezultati = []
    
    # Prolazimo kroz svaki odlomak i računamo mu ocjenu (bod) u odnosu na pitanje
    for dio in dijelovi:
        bod = izracunaj_bod(pitanje, dio["tekst"])
        
        # Odlomak se dodaje samo ako je njegova ocjena (bod) strogo veća od definiranog praga
        if bod > prag:
            rezultati.append({
                "tekst": dio["tekst"],
                "izvor": dio["izvor"],
                # Zaokružujemo na dvije decimale za ljepši prikaz korisniku
                "bod": round(bod, 2),
            })
            
    # Sortiramo rezultate silazno (od najvećeg broja bodova prema manjem).
    # Koristimo lambda funkciju kao ključ za sortiranje da naglasimo da sortiramo po polju "bod".
    rezultati.sort(key=lambda x: x["bod"], reverse=True)
    
    # Vraćamo samo prvih 'top_k' rezultata.
    return rezultati[:top_k]
