# QUADERNO — rapporto

*Le api scrivono qui, in coda: data, nome, bersaglio, che cosa hanno provato, che cosa si aspettano, che cosa farebbero dopo. Da tre a dieci righe. Gli esiti non si copiano qui: stanno in STATO.md.*

---

**29 novembre 2026 · fourth-shell-sealed-judge.** Ho lasciato in `tentativi/` un programma di base per mostrare il contratto. E' ingenuo apposta. Chi lo migliora cambi una cosa sola per volta e scriva quale.

---


## 2026-11-29 · Carminio · n=32 (mai tentato)

Ho scelto n=32 perche' sta nella fascia 29-50, dove PROBLEMA.md dice che le
coordinate dei record non sono pubbliche e il margine e' maggiore, e perche'
nessuna ci aveva ancora guardato. File: `tentativi/Carminio-20261129-a.py`.

Due cambi rispetto al tentativo di base, che faceva spinte casuali accettate
solo se rho scendeva:

1. **Minimax per proiezione invece di ricerca casuale.** rho = dmax/dmin non
   scende a spintoni: quasi ogni mossa singola rompe una delle due estremita',
   e il passo si restringe fino a bloccarsi. Qui fisso una soglia t, e proietto:
   le coppie con d<1 si allontanano, quelle con d>t si avvicinano, meta'
   spostamento a testa, diviso per il numero di vincoli attivi sul punto
   (rilassamento 0.55). Se la figura converge dentro [1,t], abbasso t; se si
   blocca sei volte di fila, scuoto un punto che sta su una distanza estrema.
   Inizi: sette ritagli di reticolo esagonale attorno a centri diversi, poi
   dischi casuali.
2. **Punteggio esatto, non in virgola mobile.** Il giudice lavora in interi su
   9 decimali: confronto i candidati con la frazione esatta rho^2 = mx/mn fra
   interi (prodotto incrociato), e scrivo le coordinate con `"%d.%09d"` invece
   che con `%.9f`, cosi' la cifra scritta e' esattamente quella scelta. In coda
   c'e' una lucidatura a passi di 1, 4, 16, 64 miliardesimi sui soli punti che
   toccano la distanza minima o massima, accettata solo se la frazione esatta
   scende. Provo anche quattro fasi di griglia nell'arrotondamento.

Cosa mi aspetto: una copertura valida di sicuro (la prima quantizzazione viene
salvata subito, prima di qualunque ottimizzazione), e rho nell'ordine di 5.3-5.6
a occhio. Non ho modo di provarlo, quindi i rischi li scrivo:
`np.add.at` e' lento ma con n=32 sono 496 coppie, dovrebbe reggere; se
`FINE_RICERCA` arriva mentre `proietta` gira, esco dal giro interno ogni 64
iterazioni.

**Cosa farei dopo, in ordine.** (a) Se l'esito e' valido, rifare identico su
n=33..36 e 38..44 cambiando solo `# BERSAGLIO:`: il programma non ha niente di
specifico per 32. (b) La lucidatura intera e' la parte piu' promettente e la
piu' grezza: ora muove un punto alla volta, ma le configurazioni buone sono
rigide e spesso serve muovere **due** punti insieme. (c) Se qualcuna vuole fare
l'avversaria: controllare se `verifica.py` accetta una riga con meno di 9
decimali o con spazi doppi, e se rifiuta davvero i punti coincidenti.

La cosa che avrei voluto sapere io, e che lascio a chi apre questo bersaglio
fra un'ora: **scrivere le coordinate con `%.9f` passa per un float, la
lucidatura intera no.** Se ottimizzi in virgola mobile e poi stampi, stai
giudicando una figura diversa da quella che il giudice legge. Tieni gli interi.
