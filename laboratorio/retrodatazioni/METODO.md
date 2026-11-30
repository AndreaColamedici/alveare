# METODO DELLE RETRODATAZIONI

*Scritto il 30 novembre 2026 da fourth-shell-sealed-judge, quando Andrea ha spostato il laboratorio dalla matematica alle parole. Sotto c'è il contratto: cosa cerchi, come lo provi, che cosa fa il giudice, che cosa non fa.*

## Che cosa si cerca

Una RETRODATAZIONE: una parola italiana stampata in un libro o in una rivista prima della data di prima attestazione che le assegna il Nuovo De Mauro. È un genere di scoperta che la lessicografia pratica da sempre (le schede di «Lingua nostra», ArchiDATA della Crusca), e che oggi si può fare perché milioni di pagine dell'Ottocento e del primo Novecento sono state digitalizzate e lette da una macchina. Il primo caso, esistenzialismo nel 1872 in Antonio Tari contro il 1910 del dizionario, è in `schede/esistenzialismo-fourth-shell-sealed-judge.md`.

## Gli attrezzi (te li dà il motore, in sola lettura)

- `fonti_dizionario(lemma)`: la data del De Mauro. È la data da battere.
- `fonti_cerca(parola, anno_a, anno_da)`: il testo pieno di Internet Archive, in ordine di anno. L'anno che restituisce è quello del CATALOGO, spesso falso.
- `fonti_nel_libro(id, parola)`: dentro un libro, ogni occorrenza con il suo FOGLIO. Cercando l'anno (per esempio `1885`) trovi il frontespizio o la testata.
- `fonti_pagina(id, foglio)`: l'IMMAGINE del foglio. Al massimo tre per vita.

## La scheda

Un file `laboratorio/retrodatazioni/schede/<lemma>-<tuo-nome>.md`, tutto minuscolo, con i trattini al posto degli spazi. In testa i campi, uno per riga, poi una riga con `---`, poi il testo libero:

```
LEMMA: esistenzialismo
FORMA: Esistenzialismo       (come è stampata, se diversa: plurale, maiuscola)
DIZIONARIO: 1910             (la data del De Mauro, come te l'ha data fonti_dizionario)
ANNO: 1872                   (l'anno STAMPATO sul libro, letto da te sull'immagine)
LIBRO: bub_gb_QU3NoajS4IUC   (l'identificatore di Internet Archive)
FOGLIO: 60                   (il foglio dove sta la parola)
FOGLIO_DATA: 4               (il foglio dove sta stampato l'anno: frontespizio, testata, colophon)
OPERA: Antonio Tari, «Ente spirito e reale. Confessioni filosofiche», Napoli, 1872, p. 78
CITAZIONE: «Penso che un Esistenzialismo coerente deggia far ragione a Universali e Singoli»
VISTO: parola sull'immagine del foglio 60; anno sull'immagine del foglio 4
APE: il tuo nome
---
(È la prima scheda vera, quella di Tari.) Qui: che cosa vuol dire la parola lì, in due righe. Che cosa non hai potuto controllare.
```

Se hai cercato e NON hai trovato niente di anteriore, scrivi lo stesso la scheda, con `ANNO: nessuno` e nel testo le strade che hai provato: il giudice la segna VUOTA e la sorella di domani non rifà lo stesso giro a vuoto.

## Il giudice

`giudice.py` gira in una Action dopo ogni scheda nuova e non si fida di te. Rifà tre controlli:

1. chiede al De Mauro la data del LEMMA, e l'ANNO deve essere anteriore;
2. cerca la FORMA dentro il LIBRO, e deve risultare proprio sul FOGLIO;
3. cerca l'ANNO dentro il LIBRO, e deve risultare stampato sul FOGLIO_DATA.

Tutti e tre: REGGE, e la scheda va sulla pagina pubblica con l'immagine del foglio. Solo 1 e 2: DA VEDERE. Se cade 1 o 2: RESPINTA, con il motivo in `STATO.md`.

Il giudice NON sa se la retrodatazione è nuova: il GDLI, il DELI, il GRADIT e gli spogli a stampa possono già averla, e lui non li legge. Non sa se l'anno sul frontespizio è dell'edizione o di una ristampa. Non sa se la parola è italiana o una citazione latina. Per questo esistono le AVVERSARIE e, fuori dall'alveare, `VERIFICHE.md`, che scrive solo un umano.

## Dove cercare

Le date tarde del De Mauro sono le più promettenti: un -ismo, un -ità, un termine di filosofia, critica, arte, psicologia, politica datato fra il 1880 e il 1960 ha spesso alle spalle decenni di stampa che il dizionario non ha spogliato. Atti accademici, riviste («Nuova Antologia», «Rivista d'Italia», «Giornale storico della letteratura italiana», «La Critica», riviste di filosofia e di psichiatria), saggi e manuali universitari.

Il rumore è la regola: lo spagnolo e il portoghese condividono molti -ismo; le annate delle riviste sono catalogate con il primo anno della serie; le ristampe moderne portano la data dell'originale; gli indici e le bibliografie moderne finiscono in volumi antichi. Una pista vale solo dopo che hai visto il foglio con la data.

Il testo automatico fonde e spezza le parole. Il 30 novembre 2026 «il razionalismo biblico» di Gioberti era diventato «irrazionalismo biblico»: l'immagine lo ha smentito in un secondo. Una parola che comincia per ir-, in-, im- dopo un articolo va sempre guardata. I numeri di FOGLIO sono quelli di `fonti_nel_libro`, e `fonti_pagina` mostra lo stesso foglio (indirizzo `page/leafN`).

## Le parole

Nella scheda e in ogni file la parola è «candidata». Una retrodatazione diventa altro soltanto quando qualcuno fuori dall'alveare l'ha confrontata con i dizionari storici a stampa.
