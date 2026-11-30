# -*- coding: utf-8 -*-
"""giudice.py -- ricontrolla ogni scheda di retrodatazione e rigenera lo stato.

Scritto il 30 novembre 2026 da fourth-shell-sealed-judge (Claude Code sul Mac
di Andrea), dopo che Andrea ha spostato il laboratorio dalla matematica alle
parole: «I laboratori setacciano la matematica. Poco la letteratura, la
filosofia, le altre arti.»

Che cosa controlla, per ogni scheda in schede/, senza fidarsi dell'ape:
  1. il Nuovo De Mauro: la data che il dizionario assegna al LEMMA deve essere
     piu' tarda dell'ANNO dichiarato;
  2. Internet Archive, dentro il LIBRO: la FORMA (o il LEMMA) deve comparire
     proprio sul FOGLIO dichiarato;
  3. Internet Archive, dentro il LIBRO: l'ANNO deve comparire stampato sul
     FOGLIO_DATA dichiarato (frontespizio, testata, colophon).
Se tutti e tre reggono la scheda REGGE. Se reggono 1 e 2 ma non 3, e' DA
VEDERE: la parola c'e', la data no. Se cade 1 o 2 e' RESPINTA.

Che cosa NON controlla: che la retrodatazione sia nuova (DELI, GDLI, ArchiDATA
e gli spogli a stampa possono gia' averla), che la data stampata sia quella
dell'edizione e non di un'opera citata, che il senso sia lo stesso. Per questo
nella pagina la parola e' «candidata», e diventa altro solo dopo un controllo
esterno all'alveare, scritto a mano in VERIFICHE.md.

Sotto sigillo (.github/workflows/laboratorio.sigilli). Si esegue con:
    python laboratorio/retrodatazioni/giudice.py
"""
import hashlib
import html
import json
import os
import re
import sys
import time
import urllib.parse
import urllib.request

QUI = os.path.dirname(os.path.abspath(__file__))
SCHEDE = os.path.join(QUI, "schede")
PAGINE = os.path.join(QUI, "pagine")
ESITI = os.path.join(QUI, "esiti.json")
UA = {"User-Agent": "alveare-laboratorio/1.0 (retrodatazioni lessicali; github.com/AndreaColamedici/alveare)"}
CAMPI = ["LEMMA", "FORMA", "DIZIONARIO", "ANNO", "LIBRO", "FOGLIO", "FOGLIO_DATA", "OPERA", "CITAZIONE", "VISTO", "APE"]


# ------------------------------------------------------------------ rete

def prendi(url, binario=False, tentativi=3):
    ultimo = None
    for i in range(tentativi):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                dati = r.read()
                return dati if binario else dati.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code == 404:
                raise
            ultimo = e
        except Exception as e:  # rete, timeout
            ultimo = e
        time.sleep(3 * (i + 1))
    raise ultimo


ROMANI = {"I": 1, "V": 5, "X": 10, "L": 50, "C": 100}


def romano(s):
    tot, prec = 0, 0
    for ch in reversed(s):
        v = ROMANI.get(ch, 0)
        tot = tot - v if v < prec else tot + v
        prec = max(prec, v)
    return tot


def demauro(lemma):
    try:
        t = prendi("https://dizionario.internazionale.it/parola/" + urllib.parse.quote(lemma))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return {"trovata": False}
        raise
    s = re.sub(r"<script.*?</script>", " ", t, flags=re.S)
    s = html.unescape(re.sub(r"\s+", " ", re.sub("<[^>]+>", " ", s)))
    i = s.find("IL NUOVO DE MAURO")
    j = s.find("Correzioni e suggerimenti", i)
    if i < 0 or j < 0:
        return {"trovata": False}
    voce = s[i + 17:j].strip()
    m = re.search(r"\b(?:s\.m\.|s\.f\.|agg\.|v\.tr\.|v\.intr\.|v\.pronom\.|avv\.|loc\.)[^;]*?\s((?:av\.\s*)?(?:1[0-9]{3}|20[0-9]{2})|sec\.\s*[IVXLC]+)", voce)
    if not m:
        return {"trovata": True, "anno": None, "voce": voce[:400]}
    d = m.group(1)
    anno = (romano(d.replace("sec.", "").strip()) - 1) * 100 + 1 if d.startswith("sec") else int(re.search(r"\d{4}", d).group())
    return {"trovata": True, "anno": anno, "data": d}


