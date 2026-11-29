# -*- coding: utf-8 -*-
"""esegui.py -- esegue i tentativi nuovi e li fa giudicare dal verificatore.

Per ogni file laboratorio/problemi/<problema>/tentativi/*.py che non ha ancora
un esito (la chiave e' lo sha256 del contenuto), lo esegue in gabbia: un
container senza rete, con disco in sola lettura, tempo e memoria limitati.
Il tentativo riceve:

    LAB_BERSAGLIO   il bersaglio, in JSON (i parametri del problema)
    LAB_TEMPO       i secondi che ha a disposizione
    LAB_CPU         i core che puo' usare
    LAB_USCITA      il percorso del file in cui scrivere la soluzione

e puo' riscrivere LAB_USCITA ogni volta che migliora: conta l'ultima versione
che si trova sul disco quando il programma finisce o viene fermato.

Questo script NON ha il permesso di scrivere nel repository: gira in un job
con il token in sola lettura. Produce risultati.json e le soluzioni, che il
job successivo (registra.py) valida e deposita.

Sotto sigillo. Ape nata fuori dal container, 29 novembre 2026.
"""
import argparse
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import comune  # noqa: E402

IMMAGINE = "alveare-laboratorio"
MAX_SOLUZIONE = 5 * 1024 * 1024
MAX_TENTATIVO = 200 * 1024


def tentativi_nuovi():
    out = []
    for pid in comune.elenco_problemi():
        gia = set(e.get("sha") for e in comune.leggi_esiti(pid))
        cartella = os.path.join(comune.PROBLEMI, pid, "tentativi")
        if not os.path.isdir(cartella):
            continue
        for nome in sorted(os.listdir(cartella)):
            if not nome.endswith(".py"):
                continue
            percorso = os.path.join(cartella, nome)
            sha = comune.sha_file(percorso)
            if sha in gia:
                continue
            out.append((os.path.getmtime(percorso), pid, nome, percorso, sha))
    out.sort()
    return [(pid, nome, percorso, sha) for _, pid, nome, percorso, sha in out]


