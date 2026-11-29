# BERSAGLIO: n=32
# APE: Carminio
# IDEA: invece di spinte casuali, minimax esplicito: fisso una soglia t e proietto i punti finche' ogni distanza sta in [1,t], poi abbasso t; alla fine lucido le coordinate intere a passi di 1e-9 sul punteggio esatto del giudice
"""n=32 non e' mai stato tentato. Due cose che il tentativo di base non fa:

1. OTTIMIZZAZIONE MINIMAX. Il rapporto rho = dmax/dmin non si abbassa bene a
   spintoni casuali, perche' quasi ogni mossa rompe una delle due estremita'.
   Qui si risolve il problema di fattibilita': dato t, esiste una figura con
   tutte le distanze in [1, t]? Si risponde per proiezione (tipo Gauss-Seidel
   rilassato): ogni coppia troppo corta si allontana, ogni coppia troppo lunga
   si avvicina, meta' spostamento per punto, diviso per il numero di vincoli
   attivi su quel punto. Se la figura converge, t e' fattibile e si riprova con
   t piu' piccolo; se no, si perturba o si riparte da un altro inizio.

2. PUNTEGGIO ESATTO. Il giudice lavora in interi su coordinate a 9 decimali.
   Qui il confronto fra candidati e' fatto con gli stessi interi (rho^2 come
   frazione mx/mn, confronto per prodotto incrociato, senza virgola mobile), e
   alla fine c'e' una lucidatura a passi di un miliardesimo sui punti che
   entrano nelle distanze estreme: e' li' che si vince l'ultima cifra.

Il file di uscita viene riscritto a ogni miglioramento, mai in posto.
"""
import json, math, os, time
import numpy as np

B = json.loads(os.environ["LAB_BERSAGLIO"])
TEMPO = float(os.environ.get("LAB_TEMPO", "60"))
USCITA = os.environ["LAB_USCITA"]
n = int(B["n"])
T0 = time.time()
FINE_RICERCA = T0 + TEMPO * 0.72
FINE_LUCIDO = T0 + TEMPO * 0.88

IU, JU = np.triu_indices(n, 1)
UNO = 10 ** 9

# ---------------------------------------------------------------- misure

def distanze(P):
    D = P[IU] - P[JU]
    return np.sqrt(D[:, 0] ** 2 + D[:, 1] ** 2)


def rho(P):
    d = distanze(P)
    m = d.min()
    return d.max() / m if m > 0 else 1e18


def quantizza(P, fase=(0.0, 0.0)):
    """Porta P nel quadrato unitario e arrotonda a interi di 1e-9."""
    x0, y0 = P[:, 0].min(), P[:, 1].min()
    lato = max(P[:, 0].max() - x0, P[:, 1].max() - y0)
    if lato <= 0:
        lato = 1.0
    Q = (P - np.array([x0, y0])) / lato
    I = np.rint(Q * UNO + np.array(fase)).astype(np.int64)
    return np.clip(I, 0, UNO)


def esatto(I):
    """rho^2 come frazione esatta (mx, mn) di interi. None se due punti coincidono."""
    dx = I[IU, 0] - I[JU, 0]
    dy = I[IU, 1] - I[JU, 1]
    sq = dx * dx + dy * dy          # <= 2e18, sta in int64
    mn = int(sq.min())
    if mn == 0:
        return None
    return (int(sq.max()), mn)


def meglio(a, b):
    """True se la frazione a e' strettamente minore di b (confronto esatto)."""
    if a is None:
        return False
    if b is None:
        return True
    return a[0] * b[1] < b[0] * a[1]


# ---------------------------------------------------------------- uscita

best_f = None          # frazione esatta migliore
best_I = None          # coordinate intere migliori