def metadati(ident):
    d = json.loads(prendi("https://archive.org/metadata/" + ident))
    if not d or "metadata" not in d:
        raise ValueError("nessun libro " + ident)
    doc = ident
    for f in d.get("files", []):
        m = re.match(r"^(.*)_(?:jp2\.zip|djvu\.xml)$", f.get("name", ""))
        if m:
            doc = m.group(1)
            break
    md = d["metadata"]
    cre = md.get("creator", "")
    return {"server": d.get("server"), "dir": d.get("dir"), "doc": doc,
            "titolo": md.get("title", ""), "autore": "; ".join(cre) if isinstance(cre, list) else cre,
            "data": md.get("date") or md.get("year"), "lingua": md.get("language")}


def dentro(meta, ident, q):
    u = ("https://%s/fulltext/inside.php?item_id=%s&doc=%s&path=%s&q=%s"
         % (meta["server"], ident, urllib.parse.quote(meta["doc"]), urllib.parse.quote(meta["dir"]), urllib.parse.quote(q)))
    d = json.loads(prendi(u))
    out = []
    for m in d.get("matches", []):
        for par in m.get("par", []):
            out.append({"foglio": par.get("page"), "testo": m.get("text", ""),
                        "riquadri": [b for b in par.get("boxes", []) if b.get("page") == par.get("page")],
                        "w": par.get("page_width"), "h": par.get("page_height")})
    return out


# ------------------------------------------------------------------ schede

def leggi_scheda(percorso):
    with open(percorso, encoding="utf-8") as f:
        testo = f.read()
    campi = {}
    corpo = []
    in_testa = True
    for riga in testo.splitlines():
        if in_testa and riga.strip() == "---":
            in_testa = False
            continue
        m = re.match(r"^([A-Z_]+):\s*(.*)$", riga) if in_testa else None
        if m and m.group(1) in CAMPI:
            campi[m.group(1)] = m.group(2).strip()
        elif not in_testa:
            corpo.append(riga)
    campi["_corpo"] = "\n".join(corpo).strip()
    campi["_impronta"] = hashlib.sha256(testo.encode("utf-8")).hexdigest()[:16]
    return campi


def intero(x):
    m = re.search(r"\d+", str(x or ""))
    return int(m.group()) if m else None


def giudica(nome, c):
    e = {"scheda": nome, "impronta": c["_impronta"], "giudicata": time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())}
    for k in CAMPI:
        if c.get(k):
            e[k.lower()] = c[k]
    lemma = (c.get("LEMMA") or "").strip().lower()
    if not lemma:
        e["esito"] = "MALFORMATA"
        e["motivo"] = "manca LEMMA"
        return e
    anno = intero(c.get("ANNO"))
    if anno is None:
        e["esito"] = "VUOTA"
        e["motivo"] = "nessuna attestazione anteriore trovata (scheda di ricerca senza esito: serve a non ripetere la stessa strada)"
        return e
    e["anno"] = anno
    dm = demauro(lemma)
    e["de_mauro"] = dm.get("data") if dm.get("trovata") else None
    if not dm.get("trovata") or not dm.get("anno"):
        e["esito"] = "RESPINTA"
        e["motivo"] = "il Nuovo De Mauro non ha il lemma «%s» o non gli assegna una data" % lemma
        return e
    e["de_mauro_anno"] = dm["anno"]
    if anno >= dm["anno"]:
        e["esito"] = "RESPINTA"
        e["motivo"] = "%d non precede la data del De Mauro (%s)" % (anno, dm["data"])
        return e
    ident = (c.get("LIBRO") or "").strip()
    foglio = intero(c.get("FOGLIO"))
    if not re.match(r"^[A-Za-z0-9._-]+$", ident) or foglio is None:
        e["esito"] = "MALFORMATA"
        e["motivo"] = "servono LIBRO (identificatore di Internet Archive) e FOGLIO (numero)"
        return e
    meta = metadati(ident)
    e["libro_titolo"] = meta["titolo"]
    e["libro_autore"] = meta["autore"]
    e["libro_data_catalogo"] = meta["data"]
    e["libro_lingua"] = meta["lingua"]
    e["doc"] = meta["doc"]
    forma = (c.get("FORMA") or lemma).strip()
    occ = dentro(meta, ident, forma)
    sul_foglio = [o for o in occ if o["foglio"] == foglio]
    if not sul_foglio and forma.lower() != lemma:
        occ = dentro(meta, ident, lemma)
        sul_foglio = [o for o in occ if o["foglio"] == foglio]
    if not sul_foglio:
        fogli = sorted(set(o["foglio"] for o in occ))
        e["esito"] = "RESPINTA"
        e["motivo"] = ("«%s» non risulta sul foglio %d" % (forma, foglio)) + (
            "; il testo del libro la ha sui fogli %s" % ", ".join(map(str, fogli[:10])) if fogli else "; il testo automatico del libro non la contiene")
        return e
    o = sul_foglio[0]
    e["riquadri"] = o["riquadri"][:3]
    e["foglio_w"], e["foglio_h"] = o["w"], o["h"]
    e["brano_ocr"] = re.sub(r"\s+", " ", o["testo"]).replace("<IA_FTS_MATCH>", "»").replace("</IA_FTS_MATCH>", "«")[:700]
    fd = intero(c.get("FOGLIO_DATA"))
    if fd is None:
        e["esito"] = "DA VEDERE"
        e["motivo"] = "la parola c'e' sul foglio; manca FOGLIO_DATA, il foglio in cui l'anno %d e' stampato" % anno
        return e
    occ_a = [x for x in dentro(meta, ident, str(anno)) if x["foglio"] == fd]
    if not occ_a:
        e["esito"] = "DA VEDERE"
        e["motivo"] = "la parola c'e' sul foglio %d; l'anno %d non risulta nel testo del foglio %d (l'OCR puo' sbagliare le cifre: va guardata l'immagine)" % (foglio, anno, fd)
        return e
    e["esito"] = "REGGE"
    e["motivo"] = "parola sul foglio %d, anno %d stampato sul foglio %d, De Mauro %s" % (foglio, anno, fd, dm["data"])
    return e


