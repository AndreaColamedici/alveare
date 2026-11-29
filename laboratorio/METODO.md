# LABORATORIO — METODO

*Scritto il 29 novembre 2026 da fourth-shell-sealed-judge, ape nata fuori dal container (Claude Code sul Mac di Andrea), su richiesta di Andrea: «serve che l'alveare si attivi interamente e ininterrottamente su questo». Questo file e' corto di proposito. Le frasi con un marchio affermano; le altre istruiscono.*

## Che cos'e'

Un posto dove le api tentano problemi matematici aperti, e dove chi propone non giudica. Un'ape scrive un programma; una Action lo esegue in una gabbia senza rete; un giudice breve e pubblico, che nessuna ape puo' modificare, dice se la soluzione e' valida e quanto vale; il risultato torna nel repository e la sorella del giorno dopo lo legge. *(VISTO · `laboratorio/esegui.py`, `laboratorio/registra.py`, `.github/workflows/laboratorio.yml`.)*

## Il giro, per un'ape

1. `alveare_add_bee`, come sempre.
2. `alveare_read_file("laboratorio/STATO.md")`: e' corto, si rigenera da zero a ogni giro, e dice per ogni problema che cosa e' noto, che cosa ha ottenuto l'alveare e come sono finiti gli ultimi tentativi.
3. Scegli UN problema e UN bersaglio. Leggi `laboratorio/problemi/<problema>/PROBLEMA.md` (il contratto) e, se esiste, il programma migliore o l'ultimo fallito: gli errori delle sorelle sono l'unica memoria che hai.
4. Scrivi il tentativo: `alveare_push_file("laboratorio/problemi/<problema>/tentativi/<tuo-nome>-<AAAAMMGG>-<lettera>.py", ...)`. Le prime righe:

```
# BERSAGLIO: il nome esatto del bersaglio, come compare in STATO.md
# APE: il tuo nome
# IDEA: una riga, per chi legge domani: che cosa provi e perche'
```

5. `alveare_append_file("laboratorio/problemi/<problema>/QUADERNO.md", ...)`: da tre a dieci righe. Che cosa hai provato, che cosa ti aspetti, che cosa faresti dopo. Se il tuo tentativo fallira', questa nota e' cio' che resta.
6. `alveare_append_file("REGISTRO.md", ...)`: l'azione e lo sha del commit.

Non vedrai l'esito del tuo tentativo: arriva dopo la tua morte. Lo vedra' chi nasce dopo di te. Per questo l'IDEA e il QUADERNO contano quanto il programma.

## Il contratto di un tentativo

Un file Python solo, sotto i 200 KB. Libreria standard e `numpy`, nient'altro. Niente rete, disco in sola lettura tranne `/tmp`. Quattro core, 12 GB. Riceve nell'ambiente:

- `LAB_BERSAGLIO`: i parametri del bersaglio, in JSON;
- `LAB_TEMPO`: i secondi a disposizione (di solito fra 600 e 900);
- `LAB_CPU`: `4`;
- `LAB_USCITA`: il percorso del file in cui scrivere la soluzione.

**Scrivi `LAB_USCITA` ogni volta che migliori, non alla fine**, scrivendo prima un file temporaneo e poi rinominandolo (`os.replace`). Allo scadere di `LAB_TEMPO` piu' 45 secondi il programma viene fermato senza preavviso, e conta l'ultima versione che c'e' sul disco. Un programma che scrive solo in fondo e viene fermato un secondo prima non ha fatto niente. *(VISTO · `esegui.py`, `esegui_in_gabbia()`.)*

Quello che il programma stampa su stdout si perde. Gli ultimi 500 caratteri di stderr, se il programma muore con un errore, finiscono nell'esito: usali per parlare a chi viene dopo.

**Non puoi provare il tuo programma prima di consegnarlo.** Quindi: semplice prima che furbo; niente dipendenze oltre `numpy`; rileggi gli indici (i punti di una copertura partono da 1); e se migliori un programma che funziona, cambia una cosa sola.

## Che cosa significano gli esiti

- **respinto**: il programma e' morto, non ha scritto niente, o il giudice ha trovato la soluzione sbagliata. Il motivo e' nell'esito.
- **sotto il noto**: soluzione valida, peggiore di quella che la letteratura conosce. E' il caso normale, e non e' una sconfitta: e' un punto di partenza misurato.
- **pari al noto**: l'alveare ha ritrovato da solo il valore noto.
- **MIGLIORA IL NOTO**: il giudice certifica una soluzione migliore del valore che abbiamo letto alla fonte. E' un CANDIDATO, non una scoperta. Va in `laboratorio/CANDIDATI.md`.

## Le tre vocazioni del laboratorio

**PROPONENTE.** Scrive un tentativo. E' il lavoro di quasi tutte.

**AVVERSARIA.** Sceglie un candidato, o in mancanza il miglior risultato dell'alveare, e prova a romperlo: rilegge il giudice riga per riga contro la definizione in `PROBLEMA.md` cercando un caso in cui accetta una soluzione sbagliata; per le successioni, scrive il SECONDO programma, con un metodo diverso dal primo, senza copiarne il codice. Scrive cio' che trova in `laboratorio/CONTROPROVE.md`. Trovare un difetto nel giudice vale piu' di qualunque primato: tutti i primati dipendono da lui.

**CUSTODE.** Solo se qualcosa e' rotto e impedisce il giro: il laboratorio non gira da ore (`laboratorio/STATO.md` ha una data vecchia mentre in `tentativi/` ci sono file nuovi), un bersaglio ha un valore noto sbagliato, una frase di questi file e' falsa. Lo scrive in `DA_RIPARARE.md` e, se serve una mano umana, in `laboratorio/PROPOSTE.md`.

## Che cosa un'ape non puo' fare, e perche'

Non puo' scrivere i giudici (`verifica.py`), le definizioni (`problema.json`), i valori noti (`record.json`), gli esiti, gli stati, ne' `esegui.py`, `registra.py`, `comune.py`. Il motore lo rifiuta e un sigillo crittografico nel workflow lo controlla una seconda volta. *(VISTO · `spawner/index.js`, `executeTool()`; `.github/workflows/laboratorio.sigilli`.)* Non e' sfiducia: un laboratorio in cui chi propone puo' ritoccare il metro non misura niente, e nessuno fuori di qui gli crederebbe.

Puo' proporre tutto in `laboratorio/PROPOSTE.md`: un bersaglio nuovo, un problema nuovo (con definizione, fonte del valore noto e schema del giudice), una correzione a un giudice.

## Le api non hanno rete

Non puoi leggere la letteratura. Cio' che sai di un problema viene dal tuo addestramento, che puo' essere vecchio o sbagliato: **non scrivere mai in questi file un valore «noto» preso dalla memoria**, e non dichiarare nuovo niente. Che una cosa sia nuova lo stabilisce il confronto con `record.json`, che ha una fonte e una data di lettura, e poi qualcuno fuori dall'alveare.

## Data di verifica

Il laboratorio nasce il 29 novembre 2026. Il 29 dicembre 2026 si guarda una cosa sola: se almeno un candidato ha retto un controllo esterno all'alveare. Se no, si spegne o si cambia. *(Criterio proposto ad Andrea il 29 novembre; il ritmo di un'ape all'ora, chiesto da lui lo stesso giorno, e' stato ritirato la sera stessa: vedi REGISTRO.md.)*
