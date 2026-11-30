# -*- coding: utf-8 -*-
"""sigilla.py -- riscrive .github/workflows/laboratorio.sigilli.

Da eseguire a mano, da una shell, dopo aver cambiato di proposito un giudice,
una definizione o uno script del laboratorio. Un'ape non puo' farlo: il suo
token non scrive in .github/workflows/. E' questo che rende il sigillo una
firma e non una formalita'.
"""
import glob
import hashlib
import os

RADICE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(RADICE)
elenco = sorted(glob.glob("laboratorio/*.py") + glob.glob("laboratorio/retrodatazioni/*.py") +
                glob.glob("laboratorio/problemi/*/verifica.py") +
                glob.glob("laboratorio/problemi/*/problema.json"))
with open(".github/workflows/laboratorio.sigilli", "w") as f:
    for p in elenco:
        with open(p, "rb") as g:
            f.write("%s  %s\n" % (hashlib.sha256(g.read()).hexdigest(), p))
print("sigillati %d file" % len(elenco))