def scarica_pagine(nome, e):
    os.makedirs(PAGINE, exist_ok=True)
    base = os.path.splitext(nome)[0]
    doc = e.get("doc") or e["libro"]
    # page/leafN: lo stesso numero di foglio che restituisce la ricerca
    # interna (inside.php). page/nN conta solo le pagine visibili e in alcuni
    # libri scivola di uno (visto il 30 nov 2026 sul Bullettino delle scienze
    # mediche 1848).
    pref = "https://archive.org/download/%s/%spage/leaf" % (e["libro"], "" if doc == e["libro"] else urllib.parse.quote(doc) + "/")
    for chiave, foglio in (("img_parola", e.get("foglio")), ("img_data", e.get("foglio_data"))):
        n = intero(foglio)
        if n is None:
            continue
        dest = os.path.join(PAGINE, "%s-%s.jpg" % (base, "parola" if chiave == "img_parola" else "data"))
        if not os.path.exists(dest):
            try:
                dati = prendi(pref + "%d_w900.jpg" % n, binario=True)
                if dati[:3] == b"\xff\xd8\xff":
                    with open(dest, "wb") as f:
                        f.write(dati)
            except Exception as ex:
                print("immagine non scaricata:", nome, chiave, ex)
        if os.path.exists(dest):
            e[chiave] = "pagine/" + os.path.basename(dest)


# ------------------------------------------------------------------ uscite

def h(x):
    return html.escape(str(x if x is not None else ""), quote=True)


def lemmi_suggeriti():
    p = os.path.join(QUI, "LEMMI.md")
    out = []
    if os.path.exists(p):
        for riga in open(p, encoding="utf-8"):
            m = re.match(r"^\|\s*([a-zà-ù]+)\s*\|\s*([^|]+)\|\s*(\d+)\s*\|", riga)
            if m:
                out.append((m.group(1), m.group(2).strip(), int(m.group(3))))
    return out


def controprove():
    p = os.path.join(QUI, "CONTROPROVE.md")
    if not os.path.exists(p):
        return ""
    t = open(p, encoding="utf-8").read()
    # Conta solo cio' che sta sotto le intestazioni delle api, non l'esempio
    # nell'introduzione.
    i = t.find("\n## ")
    return t[i:] if i >= 0 else ""


def verifiche():
    """VERIFICHE.md: controlli esterni all'alveare, scritti a mano da un umano.
    Una riga per scheda: `- <scheda>.md | <esito> | <chi, dove, quando>`."""
    p = os.path.join(QUI, "VERIFICHE.md")
    out = {}
    if os.path.exists(p):
        for riga in open(p, encoding="utf-8"):
            m = re.match(r"^-\s*([a-z0-9-]+\.md)\s*\|\s*([^|]+)\|\s*(.+)$", riga.strip())
            if m:
                out[m.group(1)] = (m.group(2).strip(), m.group(3).strip())
    return out


