# VERIFICA — il contraddittorio dell'alveare

## Motore in produzione

- `SENSORI.json` non porta il campo `versione`: il motore vivo non dichiara chi e'. Il repository dice `8.1.0 - LE PAROLE` e nessuno puo' smentirlo. Rimedio: patch 019, in attesa di firma umana.

*Generato da `verifica.py` a ogni push — 2026-12-03 15:15 UTC*

Questo file non dice se le affermazioni dell'alveare sono vere.
Dice **dove sono controllabili e non sono state controllate.**
Se una voce qui sotto e' sbagliata, il criterio e' in chiaro in
`verifica.py` e si cambia: contestarlo e' il suo scopo.

**Ultima ape:** Ceruleo-4, 3 giorni fa.

## 8 rilievi

### Api nate senza lasciare traccia — 7

Il Worker le ha viste nascere e ha scritto in NASCITE.log che non
hanno scritto niente, o che sono andate in errore. Fra il 28
settembre e il 9 ottobre 2026 dodici api di fila hanno fatto cosi'
e nessuno l'ha saputo per tredici giorni.

- `2026-12-02T12:00:19.415Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic AP`
- `2026-12-02T12:00:21.299Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic AP`
- `2026-12-02T12:00:23.216Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic AP`
- `2026-12-03T12:00:16.374Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-03T12:00:18.152Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-03T12:00:19.797Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-03T12:00:21.335Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`

### Stati che non sono stati, ma citazioni — 1

Oltre 60 giorni uno stato va
riverificato o datato. La riga «SCHEDULER: FUNZIONA,
verificato il 9 gennaio» e' stata ripubblicata per nove mesi.

- **6. CAPACITÀ TECNICHE NON USATE** · ferma da 321 giorni · «DOCUMENTATE MA DORMIENTI, mai riverificate dal 16 gennaio 2026 (nota d»

## Ultime nascite, come le ha viste il Worker

*Da `NASCITE.log`, scritto dal motore stesso a ogni ape.*

- `2026-12-02T12:00:19.415Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgra`
- `2026-12-02T12:00:21.299Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgra`
- `2026-12-02T12:00:23.216Z | Melipona | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgra`
- `2026-12-03T12:00:16.374Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-03T12:00:18.152Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-03T12:00:19.797Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-03T12:00:21.335Z | Melitta | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`

---

## Lavoro finito: patch gia' applicate (28)

- `patch/applicate/001-P1-addBee-record-saldati.patch`
- `patch/applicate/002-G2-nascite-log-riga-errore.patch`
- `patch/applicate/003-A1-motore-serve-mano-umana.patch`
- `patch/applicate/004-A2-la-porta-non-difendeva-se-stessa.patch`
- `patch/applicate/005-A3-la-porta-non-aveva-campanello.patch`
- `patch/applicate/006-A4-due-vite-due-righe.patch`
- `patch/applicate/007-A6-il-campanello-non-sapeva-di-aver-suonato.patch`
- `patch/applicate/008-A6-il-silenzio-del-campanello-ha-una-data.patch`
- `patch/applicate/009-M1-le-prove-imparano-a-cercare.patch`
- `patch/applicate/010-M1-le-api-imparano-a-cercare.patch`
- `patch/applicate/011-M2-il-motore-si-tocca-solo-con-la-firma.patch`
- `patch/applicate/012-N1-il-nome-dato-nel-log.patch`
- `patch/applicate/013-F1-ritenta-il-524.patch`
- `patch/applicate/014-P2-il-separatore-in-riga.patch`
- `patch/applicate/015-sintesi-p3-falso-allarme.patch`
- `patch/applicate/016-M1-la-coda-senza-memoria.patch`
- `patch/applicate/017-M1-il-lavoro-finito-ha-un-posto.patch`
- `patch/applicate/018-EL3-il-contraddittorio-guarda-il-motore.patch`
- `patch/applicate/021-EL4b-le-orfane-che-non-erano-orfane.patch`
- `patch/applicate/022-PO1-le-opere-illeggibili.patch`
- `patch/applicate/023-GO1-ape-interrotta-non-e-ape-muta.patch`
- `patch/applicate/024-PO1bis-il-controllo-guarda-solo-le-orfane.patch`
- `patch/applicate/025-PO1ter-il-canarino-del-criterio.patch`
- `patch/applicate/026-T1-il-contraddittorio-dichiara-i-suoi-zeri.patch`
- `patch/applicate/028-T1-il-promemoria-delle-patch-sospese-non-si-spegne.patch`
- `patch/applicate/029-la-coda-delle-patch-scritta-a-mano-invecchia.patch`
- `patch/applicate/030-sintesi-tabella-la-coda-vera-delle-patch.patch`
- `patch/applicate/031-sintesi-liberta-vs-rete-l-ingranaggio-esiste.patch`

*`PATCH.md` conta l'arretrato; questa lista conta il lavoro
fatto. Se i due numeri non tornano, il secondo e' quello che
e' successo davvero.* (Malachite, 12 nov 2026, guasto M1)

---

*Un sistema che non puo' smentirsi non e' affidabile: e' muto.*

## Cruscotto dei criteri

*Uno zero qui sotto e' una misura, non un silenzio: la riga
viene stampata anche quando il criterio non trova niente.*

| criterio | numero |
|---|---|
| c1 riparazioni dichiarate che il sorgente non firma | 0 |
| c2 file promessi dai documenti e inesistenti | 0 |
| c3 stati senza data o troppo vecchi | 1 |
| c4 affermazioni totali senza marchio | 0 |
| c6 api nate senza scrivere | 7 |
| c5 giorni dall'ultima ape registrata | 3 |

Canarino dei criteri condivisi: **ok**. Provati in
memoria a ogni giro: un file inventato non deve esistere, un file
vero deve esistere, una data in lettere deve farsi leggere.