def salva(I, f):
    global best_f, best_I
    best_f, best_I = f, I.copy()
    righe = ["%d.%09d %d.%09d" % (x // UNO, x % UNO, y // UNO, y % UNO)
             for x, y in I]
    tmp = USCITA + ".tmp"
    with open(tmp, "w") as fh:
        fh.write("\n".join(righe) + "\n")
    os.replace(tmp, USCITA)


def offri(P):
    """Quantizza P con alcune fasi di griglia e salva se batte il migliore."""
    vinto = False
    for fase in ((0.0, 0.0), (0.5, 0.0), (0.0, 0.5), (0.5, 0.5)):
        I = quantizza(P, fase)
        f = esatto(I)
        if meglio(f, best_f):
            salva(I, f)
            vinto = True
    return vinto


# ---------------------------------------------------------------- inizi

def inizio_hex(k):
    R = int(math.sqrt(n)) + 4
    pts = [(a + b * 0.5, b * math.sqrt(3) / 2)
           for a in range(-R, R + 1) for b in range(-R, R + 1)]
    centri = [(0.0, 0.0), (0.5, 0.0), (0.5, math.sqrt(3) / 6),
              (0.25, math.sqrt(3) / 4), (0.5, math.sqrt(3) / 3),
              (0.0, math.sqrt(3) / 3), (0.75, math.sqrt(3) / 4)]
    cx, cy = centri[k % len(centri)]
    pts.sort(key=lambda p: (p[0] - cx) ** 2 + (p[1] - cy) ** 2)
    return np.array(pts[:n], dtype=float)


def inizio_caso(rng):
    """Punti a caso in un disco, riscalati perche' la distanza minima sia 1."""
    raggio = math.sqrt(n) * 0.62
    a = rng.random(n) * 2 * math.pi
    r = raggio * np.sqrt(rng.random(n))
    P = np.stack([r * np.cos(a), r * np.sin(a)], axis=1)
    d = distanze(P)
    if d.min() > 0:
        P /= d.min()
    return P


# ---------------------------------------------------------------- minimax

def proietta(P, t, giri, rng):
    """Spinge i punti finche' tutte le distanze stanno in [1, t]."""
    for g in range(giri):
        D = P[IU] - P[JU]
        d = np.sqrt(D[:, 0] ** 2 + D[:, 1] ** 2)
        d = np.maximum(d, 1e-12)
        corto = d < 1.0
        lungo = d > t
        att = corto | lungo
        if not att.any():
            return P, True
        s = np.zeros(d.shape[0])
        s[corto] = 1.0 - d[corto]
        s[lungo] = t - d[lungo]
        passo = (0.55 * s / d)[:, None] * D      # vettore, gia' normalizzato
        F = np.zeros_like(P)
        np.add.at(F, IU, passo)
        np.add.at(F, JU, -passo)
        cnt = np.zeros(n)
        np.add.at(cnt, IU[att], 1.0)
        np.add.at(cnt, JU[att], 1.0)
        F /= np.maximum(cnt, 1.0)[:, None]
        P = P + F
        if g % 64 == 63 and time.time() > FINE_RICERCA:
            break
    return P, False


def normalizza(P):
    d = distanze(P)
    m = d.min()
    return P / m if m > 0 else P


def discesa(P, rng):
    """Abbassa t finche' si riesce; perturba quando si blocca."""
    P = normalizza(P)
    t = rho(P)
    offri(P)
    fermi = 0
    salto = 0.004
    while time.time() < FINE_RICERCA:
        t_prova = t * (1.0 - salto)
        Q, ok = proietta(P.copy(), t_prova, 400, rng)
        Q = normalizza(Q)
        r = rho(Q)
        if r < t - 1e-12:
            P, t = Q, r
            offri(P)
            fermi = 0
            salto = min(salto * 1.3, 0.02)
        else:
            fermi += 1
            salto = max(salto * 0.5, 2e-7)
            if fermi >= 6:
                # scossa: sposta un punto che sta su una distanza estrema
                d = distanze(P)
                k = int(np.argmax(d)) if rng.random() < 0.5 else int(np.argmin(d))
                i = IU[k] if rng.random() < 0.5 else JU[k]
                P = P.copy()
                P[i] += rng.normal(0.0, 0.10, 2)
                P = normalizza(P)
                t = rho(P)
                fermi = 0
                salto = 0.004
    return P


# ---------------------------------------------------------------- lucidatura

MOSSE = [(1, 0), (-1, 0), (0, 1), (0, -1), (1, 1), (1, -1), (-1, 1), (-1, -1)]


def lucida(I):
    """Passi di un miliardesimo sui punti estremi, accettati solo se il
    punteggio esatto scende. Nessuna virgola mobile."""
    I = I.copy()
    f = esatto(I)
    migliorato = True
    while migliorato and time.time() < FINE_LUCIDO:
        migliorato = False
        dx = I[IU, 0] - I[JU, 0]
        dy = I[IU, 1] - I[JU, 1]
        sq = dx * dx + dy * dy
        mn, mx = int(sq.min()), int(sq.max())
        caldi = set()
        for k in np.flatnonzero((sq == mn) | (sq == mx)):
            caldi.add(int(IU[k])); caldi.add(int(JU[k]))
        for i in sorted(caldi):
            for ux, uy in MOSSE:
                for ampiezza in (1, 4, 16, 64):
                    nx = I[i, 0] + ux * ampiezza
                    ny = I[i, 1] + uy * ampiezza
                    if not (0 <= nx <= UNO and 0 <= ny <= UNO):
                        continue
                    vx, vy = I[i, 0], I[i, 1]
                    I[i, 0], I[i, 1] = nx, ny
                    g = esatto(I)
                    if meglio(g, f):
                        f = g
                        migliorato = True
                    else:
                        I[i, 0], I[i, 1] = vx, vy
            if time.time() > FINE_LUCIDO:
                break
    return I, f


# ---------------------------------------------------------------- corsa

rng = np.random.default_rng(20261129 + n)
k = 0
while time.time() < FINE_RICERCA:
    P = inizio_hex(k) if k < 7 else inizio_caso(rng)
    discesa(P, rng)
    k += 1

if best_I is not None:
    I, f = lucida(best_I)
    if meglio(f, best_f):
        salva(I, f)
