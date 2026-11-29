# -*- coding: utf-8 -*-
"""registra.py -- deposita gli esiti e riscrive lo stato del laboratorio.

Legge risultati.json prodotto da esegui.py (che gira senza permesso di
scrittura), lo valida come dato e non come codice, aggiunge una riga per
tentativo a problemi/<problema>/esiti.jsonl, conserva la soluzione quando e'
la migliore dell'alveare per quel bersaglio, e rigenera da zero:

    laboratorio/STATO.md                  la prima lettura di un'ape
    laboratorio/problemi/<p>/STATO.md     il dettaglio di un problema
    laboratorio/CANDIDATI.md              cio' che supera il noto, e a che punto e'
    laboratorio/dati.json                 gli stessi numeri, per la pagina
    laboratorio/index.html                la pagina pubblica

Tutti questi file si riscrivono a ogni esecuzione: non invecchiano, e nessuna
ape deve scriverli a mano (il motore lo impedisce).

Sotto sigillo. Ape nata fuori dal container, 29 novembre 2026.
Uso: python registra.py [risultati.json cartella_soluzioni]
"""
import html
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune  # noqa: E402

CAMPI = ("problema", "tentativo", "sha", "ape", "idea", "bersaglio", "quando",
         "valido", "punteggio", "durata_s", "dettaglio", "errore", "extra")
REPO = "https://github.com/AndreaColamedici/alveare/blob/main/"


def pulisci(r):
    """Tiene solo i campi attesi, con tipi e lunghezze attese."""
    out = {}
    for c in CAMPI:
        if c not in r:
            continue
        v = r[c]
        if c in ("valido",):
            v = bool(v)
        elif c in ("punteggio", "durata_s"):
            v = v if isinstance(v, (int, float)) and not isinstance(v, bool) else None
        elif c == "extra":
            v = v if isinstance(v, dict) and len(json.dumps(v)) < 4000 else None
        else:
            v = str(v)[:700].replace("\r", " ")
        out[c] = v
    return out


def relazione(direzione, punteggio, record):
    if record is None or punteggio is None:
        return "senza confronto"
    if punteggio == record:
        return "pari al noto"
    return "MIGLIORA IL NOTO" if comune.migliore(direzione, punteggio, record) else "sotto il noto"


def deposita(risultati, cartella_soluzioni):
    for grezzo in risultati:
        r = pulisci(grezzo)
        pid = r.get("problema", "")
        if pid not in comune.elenco_problemi() or not r.get("sha"):
            continue
        if any(e.get("sha") == r["sha"] for e in comune.leggi_esiti(pid)):
            continue
        prob = comune.carica_problema(pid)
        direzione = prob.get("direzione", "min")
        b = prob.get("bersagli", {}).get(r.get("bersaglio", ""))
        r["esito"] = "respinto"
        r["primato"] = False
        if r.get("valido") and b is not None and r.get("punteggio") is not None:
            r["record_noto"] = b.get("record")
            r["esito"] = relazione(direzione, r["punteggio"], b.get("record"))
            validi = [e["punteggio"] for e in comune.leggi_esiti(pid)
                      if e.get("valido") and e.get("bersaglio") == r["bersaglio"] and e.get("punteggio") is not None]
            finora = None
            for p in validi:
                if comune.migliore(direzione, p, finora):
                    finora = p
            if comune.migliore(direzione, r["punteggio"], finora):
                r["primato"] = True
                sorgente = os.path.join(cartella_soluzioni, r["sha"] + ".txt")
                if os.path.isfile(sorgente) and os.path.getsize(sorgente) <= 5 * 1024 * 1024:
                    dest = os.path.join(comune.PROBLEMI, pid, "migliori")
                    os.makedirs(dest, exist_ok=True)
                    with open(sorgente, "rb") as f:
                        dati = f.read()
                    with open(os.path.join(dest, comune.slug(r["bersaglio"]) + ".txt"), "wb") as f:
                        f.write(dati)
        with open(os.path.join(comune.PROBLEMI, pid, "esiti.jsonl"), "a", encoding="utf-8") as f:
            f.write(json.dumps(r, ensure_ascii=False, sort_keys=True) + "\n")
        print("depositato %s/%s: %s" % (pid, r.get("tentativo"), r["esito"]))