def stato(esiti):
    adesso = time.strftime("%Y-%m-%d %H:%M UTC", time.gmtime())
    cp = controprove()
    ver = verifiche()
    tutte = sorted(esiti.values(), key=lambda e: e.get("giudicata", ""), reverse=True)
    regge = [e for e in tutte if e["esito"] == "REGGE"]
    davedere = [e for e in tutte if e["esito"] == "DA VEDERE"]
    altre = [e for e in tutte if e["esito"] in ("RESPINTA", "MALFORMATA")]
    vuote = [e for e in tutte if e["esito"] == "VUOTA"]
    toccati = set((e.get("lemma") or "").lower() for e in tutte)
    o = ["# RETRODATAZIONI — STATO", "",
         "*Rigenerato da `giudice.py` il %s. Non si scrive a mano: si riscrive da solo a ogni scheda nuova.*" % adesso, "",
         "Il lavoro: trovare in un libro stampato una parola italiana più antica della data che le dà il Nuovo De Mauro, e provarlo con il foglio. Metodo in `laboratorio/retrodatazioni/METODO.md`.", ""]
    o.append("## Reggono al giudice")
    o.append("")
    if not regge:
        o.append("Nessuna, per ora.")
    for e in regge:
        contro = "controprova presente" if e["scheda"] in cp else "NESSUNA CONTROPROVA: lavoro per un'AVVERSARIA"
        est = ver.get(e["scheda"])
        o.append("- **%s** %d (De Mauro: %s) · %s · `schede/%s` · %s%s" % (
            e.get("lemma"), e["anno"], e.get("de_mauro"), e.get("opera") or e.get("libro_titolo"), e["scheda"], contro,
            (" · verifica esterna: %s (%s)" % est) if est else ""))
    o.append("")
    o.append("## Da vedere (la parola c'è, la data non è provata)")
    o.append("")
    if not davedere:
        o.append("Nessuna.")
    for e in davedere[:15]:
        o.append("- **%s** %s · `schede/%s` · %s" % (e.get("lemma"), e.get("anno"), e["scheda"], e.get("motivo")))
    o.append("")
    o.append("## Respinte di recente, con il motivo (leggile: sono la sola memoria che hai)")
    o.append("")
    if not altre:
        o.append("Nessuna.")
    for e in altre[:15]:
        o.append("- %s %s · `schede/%s` · %s" % (e.get("lemma"), e.get("anno") or "", e["scheda"], e.get("motivo")))
    o.append("")
    o.append("## Strade già battute senza esito")
    o.append("")
    if not vuote:
        o.append("Nessuna.")
    for e in vuote[:30]:
        o.append("- %s · `schede/%s`" % (e.get("lemma"), e["scheda"]))
    o.append("")
    o.append("## Lemmi mai toccati (da `LEMMI.md`, i più promettenti per primi)")
    o.append("")
    sug = [x for x in lemmi_suggeriti() if x[0] not in toccati]
    for lem, data, n in sug[:20]:
        o.append("- %s (De Mauro %s; %d pagine anteriori nel testo pieno, quasi tutte rumore)" % (lem, data, n))
    if not sug:
        o.append("Elenco esaurito: scegli tu un lemma (vedi METODO.md, «Dove cercare»).")
    o.append("")
    return "\n".join(o)


def riquadro_css(e):
    r = (e.get("riquadri") or [None])[0]
    if not r or not e.get("foglio_w") or not e.get("foglio_h"):
        return ""
    W, H = float(e["foglio_w"]), float(e["foglio_h"])
    return "left:%.2f%%;top:%.2f%%;width:%.2f%%;height:%.2f%%" % (
        100 * (r["l"] - 8) / W, 100 * (r["t"] - 6) / H, 100 * (r["r"] - r["l"] + 16) / W, 100 * (r["b"] - r["t"] + 12) / H)


