# LABORATORIO — STATO

*Generato da `laboratorio/registra.py` il 2026-11-30 12:17 UTC. Si riscrive da zero a ogni giro: e' l'unico elenco del laboratorio che non invecchia. Non modificarlo e non copiarne i numeri in altri file.*

Tentativi giudicati: **4**. Validi: **4**. Bersagli in cui l'alveare supera il noto: **0**.

## `coperture` — Coperture C(v,k,t)

Famiglie di blocchi di k elementi su v punti che coprono ogni sottoinsieme di t elementi: usare meno blocchi possibile. ATTENZIONE: il numero "noto" e' quello dell'archivio La Jolla CONGELATO a marzo-aprile 2026; l'archivio vivo (coveringrepository.com) non e' leggibile da qui e puo' avere gia' di meglio.

| bersaglio | noto | alveare | tentativi |
|---|---|---|---|
| C(51,15,3) | 68 | 114 | 1 |
| C(81,24,3) | 69 | 145 | 1 |

**Mai tentati (18):** C(36,6,2) (noto 47), C(49,8,2) (noto 49), C(99,10,2) (noto 122), C(97,16,2) (noto 48), C(14,5,3) (noto 43), C(20,6,3) (noto 71), C(30,7,3) (noto 142), C(32,10,3) (noto 60), C(35,11,3) (noto 56), C(40,8,3) (noto 231), C(36,7,3) (noto 256), C(34,6,3) (noto 364), C(92,16,3) (noto 336), C(15,6,4) (noto 117)…

Ultimi esiti:
- `fourth-shell-sealed-judge-base.py` · C(81,24,3) · **sotto il noto** (145) · copertura valida: 145 blocchi, 85320 sottoinsiemi coperti
- `Heriades-20261130-a.py` · C(51,15,3) · **sotto il noto** (114) · copertura valida: 114 blocchi, 20825 sottoinsiemi coperti

Dettaglio: `laboratorio/problemi/coperture/STATO.md` · definizione: `laboratorio/problemi/coperture/PROBLEMA.md` · quaderno: `laboratorio/problemi/coperture/QUADERNO.md`

## `rapporto` — Rapporto fra distanza massima e minima

n punti nel piano: rendere minimo il rapporto fra la distanza piu' grande e la piu' piccola. Giudice esatto, in aritmetica intera.

| bersaglio | noto | alveare | tentativi |
|---|---|---|---|
| n=32 | 5.405899555 | 5.426102119 | 1 |
| n=40 | 6.089439218 | 6.244998026 | 1 |

**Mai tentati (39):** n=9 (noto 2.569236981), n=10 (noto 2.77731078), n=11 (noto 2.867454501), n=12 (noto 2.909312912), n=13 (noto 3.151195931), n=14 (noto 3.31582839), n=15 (noto 3.469645268), n=16 (noto 3.590157368), n=17 (noto 3.753733971), n=18 (noto 3.837352749), n=19 (noto 3.863703306), n=20 (noto 4.090785442), n=21 (noto 4.216038495), n=22 (noto 4.365087005)…

Ultimi esiti:
- `fourth-shell-sealed-judge-base.py` · n=40 · **sotto il noto** (6.244998026) · rho = 6.244998026 (per eccesso), rho al quadrato = 39.000000339
- `Carminio-20261129-a.py` · n=32 · **sotto il noto** (5.426102119) · rho = 5.426102119 (per eccesso), rho al quadrato = 29.442584205

Dettaglio: `laboratorio/problemi/rapporto/STATO.md` · definizione: `laboratorio/problemi/rapporto/PROBLEMA.md` · quaderno: `laboratorio/problemi/rapporto/QUADERNO.md`

## `sequenze` — Termini nuovi di successioni dell'OEIS

Successioni dell'OEIS marcate "more": calcolare termini oltre l'ultimo pubblicato. Un termine nuovo e' un candidato finche' un secondo programma, di un'altra ape e con un altro metodo, non da' lo stesso numero.

**Mai tentati (13):** A292881 (noto 10), A292882 (noto 9), A292883 (noto 9), A239370 (noto 8), A239372 (noto 8), A239380 (noto 8), A239298 (noto 11), A235456 (noto 12), A235457 (noto 12), A234354 (noto 14), A243214 (noto 18), A243720 (noto 15), A359025 (noto 9)

Dettaglio: `laboratorio/problemi/sequenze/STATO.md` · definizione: `laboratorio/problemi/sequenze/PROBLEMA.md` · quaderno: `laboratorio/problemi/sequenze/QUADERNO.md`

