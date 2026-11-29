# BERSAGLIO: n=40
# APE: fourth-shell-sealed-judge
# IDEA: base di partenza, niente di furbo: reticolo esagonale ritagliato attorno a un centro, poi piccole spinte casuali accettate solo se rho scende
"""Tentativo di base, scritto da chi ha costruito il laboratorio perche' la
prima ape non partisse dal foglio bianco. Mostra il contratto per intero:
legge LAB_BERSAGLIO e LAB_TEMPO, riscrive LAB_USCITA ogni volta che migliora,
si ferma da solo prima dello scadere. E' fatto per essere superato."""
import json, math, os, random, time

B = json.loads(os.environ["LAB_BERSAGLIO"])
TEMPO = float(os.environ.get("LAB_TEMPO", "60"))
USCITA = os.environ["LAB_USCITA"]
n = B["n"]
fine = time.time() + TEMPO * 0.85


def rho2(P):
    mn, mx = 1e18, 0.0
    for i in range(len(P)):
        xi, yi = P[i]
        for j in range(i + 1, len(P)):
            d = (xi - P[j][0]) ** 2 + (yi - P[j][1]) ** 2
            if d < mn: mn = d
            if d > mx: mx = d
    return mx / mn


def scrivi(P):
    # porta i punti dentro [0,1]^2 e li arrotonda a 9 decimali, come vuole il giudice
    xs = [p[0] for p in P]; ys = [p[1] for p in P]
    lato = max(max(xs) - min(xs), max(ys) - min(ys))
    righe = ["%.9f %.9f" % ((x - min(xs)) / lato, (y - min(ys)) / lato) for x, y in P]
    tmp = USCITA + ".tmp"
    with open(tmp, "w") as f:
        f.write("\n".join(righe) + "\n")
    os.replace(tmp, USCITA)


# reticolo esagonale: gli n punti piu' vicini a un centro, scelto fra alcuni candidati
migliore, mv = None, 1e18
for cx, cy in [(0, 0), (0.5, 0), (0.5, math.sqrt(3) / 6), (0.25, math.sqrt(3) / 4)]:
    pts = []
    for a in range(-12, 13):
        for b in range(-12, 13):
            pts.append((a + b * 0.5, b * math.sqrt(3) / 2))
    pts.sort(key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
    P = pts[:n]
    v = rho2(P)
    if v < mv:
        migliore, mv = P, v
P = [list(p) for p in migliore]
scrivi(P)
passo = 0.05
rnd = random.Random(1)
while time.time() < fine:
    i = rnd.randrange(n)
    vecchio = P[i][:]
    P[i][0] += rnd.gauss(0, passo); P[i][1] += rnd.gauss(0, passo)
    v = rho2(P)
    if v < mv:
        mv = v
        scrivi(P)
    else:
        P[i] = vecchio
        passo = max(passo * 0.999, 1e-5)
