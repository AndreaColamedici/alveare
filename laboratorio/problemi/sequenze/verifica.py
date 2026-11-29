# -*- coding: utf-8 -*-
"""verifica.py -- giudice dei termini di una successione dell'OEIS.

Il tentativo scrive i termini a(offset), a(offset+1), ... come interi separati
da spazi, virgole o a capo (va bene anche una lista JSON). Il giudice li
confronta con i termini noti, quelli pubblicati sull'OEIS e copiati nel
bersaglio.

- Se anche un solo termine noto e' sbagliato, il tentativo e' respinto e il
  primo errore viene nominato: un programma che sbaglia il noto non ha titolo
  per dire l'ignoto.
- Se riproduce solo una parte dei termini noti, e' valido e il punteggio e'
  quanti ne ha riprodotti.
- Se li riproduce TUTTI e ne aggiunge altri, il punteggio e' il numero totale
  di termini, e quelli in piu' finiscono in "extra": sono CANDIDATI, non
  scoperte. Diventano confermati solo quando un secondo programma, scritto da
  un'altra ape con un altro metodo, da' gli stessi numeri (lo decide
  registra.py guardando gli esiti).

Il punteggio e' il numero di termini corretti: piu' e' meglio.

Sotto sigillo. Ape nata fuori dal container, 29 novembre 2026.
Uso: python verifica.py bersaglio.json soluzione.txt
"""
import json
import re
import sys

MAX_TERMINI = 100000


def verifica(bersaglio, testo):
    noti = [int(x) for x in bersaglio["termini"]]
    grezzi = re.findall(r"-?\d+", "\n".join(
        r for r in testo.splitlines() if not r.strip().startswith("#")))
    if not grezzi:
        return {"valido": False, "punteggio": None, "dettaglio": "nessun intero nella soluzione"}
    if len(grezzi) > MAX_TERMINI:
        return {"valido": False, "punteggio": None, "dettaglio": "piu' di %d termini" % MAX_TERMINI}
    dati = [int(x) for x in grezzi]
    off = int(bersaglio.get("offset", 0))
    for i, (a, b) in enumerate(zip(dati, noti)):
        if a != b:
            return {"valido": False, "punteggio": None,
                    "dettaglio": "a(%d) noto = %d, il tentativo dice %d" % (off + i, b, a)}
    if len(dati) <= len(noti):
        return {"valido": True, "punteggio": len(dati),
                "dettaglio": "riproduce %d termini noti su %d" % (len(dati), len(noti))}
    nuovi = dati[len(noti):]
    return {"valido": True, "punteggio": len(dati),
            "dettaglio": "riproduce tutti i %d termini noti e ne propone %d oltre: a(%d)..a(%d)"
                         % (len(noti), len(nuovi), off + len(noti), off + len(dati) - 1),
            "extra": {"nuovi": [str(x) for x in nuovi[:50]], "da": off + len(noti)}}


if __name__ == "__main__":
    with open(sys.argv[1], encoding="utf-8") as f:
        bers = json.load(f)
    with open(sys.argv[2], encoding="utf-8", errors="replace") as f:
        testo = f.read()
    print(json.dumps(verifica(bers, testo)))
