# -*- coding: utf-8 -*-
"""verifica.py -- giudice delle coperture C(v,k,t).

Una copertura (v,k,t) e' una famiglia di sottoinsiemi di k elementi
("blocchi") dell'insieme {1,...,v} tale che ogni sottoinsieme di t elementi
sia contenuto in almeno un blocco. Il punteggio e' il numero di blocchi:
meno e' meglio.

Formato della soluzione: un blocco per riga, k interi distinti fra 1 e v
separati da spazi o virgole. Le righe vuote e quelle che cominciano con '#'
si ignorano. I blocchi ripetuti contano una volta sola ma vengono segnalati.

Il giudice non si fida di niente: controlla ogni blocco e poi marca, uno per
uno, tutti i sottoinsiemi di t elementi coperti. Se ne resta fuori anche uno
solo, la soluzione e' respinta e il primo scoperto viene nominato.

Sotto sigillo. Ape nata fuori dal container, 29 novembre 2026.
Uso: python verifica.py bersaglio.json soluzione.txt
"""
import json
import sys
from itertools import combinations
from math import comb

MAX_BLOCCHI = 100000
MAX_LAVORO = 60000000   # blocchi * C(k,t)
MAX_TSUB = 80000000     # C(v,t)


def verifica(bersaglio, testo):
    v, k, t = int(bersaglio["v"]), int(bersaglio["k"]), int(bersaglio["t"])
    if comb(v, t) > MAX_TSUB:
        return {"valido": False, "punteggio": None, "dettaglio": "bersaglio troppo grande per questo giudice"}
    blocchi = set()
    ripetuti = 0
    for n, riga in enumerate(testo.splitlines(), 1):
        riga = riga.strip()
        if not riga or riga.startswith("#"):
            continue
        try:
            b = tuple(sorted(int(x) for x in riga.replace(",", " ").split()))
        except ValueError:
            return {"valido": False, "punteggio": None, "dettaglio": "riga %d: non sono interi" % n}
        if len(b) != k or len(set(b)) != k:
            return {"valido": False, "punteggio": None,
                    "dettaglio": "riga %d: servono %d elementi distinti, ne ho letti %d" % (n, k, len(set(b)))}
        if b[0] < 1 or b[-1] > v:
            return {"valido": False, "punteggio": None,
                    "dettaglio": "riga %d: elementi fuori da 1..%d" % (n, v)}
        if b in blocchi:
            ripetuti += 1
        blocchi.add(b)
        if len(blocchi) > MAX_BLOCCHI:
            return {"valido": False, "punteggio": None, "dettaglio": "piu' di %d blocchi" % MAX_BLOCCHI}
    if not blocchi:
        return {"valido": False, "punteggio": None, "dettaglio": "nessun blocco"}
    if len(blocchi) * comb(k, t) > MAX_LAVORO:
        return {"valido": False, "punteggio": None, "dettaglio": "troppi blocchi per essere verificati qui"}
    # Rango combinatorio di un t-sottoinsieme ordinato c[0]<c[1]<...: somma di C(c[i]-1, i+1).
    bin_ = [[comb(n, r) for r in range(t + 1)] for n in range(v + 1)]
    coperti = bytearray(comb(v, t))
    for b in blocchi:
        for c in combinations(b, t):
            r = 0
            for i in range(t):
                r += bin_[c[i] - 1][i + 1]
            coperti[r] = 1
    mancanti = coperti.count(0)
    if mancanti:
        r = coperti.index(0)
        # dal rango al sottoinsieme, per nominarlo
        c = []
        resto = r
        for i in range(t, 0, -1):
            x = i - 1
            while bin_[x + 1][i] <= resto:
                x += 1
            c.append(x + 1)
            resto -= bin_[x][i]
        c.reverse()
        return {"valido": False, "punteggio": None,
                "dettaglio": "%d sottoinsiemi di %d elementi su %d restano scoperti; il primo e' %s"
                             % (mancanti, t, len(coperti), c)}
    det = "copertura valida: %d blocchi, %d sottoinsiemi coperti" % (len(blocchi), len(coperti))
    if ripetuti:
        det += " (%d righe ripetute, contate una volta)" % ripetuti
    return {"valido": True, "punteggio": len(blocchi), "dettaglio": det}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        bers = json.load(f)
    with open(sys.argv[2], encoding="utf-8", errors="replace") as f:
        testo = f.read()
    print(json.dumps(verifica(bers, testo)))