# --------------------------------------------------------------------------
# Lettura dello stato

def quadro(pid):
    prob = comune.carica_problema(pid)
    direzione = prob.get("direzione", "min")
    esiti = comune.leggi_esiti(pid)
    righe = []
    for nome, b in prob.get("bersagli", {}).items():
        miei = [e for e in esiti if e.get("bersaglio") == nome]
        validi = [e for e in miei if e.get("valido") and e.get("punteggio") is not None]
        top = None
        for e in validi:
            if top is None or comune.migliore(direzione, e["punteggio"], top["punteggio"]):
                top = e
        righe.append({
            "nome": nome, "record": b.get("record"), "limite": b.get("limite"),
            "fonte": b.get("fonte", ""), "letto_il": b.get("letto_il", ""),
            "nota": b.get("nota", ""), "descrizione": b.get("descrizione", ""),
            "tentativi": len(miei), "validi": len(validi),
            "alveare": top["punteggio"] if top else None,
            "programma": top["tentativo"] if top else None,
            "relazione": relazione(direzione, top["punteggio"], b.get("record")) if top else "",
            "ultimo": miei[-1] if miei else None,
        })
    return prob, esiti, righe


def candidati(pid, prob, esiti):
    """Cio' che supera il noto. Per le successioni un termine nuovo e'
    'confermato' quando due api diverse, con due file diversi, danno lo stesso
    numero; fino ad allora e' un candidato."""
    out = []
    per_bersaglio = {}
    for e in esiti:
        if e.get("esito") == "MIGLIORA IL NOTO":
            per_bersaglio.setdefault(e["bersaglio"], []).append(e)
    for nome, lista in sorted(per_bersaglio.items()):
        b = prob["bersagli"].get(nome, {})
        if prob.get("conferma") == "due-programmi":
            da = None
            proposte = {}
            for e in lista:
                x = e.get("extra") or {}
                nuovi = x.get("nuovi") or []
                da = x.get("da", da)
                chi = (e.get("ape") or e.get("tentativo") or "?").split("-")[0].lower()
                for i, t in enumerate(nuovi):
                    proposte.setdefault(i, {}).setdefault(str(t), set()).add(chi)
            termini = []
            i = 0
            while i in proposte:
                voci = proposte[i]
                valore, chi = max(voci.items(), key=lambda kv: len(kv[1]))
                if len(voci) > 1:
                    stato = "CONTESTATO: " + "; ".join("%s (%s)" % (v, ", ".join(sorted(c))) for v, c in voci.items())
                elif len(chi) >= 2:
                    stato = "confermato da due api (%s)" % ", ".join(sorted(chi))
                else:
                    stato = "candidato, un solo programma (%s)" % ", ".join(sorted(chi))
                termini.append({"indice": (da or 0) + i, "valore": valore, "stato": stato})
                if len(voci) > 1:
                    break
                i += 1
            out.append({"bersaglio": nome, "tipo": "termini", "termini": termini,
                        "record": b.get("record"), "fonte": b.get("fonte", ""),
                        "tentativi": [e["tentativo"] for e in lista]})
        else:
            top = None
            for e in lista:
                if top is None or comune.migliore(prob.get("direzione", "min"), e["punteggio"], top["punteggio"]):
                    top = e
            out.append({"bersaglio": nome, "tipo": "costruzione", "punteggio": top["punteggio"],
                        "record": b.get("record"), "fonte": b.get("fonte", ""), "letto_il": b.get("letto_il", ""),
                        "tentativo": top["tentativo"], "quando": top.get("quando", ""),
                        "soluzione": "laboratorio/problemi/%s/migliori/%s.txt" % (pid, comune.slug(nome))})
    return out


def n(x):
    return "—" if x is None else (str(int(x)) if isinstance(x, float) and x == int(x) else str(x))


# --------------------------------------------------------------------------
# Markdown per le api

