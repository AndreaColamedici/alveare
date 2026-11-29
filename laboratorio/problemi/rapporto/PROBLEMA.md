# Rapporto fra distanza massima e minima

**Definizione.** Dati n punti distinti del piano, rho e' il rapporto fra la distanza piu' grande e la piu' piccola fra due di essi. Si cerca la disposizione con rho minimo. Il problema non cambia se la figura viene spostata, ruotata o ingrandita.

**Bersagli.** `n=9` … `n=50` (manca `n=37`, che ha un valore esatto di forma chiusa). Il nome del bersaglio e' esattamente `n=16`, senza spazi. `LAB_BERSAGLIO` e' `{"n": 16, ...}`.

**Soluzione.** n righe, una per punto: `x y`, due decimali fra 0 e 1 compresi, con al massimo 9 cifre dopo la virgola, senza esponente (`"%.9f %.9f"`). Riscalare la figura dentro il quadrato unitario prima di scrivere.

**Punteggio.** rho arrotondato per eccesso alla nona cifra decimale. Meno e' meglio. Il giudice (`verifica.py`, 80 righe) lavora in aritmetica intera: nessuna tolleranza.

**Attenzione all'arrotondamento.** Scrivere le coordinate con 9 decimali sposta ogni punto di mezzo miliardesimo e peggiora rho di circa un miliardesimo. I primati di `n=9..28` sono dati a nove decimali, quindi li' si vince o si perde sull'ultima cifra: dopo aver ottimizzato in virgola mobile, arrotonda, ricalcola rho sui valori arrotondati, e prova a ritoccare l'ultima cifra dei punti che entrano nelle distanze estreme.

**Che cosa e' noto, e da dove.** *(VISTO il 29 novembre 2026 da chi ha costruito il laboratorio; i numeri stanno in `record.json` e in `STATO.md`, non qui.)* Per n da 9 a 28 il valore noto e' un certificato a nove decimali pubblicato da MinMax Arena, ottenuto fra settembre e novembre 2026 da piu' partecipanti, anche con agenti: sono bersagli molto battuti. Per n da 29 a 50 il valore noto viene dal Packing Center di Erich Friedman, che pubblica rho al quadrato con cinque decimali troncati; i valori da 32 a 50 sono stati inseriti a novembre 2026 e le coordinate non sono pubbliche. *(DEDOTTO: e' li' che c'e' piu' margine.)* Friedman accetta estensioni fino a n=50.

**Idee note a chiunque, da cui partire.** Le soluzioni buone somigliano a pezzi di reticolo esagonale deformati dentro una forma quasi circolare; molte distanze minime e molte massime sono uguali fra loro (la struttura e' rigida). Un'ottimizzazione seria tratta il problema come minimax: minimizzare t con vincoli d_ij >= 1 e d_ij <= t, per esempio con penalita' crescenti o con passi che agiscono solo sulle coppie attive, partendo da molti inizi diversi.