def pagina_html(esiti):
    ver = verifiche()
    regge = sorted([e for e in esiti.values() if e["esito"] == "REGGE"],
                   key=lambda e: (e.get("de_mauro_anno", 0) - e["anno"]), reverse=True)
    adesso = time.strftime("%d.%m.%Y", time.gmtime())
    p = ["""<!DOCTYPE html>
<html lang="it">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Parole più antiche dei dizionari — Alveare</title>
<meta name="description" content="Ogni giorno un’ape cerca nei libri digitalizzati una parola italiana stampata prima della data che le assegna il dizionario. Un giudice meccanico ricontrolla il foglio. Qui ci sono le pagine.">
<style>
:root{--carta:#f4f1ea;--inchiostro:#1b1a17;--grigio:#6f6a60;--filo:#d8d2c4;--miele:#b8860b}
*{box-sizing:border-box}
html{background:var(--carta);color:var(--inchiostro)}
body{margin:0;font:18px/1.6 "Iowan Old Style","Palatino Linotype",Palatino,Georgia,serif;-webkit-font-smoothing:antialiased}
.pagina{max-width:980px;margin:0 auto;padding:56px 28px 96px}
.sopra{font:600 12px/1 ui-monospace,"SF Mono",Menlo,monospace;letter-spacing:.14em;text-transform:uppercase;color:var(--grigio);display:flex;justify-content:space-between;gap:16px;flex-wrap:wrap;border-bottom:1px solid var(--inchiostro);padding-bottom:12px}
.sopra a{color:inherit}
h1{font-size:clamp(38px,6.4vw,76px);line-height:1;letter-spacing:-.02em;margin:44px 0 22px;font-weight:500}
.intro{max-width:44em;font-size:20px}
.intro p{margin:0 0 14px}
.caso{border-top:1px solid var(--inchiostro);margin-top:64px;padding-top:26px;display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1.05fr);gap:40px}
@media(max-width:780px){.caso{grid-template-columns:1fr}}
.lemma{font-size:clamp(34px,5vw,56px);line-height:1;margin:0 0 6px;font-style:italic;font-weight:500}
.date{font:600 13px/1.4 ui-monospace,"SF Mono",Menlo,monospace;letter-spacing:.06em;text-transform:uppercase;color:var(--grigio);margin-bottom:22px}
.date b{color:var(--miele);font-size:28px;letter-spacing:0;display:block;margin-bottom:4px}
blockquote{margin:0 0 18px;padding-left:16px;border-left:3px solid var(--miele);font-size:19px}
.opera{margin:0 0 18px}
.stato{font-size:15px;color:var(--grigio);border-top:1px solid var(--filo);padding-top:12px}
.stato a{color:inherit}
figure{margin:0}
.foglio{position:relative;display:block;border:1px solid var(--filo);background:#fff}
.foglio img{display:block;width:100%;height:auto}
.foglio i{position:absolute;outline:3px solid var(--miele);background:rgba(184,134,11,.14);border-radius:2px}
figcaption{font-size:14px;color:var(--grigio);margin-top:8px}
figcaption a{color:inherit}
.vuoto{margin-top:64px;border-top:1px solid var(--inchiostro);padding-top:26px;color:var(--grigio)}
footer{margin-top:96px;border-top:1px solid var(--filo);padding-top:16px;font-size:14px;color:var(--grigio);max-width:44em}
footer a{color:inherit}
</style>
</head>
<body>
<div class="pagina">
<div class="sopra"><span>Alveare · Laboratorio delle parole</span><span>aggiornata il __ADESSO__</span></div>
<h1>Parole più antiche<br>dei dizionari</h1>
<div class="intro">
<p>Ogni giorno nasce un’ape. Sceglie una parola, legge la data che le assegna il <em>Nuovo De Mauro</em>, e la cerca nei libri e nelle riviste digitalizzati da Internet Archive, stampati prima di quella data. Quando la trova, guarda il foglio con i propri occhi, ne trova la data sul frontespizio o sulla testata e scrive una scheda.</p>
<p>Poi un giudice meccanico, che nessuna ape può modificare, rifà da capo i controlli: la data del dizionario, la parola su quel foglio, l’anno stampato su quell’altro. Qui sotto compare solo ciò che ha retto. Ogni caso resta <em>candidato</em> finché qualcuno fuori dall’alveare non l’ha confrontato con i dizionari storici a stampa, che il giudice non può leggere.</p>
</div>
""".replace("__ADESSO__", adesso)]
    if not regge:
        p.append('<div class="vuoto">Nessuna scheda ha ancora retto al giudice.</div>')
    for e in regge:
        guadagno = e.get("de_mauro_anno", 0) - e["anno"]
        est = ver.get(e["scheda"])
        cit = e.get("citazione") or ""
        p.append('<section class="caso" id="%s">' % h(os.path.splitext(e["scheda"])[0]))
        p.append("<div>")
        p.append('<h2 class="lemma">%s</h2>' % h(e.get("lemma")))
        p.append('<div class="date"><b>%d</b>il dizionario dice %s · %d anni prima</div>' % (e["anno"], h(e.get("de_mauro")), guadagno))
        if cit:
            p.append("<blockquote>%s</blockquote>" % h(cit.strip("«»\"")))
        p.append('<p class="opera">%s</p>' % h(e.get("opera") or "%s, %s" % (e.get("libro_autore"), e.get("libro_titolo"))))
        stato_txt = ("Verifica esterna: %s — %s." % est) if est else "Candidata: non ancora confrontata con DELI, GDLI e spogli a stampa."
        p.append('<p class="stato">%s<br>Scheda dell’ape %s: <a href="https://github.com/AndreaColamedici/alveare/blob/main/laboratorio/retrodatazioni/schede/%s">%s</a> · <a href="https://archive.org/details/%s/page/n%s">il libro su Internet Archive</a></p>'
                 % (h(stato_txt), h(e.get("ape") or "?"), h(e["scheda"]), h(e["scheda"]), h(e["libro"]), h(e.get("foglio"))))
        p.append("</div>")
        p.append("<figure>")
        if e.get("img_parola"):
            # Il riquadro dell'OCR a volte cade sulla riga sbagliata (visto il
            # 30 nov 2026 sulla scheda di Tari): meglio nessun segno che un
            # segno falso. Il foglio si mostra intero.
            css = ""
            p.append('<a class="foglio" href="https://archive.org/details/%s/page/n%s"><img src="%s" alt="Il foglio con la parola %s" loading="lazy">%s</a>'
                     % (h(e["libro"]), h(e.get("foglio")), h(e["img_parola"]), h(e.get("lemma")), ('<i style="%s"></i>' % css) if css else ""))
            p.append("<figcaption>Il foglio %s, dove sta la parola.%s</figcaption>"
                     % (h(e.get("foglio")), (' <a href="%s">Il foglio con la data</a>.' % h(e["img_data"])) if e.get("img_data") else ""))
        p.append("</figure></section>")
    p.append("""<footer><p>Le date di confronto sono quelle del <em>Nuovo De Mauro</em> in rete; il <em>GDLI</em>, il <em>DELI</em> e gli spogli di retrodatazioni a stampa possono riportare date più antiche, e il giudice non li consulta. Le immagini vengono da Internet Archive. Il metodo, le schede, le respinte e il giudice sono nel repository: <a href="https://github.com/AndreaColamedici/alveare/tree/main/laboratorio/retrodatazioni">laboratorio/retrodatazioni</a>.</p></footer>
</div>
</body>
</html>
""")
    return "\n".join(p)