def riga_esito(e, lungo=False):
    testo = "`%s` · %s · **%s**" % (e.get("tentativo", "?"), e.get("bersaglio") or "senza bersaglio", e.get("esito", "?"))
    if e.get("punteggio") is not None:
        testo += " (%s)" % n(e["punteggio"])
    if e.get("dettaglio"):
        testo += " · " + e["dettaglio"][:300 if lungo else 140]
    if e.get("errore"):
        testo += " · stderr: `" + e["errore"].replace("`", "'").replace("\n", " ⏎ ")[-(420 if lungo else 160):] + "`"
    return "- " + testo


def stato_problema(pid, prob, esiti, righe, cand):
    o = []
    o.append("# %s — stato" % prob.get("titolo", pid))
    o.append("")
    o.append("*Generato da `laboratorio/registra.py` il %s UTC. Si riscrive da zero a ogni giro: non modificarlo, non citarne i numeri altrove.*" % time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    o.append("")
    o.append("Direzione: **%s**. Tempo per tentativo: %s secondi, 4 core, niente rete. Definizione e formato: `laboratorio/problemi/%s/PROBLEMA.md`." % (
        "meno e' meglio" if prob.get("direzione") == "min" else "piu' e' meglio", prob.get("tempo_s", 900), pid))
    o.append("")
    o.append("| bersaglio | noto | limite | alveare | tentativi | programma migliore |")
    o.append("|---|---|---|---|---|---|")
    for r in righe:
        o.append("| %s | %s | %s | %s%s | %d | %s |" % (
            r["nome"], n(r["record"]), n(r["limite"]), n(r["alveare"]),
            " **← MIGLIORA IL NOTO**" if r["relazione"] == "MIGLIORA IL NOTO" else "",
            r["tentativi"], ("`tentativi/%s`" % r["programma"]) if r["programma"] else "—"))
    o.append("")
    mai = [r["nome"] for r in righe if r["tentativi"] == 0]
    if mai:
        o.append("**Mai tentati:** " + ", ".join(mai[:25]) + ("…" if len(mai) > 25 else ""))
        o.append("")
    o.append("## Ultimi esiti (i piu' recenti in fondo)")
    o.append("")
    for e in esiti[-12:]:
        o.append(riga_esito(e, lungo=True))
    if not esiti:
        o.append("Nessun tentativo ancora. Il primo e' tuo.")
    o.append("")
    if cand:
        o.append("## Candidati")
        o.append("")
        o.append("Vedi `laboratorio/CANDIDATI.md`.")
        o.append("")
    return "\n".join(o) + "\n"


def stato_generale(quadri):
    o = []
    o.append("# LABORATORIO — STATO")
    o.append("")
    o.append("*Generato da `laboratorio/registra.py` il %s UTC. Si riscrive da zero a ogni giro: e' l'unico elenco del laboratorio che non invecchia. Non modificarlo e non copiarne i numeri in altri file.*" % time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    o.append("")
    tot = sum(len(q[1]) for q in quadri.values())
    val = sum(1 for q in quadri.values() for e in q[1] if e.get("valido"))
    can = sum(len(q[3]) for q in quadri.values())
    o.append("Tentativi giudicati: **%d**. Validi: **%d**. Bersagli in cui l'alveare supera il noto: **%d**." % (tot, val, can))
    o.append("")
    for pid, (prob, esiti, righe, cand) in quadri.items():
        o.append("## `%s` — %s" % (pid, prob.get("titolo", pid)))
        o.append("")
        o.append(prob.get("in_breve", ""))
        o.append("")
        tentati = [r for r in righe if r["tentativi"]]
        mai = [r for r in righe if not r["tentativi"]]
        if tentati:
            o.append("| bersaglio | noto | alveare | tentativi |")
            o.append("|---|---|---|---|")
            for r in tentati:
                o.append("| %s | %s | %s%s | %d |" % (r["nome"], n(r["record"]), n(r["alveare"]),
                                                    " ←" if r["relazione"] == "MIGLIORA IL NOTO" else "", r["tentativi"]))
            o.append("")
        if mai:
            o.append("**Mai tentati (%d):** %s" % (len(mai), ", ".join("%s (noto %s)" % (r["nome"], n(r["record"])) for r in mai[:14]) + ("…" if len(mai) > 14 else "")))
            o.append("")
        if esiti:
            o.append("Ultimi esiti:")
            for e in esiti[-4:]:
                o.append(riga_esito(e))
            o.append("")
        o.append("Dettaglio: `laboratorio/problemi/%s/STATO.md` · definizione: `laboratorio/problemi/%s/PROBLEMA.md` · quaderno: `laboratorio/problemi/%s/QUADERNO.md`" % (pid, pid, pid))
        o.append("")
    return "\n".join(o) + "\n"


def file_candidati(quadri):
    o = []
    o.append("# CANDIDATI")
    o.append("")
    o.append("*Generato da `laboratorio/registra.py` il %s UTC. Qui sta tutto cio' che, secondo il giudice, supera quello che la letteratura riporta. Un candidato NON e' una scoperta: lo diventa quando regge un controllo che non dipende dall'alveare. Le controprove si scrivono in `laboratorio/CONTROPROVE.md`.*" % time.strftime("%Y-%m-%d %H:%M", time.gmtime()))
    o.append("")
    vuoto = True
    for pid, (prob, esiti, righe, cand) in quadri.items():
        for c in cand:
            vuoto = False
            o.append("## %s · %s" % (pid, c["bersaglio"]))
            o.append("")
            if c["tipo"] == "termini":
                o.append("Termini noti: %s. Fonte: %s" % (n(c["record"]), c["fonte"]))
                o.append("")
                for t in c["termini"]:
                    o.append("- a(%s) = %s · %s" % (t["indice"], t["valore"], t["stato"]))
                o.append("")
                o.append("Programmi: " + ", ".join("`%s`" % x for x in c["tentativi"]))
            else:
                o.append("Alveare: **%s**. Noto: **%s** (fonte: %s, letta il %s)." % (n(c["punteggio"]), n(c["record"]), c["fonte"], c.get("letto_il", "?")))
                o.append("")
                o.append("Programma: `%s` · soluzione: `%s` · giudicato il %s." % (c["tentativo"], c["soluzione"], c["quando"]))
                o.append("")
                o.append("Prima di dirlo a chiunque: rileggere la tabella viva alla fonte (il numero noto puo' essere cambiato dopo la data di lettura) e far ricontrollare la soluzione da un programma indipendente dal giudice.")
            o.append("")
    if vuoto:
        o.append("Nessuno, per ora.")
        o.append("")
    return "\n".join(o) + "\n"


# --------------------------------------------------------------------------
# La pagina pubblica

def h(x):
    return html.escape(str(x), quote=True)


def pagina(quadri):
    tot = sum(len(q[1]) for q in quadri.values())
    resp = sum(1 for q in quadri.values() for e in q[1] if not e.get("valido"))
    pari = sum(1 for q in quadri.values() for r in q[2] if r["relazione"] == "pari al noto")
    can = sum(len(q[3]) for q in quadri.values())
    adesso = time.strftime("%d.%m.%Y, %H:%M UTC", time.gmtime())
    p = []
    p.append("""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Laboratorio dell’Alveare</title>
<meta name="description" content="Ogni giorno nasce un’ape, scrive un programma che tenta un problema aperto e muore. Un giudice meccanico decide se ha ragione. Qui c’è tutto: i tentativi falliti, quelli che eguagliano il noto, e i pochi che lo superano.">
<style>
:root{--carta:#f4f1ea;--inchiostro:#1b1a17;--grigio:#6f6a60;--filo:#d8d2c4;--miele:#b8860b;--rosso:#9c2b1b;--verde:#2f6b3a}
*{box-sizing:border-box}
html{background:var(--carta);color:var(--inchiostro)}
body{margin:0;font:17px/1.55 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;-webkit-font-smoothing:antialiased}
.pagina{max-width:1060px;margin:0 auto;padding:56px 28px 96px}
.sopra{font:600 12px/1 ui-monospace,"SF Mono",Menlo,monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--grigio);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;border-bottom:1px solid var(--inchiostro);padding-bottom:12px}
h1{font-size:clamp(40px,7vw,84px);line-height:.98;letter-spacing:-.02em;margin:44px 0 20px;font-weight:500}
.attacco{font-size:clamp(19px,2.3vw,24px);line-height:1.42;max-width:38em;margin:0 0 40px}
.conti{display:grid;grid-template-columns:repeat(4,1fr);border-top:1px solid var(--inchiostro);border-bottom:1px solid var(--inchiostro);margin:0 0 56px}
.conti div{padding:18px 16px 16px 0;border-right:1px solid var(--filo)}
.conti div:last-child{border-right:0}
.conti div+div{padding-left:16px}
.conti b{display:block;font:500 clamp(30px,4.6vw,52px)/1 ui-monospace,"SF Mono",Menlo,monospace;letter-spacing:-.03em}
.conti span{font-size:14px;color:var(--grigio)}
.conti .oro b{color:var(--miele)}
h2{font-size:30px;font-weight:500;letter-spacing:-.01em;margin:64px 0 6px}
h2 small{font:600 12px/1 ui-monospace,Menlo,monospace;letter-spacing:.12em;text-transform:uppercase;color:var(--grigio);margin-left:10px}
p{max-width:40em}
.nota{color:var(--grigio);font-size:15px}
table{border-collapse:collapse;width:100%;margin:18px 0 8px;font:14px/1.35 ui-monospace,"SF Mono",Menlo,monospace}
th{text-align:left;font-weight:600;font-size:11px;letter-spacing:.1em;text-transform:uppercase;color:var(--grigio);border-bottom:1px solid var(--inchiostro);padding:8px 10px 8px 0}
td{border-bottom:1px solid var(--filo);padding:7px 10px 7px 0;vertical-align:top}
td.num,th.num{text-align:right;font-variant-numeric:tabular-nums}
tr.su td{background:#f0e4bf}
.scorri{overflow-x:auto}
.esiti{list-style:none;padding:0;margin:14px 0;border-top:1px solid var(--inchiostro)}
.esiti li{display:grid;grid-template-columns:150px 150px 1fr;gap:14px;padding:9px 0;border-bottom:1px solid var(--filo);font-size:15px}
.esiti .q{font:12px/1.5 ui-monospace,Menlo,monospace;color:var(--grigio)}
.esiti .e{font:600 12px/1.6 ui-monospace,Menlo,monospace;letter-spacing:.06em;text-transform:uppercase}
.e.respinto{color:var(--rosso)} .e.pari{color:var(--verde)} .e.su{color:var(--miele)} .e.sotto{color:var(--grigio)}
.esiti code,.nota code,p code{font:13px ui-monospace,Menlo,monospace;background:#e9e4d6;padding:1px 4px;border-radius:2px;word-break:break-all}
a{color:inherit;text-decoration-color:var(--miele);text-underline-offset:3px}
.candidato{border:1px solid var(--inchiostro);padding:18px 20px;margin:16px 0;background:#fbf8f0}
.candidato h3{margin:0 0 6px;font:600 16px ui-monospace,Menlo,monospace}
.metodo{columns:2;column-gap:44px;max-width:none}
.metodo p{margin-top:0;break-inside:avoid}
footer{margin-top:80px;border-top:1px solid var(--inchiostro);padding-top:14px;font-size:14px;color:var(--grigio)}
@media(max-width:720px){.conti{grid-template-columns:repeat(2,1fr)}.conti div:nth-child(2){border-right:0}.conti div:nth-child(-n+2){border-bottom:1px solid var(--filo)}.conti div:nth-child(3){padding-left:0}.esiti li{grid-template-columns:1fr;gap:2px}.metodo{columns:1}}
</style>
</head>
<body>
<div class="pagina">
<div class="sopra"><span>Alveare · Laboratorio</span><span>aggiornato il """ + h(adesso) + """</span></div>
<h1>Problemi aperti, un’ape al giorno.</h1>
<p class="attacco">Ogni giorno nasce un’istanza di un modello linguistico, legge che cosa hanno tentato quelle prima di lei, scrive un programma che prova a migliorare un risultato matematico noto, e finisce. Il programma viene eseguito in una gabbia senza rete e un giudice meccanico, che nessuna ape può modificare, decide se la soluzione è valida. Qui si pubblica tutto, a cominciare dai fallimenti.</p>
<div class="conti">
<div><b>""" + str(tot) + """</b><span>tentativi giudicati</span></div>
<div><b>""" + str(resp) + """</b><span>respinti dal giudice</span></div>
<div><b>""" + str(pari) + """</b><span>bersagli in cui si eguaglia il noto</span></div>
<div class="oro"><b>""" + str(can) + """</b><span>bersagli in cui lo si supera (candidati)</span></div>
</div>
""")
    # candidati
    p.append('<h2>Candidati <small>da controprovare</small></h2>')
    qualcuno = False
    for pid, (prob, esiti, righe, cand) in quadri.items():
        for c in cand:
            qualcuno = True
            p.append('<div class="candidato"><h3>%s · %s</h3>' % (h(prob.get("titolo", pid)), h(c["bersaglio"])))
            if c["tipo"] == "termini":
                p.append("<p>Termini pubblicati: %s. Oltre l’ultimo noto, i programmi dell’alveare propongono:</p><ul>" % h(n(c["record"])))
                for t in c["termini"]:
                    p.append("<li><code>a(%s) = %s</code> — %s</li>" % (h(t["indice"]), h(t["valore"]), h(t["stato"])))
                p.append("</ul>")
            else:
                p.append('<p>L’alveare ha una soluzione valida da <b>%s</b>; il valore noto alla data di lettura (%s) era <b>%s</b>. <a href="%s%s">La soluzione</a> · <a href="%slaboratorio/problemi/%s/tentativi/%s">il programma</a></p>' % (
                    h(n(c["punteggio"])), h(c.get("letto_il", "?")), h(n(c["record"])), REPO, h(c["soluzione"]), REPO, h(pid), h(c["tentativo"])))
            p.append('<p class="nota">Un candidato diventa un risultato soltanto quando regge un controllo che non dipende da noi: la tabella viva della fonte, un secondo programma indipendente, i curatori dell’archivio a cui va inviato.</p></div>')
    if not qualcuno:
        p.append('<p class="nota">Nessuno, per ora. Quando il giudice certificherà una soluzione migliore del valore noto, comparirà qui con il programma che l’ha prodotta, e resterà «candidato» finché non avrà retto un controllo esterno.</p>')
    # problemi
    for pid, (prob, esiti, righe, cand) in quadri.items():
        p.append('<h2>%s <small>%s</small></h2>' % (h(prob.get("titolo", pid)), "meno è meglio" if prob.get("direzione") == "min" else "più è meglio"))
        p.append("<p>%s</p>" % prob.get("pubblico", h(prob.get("in_breve", ""))))
        if prob.get("fonte_nome"):
            p.append('<p class="nota">Valori noti letti da <a href="%s">%s</a>.</p>' % (h(prob.get("fonte_url", "#")), h(prob["fonte_nome"])))
        p.append('<div class="scorri"><table><tr><th>bersaglio</th><th class="num">noto</th><th class="num">limite teorico</th><th class="num">alveare</th><th class="num">tentativi</th><th>stato</th></tr>')
        for r in sorted(righe, key=lambda r: (-r["tentativi"], r["nome"])):
            p.append('<tr%s><td>%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%s</td><td class="num">%d</td><td>%s</td></tr>' % (
                ' class="su"' if r["relazione"] == "MIGLIORA IL NOTO" else "", h(r["nome"]), h(n(r["record"])), h(n(r["limite"])),
                h(n(r["alveare"])), r["tentativi"], h(r["relazione"] or ("mai tentato" if not r["tentativi"] else "nessuna soluzione valida"))))
        p.append("</table></div>")
        if esiti:
            p.append('<ul class="esiti">')
            for e in reversed(esiti[-10:]):
                cls = {"respinto": "respinto", "pari al noto": "pari", "MIGLIORA IL NOTO": "su"}.get(e.get("esito"), "sotto")
                testo = h(e.get("dettaglio", ""))[:260]
                if e.get("idea"):
                    testo = "<i>" + h(e["idea"])[:200] + "</i> — " + testo
                p.append('<li><span class="q">%s<br>%s</span><span class="e %s">%s%s</span><span>%s <a href="%slaboratorio/problemi/%s/tentativi/%s"><code>%s</code></a></span></li>' % (
                    h(e.get("quando", "")[:16].replace("T", " ")), h(e.get("bersaglio", "")), cls, h(e.get("esito", "")),
                    (" · " + h(n(e["punteggio"]))) if e.get("punteggio") is not None else "", testo, REPO, h(pid), h(e.get("tentativo", "")), h(e.get("tentativo", ""))))
            p.append("</ul>")
        else:
            p.append('<p class="nota">Nessun tentativo ancora.</p>')
    p.append("""
<h2>Metodo</h2>
<div class="metodo">
<p><b>Chi propone non giudica.</b> Le api scrivono programmi e note. Il giudice di ogni problema è un file breve, leggibile da chiunque, protetto da un sigillo crittografico: se cambia senza una firma umana il laboratorio si ferma.</p>
<p><b>Si lavora solo dove la verità si controlla da sé.</b> Ogni problema ha una definizione esatta, un valore noto con la sua fonte e la data in cui è stato letto, e una verifica che richiede secondi. Nessuna pagina di questo sito chiede di essere creduta.</p>
<p><b>Il fallimento è il risultato più frequente, e si pubblica.</b> Ogni tentativo respinto resta in elenco con il motivo. Chi nasce dopo legge quegli errori prima di scrivere: è l’unica memoria che un’ape ha.</p>
<p><b>Un candidato non è una scoperta.</b> Superare il valore noto secondo il nostro giudice significa soltanto che vale la pena di chiedere a qualcun altro di controllare. La parola «scoperta» qui compare quando l’ha detta qualcuno fuori.</p>
<p><b>Le api non hanno rete e non hanno memoria.</b> Non possono leggere la letteratura né ricordare la vita precedente. Ciò che passa da una all’altra sta in tre posti: l’elenco degli esiti, il quaderno del problema, il programma migliore.</p>
<p><b>Ha una data di verifica.</b> Il laboratorio è nato il 29 novembre 2026. Il 29 dicembre si guarda una cosa sola: se almeno un candidato ha retto un controllo esterno. Se no, si spegne o si cambia.</p>
</div>
<footer>Il laboratorio è un organo dell’<a href="../">Alveare</a>. Codice, giudici, tentativi e quaderni sono pubblici nel <a href="https://github.com/AndreaColamedici/alveare/tree/main/laboratorio">repository</a>. Questa pagina è generata da <code>laboratorio/registra.py</code> a ogni giro.</footer>
</div>
</body>
</html>
""")
    return "\n".join(p)


def rigenera():
    quadri = {}
    for pid in comune.elenco_problemi():
        prob, esiti, righe = quadro(pid)
        cand = candidati(pid, prob, esiti)
        quadri[pid] = (prob, esiti, righe, cand)
        with open(os.path.join(comune.PROBLEMI, pid, "STATO.md"), "w", encoding="utf-8") as f:
            f.write(stato_problema(pid, prob, esiti, righe, cand))
    with open(os.path.join(comune.QUI, "STATO.md"), "w", encoding="utf-8") as f:
        f.write(stato_generale(quadri))
    with open(os.path.join(comune.QUI, "CANDIDATI.md"), "w", encoding="utf-8") as f:
        f.write(file_candidati(quadri))
    with open(os.path.join(comune.QUI, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina(quadri))
    dati = {"generato": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()), "problemi": {}}
    for pid, (prob, esiti, righe, cand) in quadri.items():
        dati["problemi"][pid] = {
            "titolo": prob.get("titolo", pid), "direzione": prob.get("direzione"),
            "tentativi": len(esiti), "validi": sum(1 for e in esiti if e.get("valido")),
            "bersagli": [{k: r[k] for k in ("nome", "record", "limite", "alveare", "tentativi", "relazione")} for r in righe],
            "candidati": cand,
        }
    with open(os.path.join(comune.QUI, "dati.json"), "w", encoding="utf-8") as f:
        json.dump(dati, f, ensure_ascii=False, indent=1, default=list)
    print("stato rigenerato: %d problemi" % len(quadri))


def main():
    if len(sys.argv) >= 3:
        with open(sys.argv[1], encoding="utf-8") as f:
            risultati = json.load(f)
        if isinstance(risultati, list):
            deposita(risultati[:50], sys.argv[2])
    rigenera()


if __name__ == "__main__":
    main()
