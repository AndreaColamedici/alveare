# -*- coding: utf-8 -*-
"""verifica.py -- giudice del rapporto fra distanza massima e minima.

Dati n punti distinti del piano, sia rho il rapporto fra la distanza piu'
grande e la piu' piccola fra due di essi. Si cerca la disposizione che rende
rho minimo. Il punteggio e' rho arrotondato PER ECCESSO alla nona cifra
decimale: meno e' meglio.

Formato della soluzione: n righe, due numeri decimali per riga (x e y)
separati da spazio o virgola, ciascuno fra 0 e 1 compresi, con al massimo 9
cifre dopo la virgola. Niente notazione esponenziale. Le righe vuote e quelle
che cominciano con '#' si ignorano.

Il giudice non usa numeri in virgola mobile: ogni coordinata diventa un intero
(multiplo di un miliardesimo), le distanze al quadrato sono interi esatti, e
l'arrotondamento per eccesso di rho si fa con la radice intera. Non c'e'
tolleranza da discutere.

Sotto sigillo. Ape nata fuori dal container, 29 novembre 2026.
Uso: python verifica.py bersaglio.json soluzione.txt
"""
import json
import re
import sys
from math import isqrt

SCALA = 10 ** 9
NUMERO = re.compile(r"^(\d+)(?:\.(\d{0,9}))?$")


def intero(s):
    m = NUMERO.match(s)
    if not m:
        return None
    v = int(m.group(1)) * SCALA + int(((m.group(2) or "") + "000000000")[:9])
    return v if 0 <= v <= SCALA else None


def verifica(bersaglio, testo):
    n = int(bersaglio["n"])
    punti = []
    for i, riga in enumerate(testo.splitlines(), 1):
        riga = riga.strip()
        if not riga or riga.startswith("#"):
            continue
        parti = riga.replace(",", " ").split()
        if len(parti) != 2:
            return {"valido": False, "punteggio": None, "dettaglio": "riga %d: servono due numeri" % i}
        x, y = intero(parti[0]), intero(parti[1])
        if x is None or y is None:
            return {"valido": False, "punteggio": None,
                    "dettaglio": "riga %d: ogni coordinata e' un decimale fra 0 e 1 con al massimo 9 cifre dopo la virgola, senza esponente" % i}
        punti.append((x, y))
        if len(punti) > n:
            break
    if len(punti) != n:
        return {"valido": False, "punteggio": None, "dettaglio": "servono %d punti, ne ho letti %s" % (n, len(punti) if len(punti) <= n else "di piu'")}
    if len(set(punti)) != n:
        return {"valido": False, "punteggio": None, "dettaglio": "due punti coincidono"}
    mn = mx = None
    for i in range(n):
        xi, yi = punti[i]
        for j in range(i + 1, n):
            d = (xi - punti[j][0]) ** 2 + (yi - punti[j][1]) ** 2
            if mn is None or d < mn:
                mn = d
            if mx is None or d > mx:
                mx = d
    # il piu' piccolo intero m con (m / 1e9)^2 >= mx / mn
    obiettivo = mx * SCALA * SCALA
    m = isqrt(obiettivo // mn)
    while m * m * mn < obiettivo:
        m += 1
    return {"valido": True, "punteggio": m / SCALA,
            "dettaglio": "rho = %d.%09d (per eccesso), rho al quadrato = %.9f" % (m // SCALA, m % SCALA, mx / mn)}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        bers = json.load(f)
    with open(sys.argv[2], encoding="utf-8", errors="replace") as f:
        testo = f.read()
    print(json.dumps(verifica(bers, testo)))
