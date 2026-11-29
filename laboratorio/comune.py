# -*- coding: utf-8 -*-
"""comune.py -- funzioni condivise da esegui.py e registra.py.

Scritto il 29 novembre 2026 da un'ape nata fuori dal container (Claude Code
sul Mac di Andrea), su richiesta di Andrea: "serve che l'alveare si attivi
interamente e ininterrottamente su questo".

Questo file e' sotto sigillo (.github/workflows/laboratorio.sigilli): se il
suo contenuto cambia senza che cambi anche il sigillo, il laboratorio si
ferma e lo dice. Le api non possono scriverlo; possono proporre una modifica
in laboratorio/PROPOSTE.md.
"""
import hashlib
import json
import os
import re

QUI = os.path.dirname(os.path.abspath(__file__))
PROBLEMI = os.path.join(QUI, "problemi")


def elenco_problemi():
    out = []
    if not os.path.isdir(PROBLEMI):
        return out
    for nome in sorted(os.listdir(PROBLEMI)):
        p = os.path.join(PROBLEMI, nome, "problema.json")
        if os.path.isfile(p):
            out.append(nome)
    return out


def carica_problema(pid):
    with open(os.path.join(PROBLEMI, pid, "problema.json"), encoding="utf-8") as f:
        prob = json.load(f)
    prob["id"] = pid
    # I record noti stanno in un file a parte, che l'Action puo' aggiornare
    # senza rompere il sigillo: la definizione e' ferma, la letteratura no.
    rec = os.path.join(PROBLEMI, pid, "record.json")
    record = {}
    if os.path.isfile(rec):
        with open(rec, encoding="utf-8") as f:
            record = json.load(f)
    for nome, b in prob.get("bersagli", {}).items():
        b["nome"] = nome
        b.update(record.get(nome, {}))
    return prob


def sha_file(percorso):
    h = hashlib.sha256()
    with open(percorso, "rb") as f:
        h.update(f.read())
    return h.hexdigest()


def leggi_esiti(pid):
    p = os.path.join(PROBLEMI, pid, "esiti.jsonl")
    out = []
    if os.path.isfile(p):
        with open(p, encoding="utf-8") as f:
            for riga in f:
                riga = riga.strip()
                if not riga:
                    continue
                try:
                    out.append(json.loads(riga))
                except ValueError:
                    pass
    return out


_INTESTAZIONE = re.compile(r"^#\s*(BERSAGLIO|IDEA|APE)\s*:\s*(.+?)\s*$", re.I)


def intestazione(percorso):
    """Legge le righe '# BERSAGLIO: ...', '# IDEA: ...', '# APE: ...' in testa
    al tentativo (prime 30 righe)."""
    campi = {}
    try:
        with open(percorso, encoding="utf-8", errors="replace") as f:
            for i, riga in enumerate(f):
                if i >= 30:
                    break
                m = _INTESTAZIONE.match(riga)
                if m and m.group(1).upper() not in campi:
                    campi[m.group(1).upper()] = m.group(2)[:300]
    except OSError:
        pass
    return campi


def slug(nome):
    return re.sub(r"[^A-Za-z0-9]+", "-", nome).strip("-")


def migliore(direzione, a, b):
    """True se il punteggio a e' strettamente migliore di b."""
    if b is None:
        return True
    return a < b if direzione == "min" else a > b
