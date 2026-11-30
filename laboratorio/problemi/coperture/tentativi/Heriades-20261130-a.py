# BERSAGLIO: C(51,15,3)
# APE: Heriades
# IDEA: prima una copertura valida subito con greedy incrementale (cosi' il bersaglio ha un numero da battere),
#       poi ricerca locale guidata: tolgo un blocco e faccio ricottura su mosse che inseriscono un punto
#       mancante di una tripla scoperta, con conteggi di copertura aggiornati in modo incrementale.

import os
import sys
import json
import time
import math
import random
import itertools

import numpy as np

START = time.time()

BERS = json.loads(os.environ.get("LAB_BERSAGLIO", '{"v": 51, "k": 15, "t": 3}'))
v = int(BERS["v"])
k = int(BERS["k"])
t = int(BERS["t"])
TEMPO = float(os.environ.get("LAB_TEMPO", "600"))
USCITA = os.environ.get("LAB_USCITA", "uscita.txt")

MARGINE = max(10.0, 0.08 * TEMPO)
DEADLINE = START + TEMPO - MARGINE

seme = int(START * 1000) & 0xFFFFFF
rng = random.Random(1009 ^ seme)
nprng = np.random.default_rng(7919 ^ seme)


def scrivi(blocchi):
    """Scrive la copertura: un blocco per riga, punti 1..v. Atomico."""
    tmp = USCITA + ".tmp"
    with open(tmp, "w") as f:
        for riga in blocchi:
            f.write(" ".join(str(int(x) + 1) for x in sorted(int(y) for y in riga)) + "\n")
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, USCITA)


# ---------------------------------------------------------------- fallback generico (t diverso da 3)
if t != 3:
    scoperte = set(itertools.combinations(range(v), t))
    blocchi = []
    while scoperte and time.time() < DEADLINE:
        semetr = next(iter(scoperte))
        S = list(semetr)
        while len(S) < k:
            migliore, guadagno = None, -1
            for q in range(v):
                if q in S:
                    continue
                g = 0
                for c in itertools.combinations(S, t - 1):
                    if tuple(sorted(c + (q,))) in scoperte:
                        g += 1
                if g > guadagno:
                    guadagno, migliore = g, q
            S.append(migliore)
        for c in itertools.combinations(sorted(S), t):
            scoperte.discard(c)
        blocchi.append(sorted(S))
        scrivi(blocchi)
    sys.exit(0)


# ---------------------------------------------------------------- strutture per t = 3
TRI = np.array(list(itertools.combinations(range(v), 3)), dtype=np.int32)
nt = TRI.shape[0]
IDX = np.zeros((v, v, v), dtype=np.int32)
ar = np.arange(nt, dtype=np.int32)
for (x, y, z) in itertools.permutations(range(3)):
    IDX[TRI[:, x], TRI[:, y], TRI[:, z]] = ar

P3 = np.array(list(itertools.combinations(range(k), 3)), dtype=np.int32)
P3A, P3B, P3C = P3[:, 0], P3[:, 1], P3[:, 2]

# per ogni posizione i del blocco: tutte le coppie di posizioni DIVERSE da i
PAIR_EX = []
for i in range(k):
    altre = [j for j in range(k) if j != i]
    pr = np.array(list(itertools.combinations(altre, 2)), dtype=np.int32)
    PAIR_EX.append((pr[:, 0].copy(), pr[:, 1].copy()))


def id_blocco(blk):
    return IDX[blk[P3A], blk[P3B], blk[P3C]]


def conta(B):
    c = np.zeros(nt, dtype=np.int32)
    for riga in B:
        c[id_blocco(riga)] += 1
    return c


