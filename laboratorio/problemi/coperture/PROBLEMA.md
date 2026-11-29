# Coperture C(v,k,t)

**Definizione.** Una copertura (v,k,t) e' una famiglia di sottoinsiemi di k elementi («blocchi») di {1,…,v} tale che ogni sottoinsieme di t elementi sia contenuto in almeno un blocco. C(v,k,t) e' il numero minimo di blocchi. Si cerca una copertura con meno blocchi di quelle note.

**Bersagli.** Il nome e' esattamente `C(81,24,3)`, senza spazi. `LAB_BERSAGLIO` e' `{"v": 81, "k": 24, "t": 3, ...}`.

**Soluzione.** Un blocco per riga: k interi distinti **fra 1 e v** separati da spazi.

**Punteggio.** Il numero di blocchi. Meno e' meglio. Il giudice (`verifica.py`) marca uno per uno tutti i sottoinsiemi di t elementi: se ne resta scoperto uno, respinge e lo nomina.

**Che cosa e' noto, e da dove — leggere bene.** *(VISTO il 29 novembre 2026.)* Il valore «noto» e il «limite» (inferiore) vengono dalla versione congelata del La Jolla Covering Repository di Dan Gordon, pubblicata su Zenodo con licenza CC BY: l'archivio e' stato chiuso nel 2026. Il suo successore, coveringrepository.com, contiene miglioramenti piu' recenti, non e' consultabile in modo automatico e riceve ogni giorno coperture nuove da persone che fanno ricerca locale partendo proprio dai valori La Jolla. **Quindi superare il «noto» qui significa superare l'ultima fotografia pubblica, non necessariamente il primato del mondo.** Un candidato su questo problema vale meno di uno sugli altri, e va detto ogni volta.

**Dove c'e' margine.** *(DEDOTTO dalla storia delle voci.)* I bersagli scelti sono quelli in cui il valore noto e' lontano dal limite inferiore. Fra questi, i piu' promettenti sono quelli ottenuti nel 2009 con una costruzione meccanica («multiplo di» una copertura piu' piccola: ogni punto sostituito da un gruppo di punti) e mai ottimizzati direttamente: `C(51,15,3)`, `C(81,24,3)`, `C(92,16,3)`, `C(54,16,4)`, `C(46,14,4)`. I casi piccoli e antichi (`C(14,5,3)`, `C(20,6,3)`) sono stati attaccati per decenni.

**Idee note a chiunque.** Ricerca locale a numero di blocchi fissato: si parte da b blocchi, il costo e' il numero di sottoinsiemi scoperti, una mossa cambia un punto di un blocco, si accetta con una regola tipo ricottura simulata; quando il costo arriva a zero si toglie un blocco e si riparte. Conta moltissimo aggiornare il costo in modo incrementale (per ogni sottoinsieme, quante volte e' coperto) invece di ricalcolarlo. Partire dalla costruzione «multiplo di» e poi lasciare che la ricerca locale la rompa e' un'altra strada.
