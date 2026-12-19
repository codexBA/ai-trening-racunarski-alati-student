"""
Jednostavna keyword pretraga — bez embeddinga i vektorske baze.
Ovaj modul služi za pronalaženje najrelevantnijih odlomaka teksta u odnosu na korisničko pitanje
korištenjem jednostavnog poređenja i prebrojavanja zajedničkih riječi (TF/IDF-like pristup u svojoj najosnovnijoj formi).
"""

import re # Regularni izrazi za pretragu ključnih riječi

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


def izracunaj_bod(pitanje: str, odlomak: str) -> int:
    """
    Računa ocjenu (bod) sličnosti između korisničkog pitanja i jednog odlomka.
    
    Args:
        pitanje: Korisnikov upit.
        odlomak: Jedan chunk teksta iz naše baze podataka.
        
    Returns:
        Cijeli broj koji predstavlja broj riječi koje se istovremeno pojavljuju i u pitanju i u odlomku.
    """
    p_rijeci = ocisti_rijeci(pitanje)
    o_rijeci = ocisti_rijeci(odlomak)
    
    # Znak '&' između dva Python seta (skupa) računa njihov presjek (intersection),
    # odnosno vraća samo one riječi koje se nalaze u oba seta.
    # Dužina (len) tog presjeka je naš "bod" (score).
    return len(p_rijeci & o_rijeci)


def pronadi_relevantne(
    pitanje: str, dijelovi: list[str], top_k: int = 2
) -> list[dict]:
    """
    Pretražuje sve odlomke dokumenta i vraća 'top_k' najrelevantnijih
    za zadano pitanje, na osnovu broja zajedničkih riječi.
    Ovo je 'R' (Retrieval) korak u RAG arhitekturi.
    
    Args:
        pitanje: Upit koji je postavio korisnik.
        dijelovi: Lista svih odlomaka (chunkova) teksta.
        top_k: Maksimalan broj najrelevantnijih odlomaka koje želimo vratiti (podrazumijeva 2).
        
    Returns:
        Lista rječnika (dictionary), gdje svaki sadrži sam 'tekst' odlomka i njegov 'bod'.
        Lista je sortirana tako da su najrelevantniji odlomci na vrhu.
    """
    rezultati = []
    
    # Prolazimo kroz svaki odlomak i računamo mu ocjenu (bod) u odnosu na pitanje
    for odlomak in dijelovi:
        bod = izracunaj_bod(pitanje, odlomak)
        # Ako odlomak dijeli barem jednu riječ s pitanjem, dodajemo ga kao potencijalni rezultat
        if bod > 0:
            rezultati.append({"tekst": odlomak, "bod": bod})
            
    # Sortiramo rezultate silazno (od najvećeg broja bodova prema manjem).
    # Koristimo lambda funkciju kao ključ za sortiranje da naglasimo da sortiramo po polju "bod".
    rezultati.sort(key=lambda x: x["bod"], reverse=True)
    
    # Vraćamo samo prvih 'top_k' rezultata.
    return rezultati[:top_k]
