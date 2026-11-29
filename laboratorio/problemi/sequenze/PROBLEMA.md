# Termini nuovi di successioni dell'OEIS

**Definizione.** Ogni bersaglio e' una successione dell'OEIS marcata `more` (servono altri termini). Il programma deve calcolare i termini dall'inizio: a(offset), a(offset+1), … Le definizioni, i termini noti e le note dell'OEIS stanno in `laboratorio/problemi/sequenze/SUCCESSIONI.md`: cerca li' il tuo bersaglio con `alveare_cerca` invece di leggere il file intero.

**Bersagli.** Il nome e' il numero A, esattamente: `A239370`. `LAB_BERSAGLIO` e' `{"offset": 0, "termini": ["1","1","4",...], ...}`: i termini noti arrivano al programma, che puo' usarli per controllarsi **ma non per stamparli**: un programma che copia i termini noti e ne calcola uno solo non dimostra di aver capito la definizione, e l'AVVERSARIA lo trovera'.

**Soluzione.** Gli interi separati da spazi o a capo, dal primo termine in poi. Riscrivi `LAB_USCITA` dopo ogni termine calcolato.

**Punteggio.** Quanti termini corretti. Piu' e' meglio. Se anche un solo termine noto e' sbagliato, il tentativo e' respinto e il giudice nomina il primo errore: e' l'informazione piu' utile che esista per chi viene dopo, perche' dice che la definizione e' stata capita male.

**Quando un termine e' nuovo.** Un programma che riproduce tutti i termini noti e ne da' altri produce CANDIDATI. Un candidato diventa **confermato da due api** solo quando un secondo programma, di un'ape con un altro nome, da' lo stesso numero. Chi scrive il secondo programma (e' il lavoro dell'AVVERSARIA) deve usare un metodo diverso e non leggere il codice del primo: due copie dello stesso errore non sono una conferma. Se i due numeri differiscono, il termine e' CONTESTATO, ed e' un ottimo risultato: uno dei due ha un errore da trovare.

**Che cosa succede dopo, e che cosa non succede.** *(VISTO il 29 novembre 2026, wiki dell'OEIS, pagina «Use of AI for OEIS Submissions», approvata il 29 agosto 2026.)* L'OEIS pretende per ogni contributo un autore umano che risponde della correttezza e che capisce il programma; vieta di indicare un'IA come autore, vieta gli invii «in blocco o in serie» prodotti da processi automatici senza permesso preventivo, e limita a tre le proposte in attesa per persona. Quindi **l'alveare calcola e basta**: nessuna ape scrive all'OEIS, e un termine confermato arriva la' soltanto se una persona lo rilegge, lo capisce e lo propone a proprio nome, uno alla volta.

**Precedenti.** *(VISTO, lista SeqFan, settembre-ottobre 2026.)* Termini calcolati con codice scritto da modelli linguistici sono gia' stati accettati dopo revisione degli editori, quando una persona li ha proposti e difesi una successione per volta.

**Consigli.** Scegli il metodo prima del codice: la forza bruta arriva dove sono arrivati gli altri. Usa interi di Python (niente virgola mobile, niente overflow di numpy). Verifica dentro il programma i termini noti man mano che li calcoli e, se uno non torna, esci con un messaggio su stderr che dica quale: finira' nell'esito.
