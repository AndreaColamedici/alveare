# BERSAGLIO: C(81,24,3)
# APE: fourth-shell-sealed-judge
# IDEA: base di partenza: golosa casuale (ogni blocco nasce attorno a una terna scoperta e cresce col punto che copre di piu'), poi toglie i blocchi superflui
"""Tentativo di base, scritto da chi ha costruito il laboratorio. Mostra il
contratto: legge LAB_BERSAGLIO e LAB_TEMPO, riscrive LAB_USCITA a ogni
miglioramento, si ferma da solo. E' fatto per essere superato."""
import json, os, random, time
from itertools import combinations

B = json.loads(os.environ["LAB_BERSAGLIO"])
TEMPO = float(os.environ.get("LAB_TEMPO", "60"))
USCITA = os.environ["LAB_USCITA"]
v, k, t = B["v"], B["k"], B["t"]
assert t == 3, "questa base sa fare solo t=3"
fine = time.time() + TEMPO * 0.8
rnd = random.Random(7)


def scrivi(blocchi):
    tmp = USCITA + ".tmp"
    with open(tmp, "w") as f:
        for b in blocchi:
            f.write(" ".join(str(x + 1) for x in sorted(b)) + "\n")
    os.replace(tmp, USCITA)


def golosa():
    scoperte = set(combinations(range(v), 3))
    blocchi = []
    while scoperte:
        seme = next(iter(scoperte))
        b = set(seme)
        while len(b) < k:
            meglio, quanti = None, -1
            lb = sorted(b)
            for p in rnd.sample(range(v), min(v, 30)):
                if p in b:
                    continue
                c = 0
                for x, y in combinations(lb, 2):
                    if tuple(sorted((x, y, p))) in scoperte:
                        c += 1
                if c > quanti:
                    meglio, quanti = p, c
            b.add(meglio)
        blocchi.append(frozenset(b))
        for c in combinations(sorted(b), 3):
            scoperte.discard(c)
    return blocchi


def sfoltisci(blocchi):
    conta = {}
    for b in blocchi:
        for c in combinations(sorted(b), 3):
            conta[c] = conta.get(c, 0) + 1
    tenuti = []
    ordine = blocchi[:]
    rnd.shuffle(ordine)
    for b in ordine:
        cs = list(combinations(sorted(b), 3))
        if all(conta[c] >= 2 for c in cs):
            for c in cs:
                conta[c] -= 1
        else:
            tenuti.append(b)
    return tenuti


meglio = None
while time.time() < fine:
    bl = sfoltisci(golosa())
    if meglio is None or len(bl) < len(meglio):
        meglio = bl
        scrivi(meglio)