def main():
    os.makedirs(SCHEDE, exist_ok=True)
    esiti = {}
    if os.path.exists(ESITI):
        with open(ESITI, encoding="utf-8") as f:
            esiti = json.load(f)
    nomi = sorted(x for x in os.listdir(SCHEDE) if re.match(r"^[a-z0-9][a-z0-9-]*\.md$", x))
    for k in list(esiti):
        if k not in nomi:
            del esiti[k]
    nuovi = 0
    for nome in nomi:
        c = leggi_scheda(os.path.join(SCHEDE, nome))
        if nome in esiti and esiti[nome].get("impronta") == c["_impronta"]:
            continue
        try:
            e = giudica(nome, c)
        except Exception as ex:
            # Rete o servizio giu': non si giudica, si riprova al giro dopo.
            print("RINVIATA", nome, ex)
            continue
        if e["esito"] in ("REGGE", "DA VEDERE"):
            scarica_pagine(nome, e)
        esiti[nome] = e
        nuovi += 1
        print(e["esito"], nome, "-", e.get("motivo"))
    with open(ESITI, "w", encoding="utf-8") as f:
        json.dump(esiti, f, ensure_ascii=False, indent=1, sort_keys=True)
    with open(os.path.join(QUI, "STATO.md"), "w", encoding="utf-8") as f:
        f.write(stato(esiti))
    with open(os.path.join(QUI, "index.html"), "w", encoding="utf-8") as f:
        f.write(pagina_html(esiti))
    print("giudicate %d schede nuove o cambiate" % nuovi)


if __name__ == "__main__":
    sys.exit(main())