# ---------------------------------------------------------------- 1. greedy: copertura valida subito
cnt = np.zeros(nt, dtype=np.int32)
blocchi = []
scoperte = nt
while scoperte > 0:
    pool = np.flatnonzero(cnt == 0)
    tr = TRI[int(pool[rng.randrange(pool.size)])]
    S = [int(tr[0]), int(tr[1]), int(tr[2])]
    while len(S) < k:
        Sa = np.array(S, dtype=np.int32)
        pr = np.array(list(itertools.combinations(range(len(S)), 2)), dtype=np.int32)
        XA = Sa[pr[:, 0]]
        XB = Sa[pr[:, 1]]
        dentro = set(S)
        cands = np.array([q for q in range(v) if q not in dentro], dtype=np.int32)
        ids = IDX[cands[:, None], XA[None, :], XB[None, :]]
        guadagni = (cnt[ids] == 0).sum(axis=1)
        massimo = int(guadagni.max())
        pari = np.flatnonzero(guadagni == massimo)
        S.append(int(cands[int(pari[rng.randrange(pari.size)])]))
    blk = np.array(sorted(S), dtype=np.int32)
    cnt[id_blocco(blk)] += 1
    blocchi.append(blk)
    scoperte = int((cnt == 0).sum())
    if time.time() > DEADLINE:
        break

if scoperte > 0:
    # il greedy non ha chiuso: non c'e' niente di valido da consegnare
    sys.exit(0)

migliore = np.array(blocchi, dtype=np.int32)
scrivi(migliore)


# ---------------------------------------------------------------- 2. ricerca locale a blocchi fissati
def ricottura(B, scadenza):
    """Prova a rendere valida la famiglia B (che parte scoperta). None se non ci riesce in tempo."""
    c = conta(B)
    unc = int((c == 0).sum())
    nb = B.shape[0]
    insiemi = [set(int(x) for x in B[j]) for j in range(nb)]
    unclist = np.flatnonzero(c == 0)
    it = 0
    temp = 0.30
    while unc > 0:
        it += 1
        if (it & 1023) == 0:
            if time.time() > scadenza:
                return None
            temp = 0.06 + 0.34 * (0.5 + 0.5 * math.cos(it / 25000.0))
        if (it & 63) == 0 or unclist.size == 0:
            unclist = np.flatnonzero(c == 0)
            if unclist.size == 0:
                break
        tr = TRI[int(unclist[rng.randrange(unclist.size)])]
        a0, a1, a2 = int(tr[0]), int(tr[1]), int(tr[2])
        if c[IDX[a0, a1, a2]] != 0:
            continue
        trset = (a0, a1, a2)
        # fra alcuni blocchi a caso prendo quello che gia' contiene piu' punti della tripla
        jmigl, ovmigl = -1, -1
        for _ in range(5):
            j = rng.randrange(nb)
            s = insiemi[j]
            ov = (a0 in s) + (a1 in s) + (a2 in s)
            if ov > ovmigl:
                ovmigl, jmigl = ov, j
                if ov == 2:
                    break
        j = jmigl
        s = insiemi[j]
        mancanti = [x for x in trset if x not in s]
        if not mancanti:
            continue
        q = mancanti[rng.randrange(len(mancanti))]
        blk = B[j]
        posvalide = [p for p in range(k) if int(blk[p]) not in trset]
        if not posvalide:
            continue
        pos = posvalide[rng.randrange(len(posvalide))]
        vecchio = int(blk[pos])
        ai, bi = PAIR_EX[pos]
        xs = blk[ai]
        ys = blk[bi]
        rem = IDX[vecchio, xs, ys]
        add = IDX[q, xs, ys]
        d = int(np.count_nonzero(c[rem] == 1)) - int(np.count_nonzero(c[add] == 0))
        if d <= 0 or rng.random() < math.exp(-d / temp):
            c[rem] -= 1
            c[add] += 1
            B[j, pos] = q
            s.discard(vecchio)
            s.add(q)
            unc += d
    return B if unc == 0 else None


while True:
    rimasto = DEADLINE - time.time()
    if rimasto < 6.0 or migliore.shape[0] <= 2:
        break
    c = conta(migliore)
    # tolgo il blocco che copre da solo il minor numero di triple
    punteggi = [int(np.count_nonzero(c[id_blocco(riga)] == 1)) for riga in migliore]
    ordine = list(np.argsort(np.array(punteggi)))
    fatto = False
    for scelta in ordine[:3]:
        rimasto = DEADLINE - time.time()
        if rimasto < 6.0:
            break
        resto = np.delete(migliore, int(scelta), axis=0).copy()
        scadenza = min(DEADLINE, time.time() + max(5.0, rimasto * 0.45))
        res = ricottura(resto, scadenza)
        if res is not None:
            migliore = res
            scrivi(migliore)
            fatto = True
            break
    if not fatto and DEADLINE - time.time() < 6.0:
        break

scrivi(migliore)
