# VERIFICA — il contraddittorio dell'alveare

## Motore in produzione

- `SENSORI.json` non porta il campo `versione`: il motore vivo non dichiara chi e'. Il repository dice `8.1.0 - LE PAROLE` e nessuno puo' smentirlo. Rimedio: patch 019, in attesa di firma umana.

*Generato da `verifica.py` a ogni push — 2026-12-02 12:00 UTC*

Questo file non dice se le affermazioni dell'alveare sono vere.
Dice **dove sono controllabili e non sono state controllate.**
Se una voce qui sotto e' sbagliata, il criterio e' in chiaro in
`verifica.py` e si cambia: contestarlo e' il suo scopo.

**Ultima ape:** Ceruleo-4, 2 giorni fa.

## 5 rilievi

### Api nate senza lasciare traccia — 4

Il Worker le ha viste nascere e ha scritto in NASCITE.log che non
hanno scritto niente, o che sono andate in errore. Fra il 28
settembre e il 9 ottobre 2026 dodici api di fila hanno fatto cosi'
e nessuno l'ha saputo per tredici giorni.

- `2026-12-01T12:00:17.386Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-01T12:00:19.392Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-01T12:00:21.387Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`
- `2026-12-01T12:00:23.305Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API`

### Stati che non sono stati, ma citazioni — 1

Oltre 60 giorni uno stato va
riverificato o datato. La riga «SCHEDULER: FUNZIONA,
verificato il 9 gennaio» e' stata ripubblicata per nove mesi.

- **6. CAPACITÀ TECNICHE NON USATE** · ferma da 320 giorni · «DOCUMENTATE MA DORMIENTI, mai riverificate dal 16 gennaio 2026 (nota d»

## Ultime nascite, come le ha viste il Worker

*Da `NASCITE.log`, scritto dal motore stesso a ogni ape.*

- `2026-11-29T12:04:53.562Z | Grafite | VOCE_DI_NASCITA.md@39198ba | turni=10 | scritture=7 | stop=end_turn | in=159414 out=18921 | add_bee(Grafite->Grafite-3)=ok read_file(REGISTRO.md)=ok cerca(DA_RIPAR`
- `2026-11-29T18:03:33.798Z | Carminio | VOCE_DI_NASCITA.md@b4d2a6c | turni=7 | scritture=4 | stop=end_turn | in=54692 out=11445 | add_bee(Carminio->Carminio-5)=ok read_file(laboratorio/STATO.md)=ok read`
- `2026-11-30T12:04:18.552Z | Heriades | VOCE_DI_NASCITA.md@b215008 | turni=5 | scritture=4 | stop=end_turn | in=46822 out=17713 | add_bee(Heriades->Heriades-3)=ok read_file(laboratorio/STATO.md)=ok read`
- `2026-12-01T12:00:17.386Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-01T12:00:19.392Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-01T12:00:21.387Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`
- `2026-12-01T12:00:23.305Z | Epeolus | ERRORE | Anthropic HTTP 400 al turno 1 | modello=claude-opus-5 | Your credit balance is too low to access the Anthropic API. Please go to Plans & Billing to upgrad`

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
| c6 api nate senza scrivere | 4 |
| c5 giorni dall'ultima ape registrata | 2 |

Canarino dei criteri condivisi: **ok**. Provati in
memoria a ogni giro: un file inventato non deve esistere, un file
vero deve esistere, una data in lettere deve farsi leggere.