def esegui_in_gabbia(percorso, ambiente, tempo, gabbia, lavoro):
    """Restituisce (codice_uscita, coda_stderr, durata, fermato)."""
    uscita_dir = os.path.join(lavoro, "esito")
    os.makedirs(uscita_dir, exist_ok=True)
    os.chmod(uscita_dir, 0o777)
    limite = tempo + 45
    inizio = time.time()
    fermato = False
    if gabbia == "docker":
        nome = "lab-" + str(os.getpid()) + "-" + str(int(inizio))
        cmd = ["docker", "run", "--rm", "--name", nome,
               "--network", "none", "--read-only",
               "--cpus", ambiente["LAB_CPU"], "--memory", "12g", "--pids-limit", "512",
               "--tmpfs", "/tmp:rw,size=1g",
               "--user", "65534:65534",
               "-v", os.path.abspath(percorso) + ":/lab/tentativo.py:ro",
               "-v", uscita_dir + ":/lab/esito:rw",
               "-w", "/tmp"]
        amb = dict(ambiente)
        amb["LAB_USCITA"] = "/lab/esito/soluzione.txt"
        for k, v in amb.items():
            cmd += ["-e", k + "=" + v]
        cmd += [IMMAGINE, "python", "-u", "/lab/tentativo.py"]
        try:
            p = subprocess.run(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=limite)
            codice, err = p.returncode, p.stderr
        except subprocess.TimeoutExpired as e:
            fermato = True
            subprocess.run(["docker", "kill", nome], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
            codice, err = -9, (e.stderr or b"")
    else:
        # Senza gabbia: solo per le prove sul portatile di chi scrive il
        # laboratorio. Mai nell'Action.
        amb = dict(os.environ)
        amb.update(ambiente)
        amb["LAB_USCITA"] = os.path.join(uscita_dir, "soluzione.txt")
        try:
            p = subprocess.run([sys.executable, "-u", os.path.abspath(percorso)], cwd=lavoro, env=amb,
                               stdout=subprocess.DEVNULL, stderr=subprocess.PIPE, timeout=limite)
            codice, err = p.returncode, p.stderr
        except subprocess.TimeoutExpired as e:
            fermato = True
            codice, err = -9, (e.stderr or b"")
    durata = time.time() - inizio
    coda = (err or b"")[-1500:].decode("utf-8", "replace")
    return codice, coda, durata, fermato, os.path.join(uscita_dir, "soluzione.txt")


def giudica(pid, bersaglio, soluzione):
    """Chiama il verificatore del problema in un processo a parte."""
    verificatore = os.path.join(comune.PROBLEMI, pid, "verifica.py")
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
        json.dump(bersaglio, f)
        fb = f.name
    try:
        p = subprocess.run([sys.executable, verificatore, fb, soluzione],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=300)
        try:
            v = json.loads(p.stdout.decode("utf-8", "replace").strip().splitlines()[-1])
        except (ValueError, IndexError):
            return {"valido": False, "punteggio": None,
                    "dettaglio": "il verificatore non ha risposto: " + p.stderr.decode("utf-8", "replace")[-300:]}
        return {"valido": bool(v.get("valido")), "punteggio": v.get("punteggio"),
                "dettaglio": str(v.get("dettaglio", ""))[:600], "extra": v.get("extra")}
    except subprocess.TimeoutExpired:
        return {"valido": False, "punteggio": None, "dettaglio": "il verificatore ha superato i 300 secondi"}
    finally:
        os.unlink(fb)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--uscita", required=True)
    ap.add_argument("--gabbia", default="docker", choices=["docker", "nessuna"])
    ap.add_argument("--massimo", type=int, default=5)
    ap.add_argument("--tempo", type=int, default=0, help="forza i secondi per tentativo (prove)")
    args = ap.parse_args()

    os.makedirs(os.path.join(args.uscita, "soluzioni"), exist_ok=True)
    nuovi = tentativi_nuovi()
    print("tentativi senza esito: %d (ne eseguo al massimo %d)" % (len(nuovi), args.massimo))
    risultati = []
    for pid, nome, percorso, sha in nuovi[:args.massimo]:
        prob = comune.carica_problema(pid)
        campi = comune.intestazione(percorso)
        r = {"problema": pid, "tentativo": nome, "sha": sha,
             "ape": campi.get("APE", ""), "idea": campi.get("IDEA", ""),
             "bersaglio": campi.get("BERSAGLIO", ""),
             "quando": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
             "valido": False, "punteggio": None, "durata_s": 0, "dettaglio": "", "errore": ""}
        risultati.append(r)
        if os.path.getsize(percorso) > MAX_TENTATIVO:
            r["dettaglio"] = "il tentativo supera i 200 KB"
            continue
        bersaglio = prob.get("bersagli", {}).get(r["bersaglio"])
        if bersaglio is None:
            r["dettaglio"] = ("manca la riga '# BERSAGLIO: nome' o il nome non esiste. Bersagli validi: " +
                              ", ".join(sorted(prob.get("bersagli", {}))[:40]))
            continue
        tempo = args.tempo or int(bersaglio.get("tempo_s") or prob.get("tempo_s") or 900)
        ambiente = {"LAB_BERSAGLIO": json.dumps(bersaglio), "LAB_TEMPO": str(tempo), "LAB_CPU": "4"}
        lavoro = tempfile.mkdtemp(prefix="lab-")
        try:
            print("== %s/%s  bersaglio=%s  tempo=%ds" % (pid, nome, r["bersaglio"], tempo), flush=True)
            codice, coda, durata, fermato, sol = esegui_in_gabbia(percorso, ambiente, tempo, args.gabbia, lavoro)
            r["durata_s"] = round(durata, 1)
            r["errore"] = coda[-500:] if codice != 0 else ""
            if fermato:
                r["errore"] = ("fermato allo scadere del tempo (%d s + 45 di tolleranza). " % tempo) + r["errore"]
            if not os.path.isfile(sol):
                r["dettaglio"] = "nessuna soluzione scritta in LAB_USCITA (codice di uscita %s)" % codice
                continue
            if os.path.getsize(sol) > MAX_SOLUZIONE:
                r["dettaglio"] = "la soluzione supera i 5 MB"
                continue
            v = giudica(pid, bersaglio, sol)
            r["valido"] = v["valido"]
            r["punteggio"] = v["punteggio"]
            r["dettaglio"] = v["dettaglio"]
            if v.get("extra") is not None:
                r["extra"] = v["extra"]
            if v["valido"]:
                shutil.copyfile(sol, os.path.join(args.uscita, "soluzioni", sha + ".txt"))
            print("   valido=%s punteggio=%s %s" % (r["valido"], r["punteggio"], r["dettaglio"][:160]), flush=True)
        finally:
            shutil.rmtree(lavoro, ignore_errors=True)
    with open(os.path.join(args.uscita, "risultati.json"), "w", encoding="utf-8") as f:
        json.dump(risultati, f, ensure_ascii=False, indent=1)
    print("scritti %d risultati" % len(risultati))


if __name__ == "__main__":
    main()
