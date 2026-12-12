"""Construit index.html : la liste des pages .html à la racine du dépôt.
Lancé automatiquement par GitHub Actions (.github/workflows/index.yml)."""
import html, re, subprocess
from pathlib import Path
from datetime import datetime

MOIS = ["janvier", "février", "mars", "avril", "mai", "juin", "juillet", "août",
        "septembre", "octobre", "novembre", "décembre"]
racine = Path(__file__).resolve().parents[2]

def titre(p):
    m = re.search(r"<title>(.*?)</title>", p.read_text(encoding="utf-8", errors="ignore"), re.S | re.I)
    return html.unescape(m.group(1)).strip() if m else p.stem.replace("-", " ").capitalize()

def date(p):
    out = subprocess.run(["git", "log", "-1", "--format=%cI", "--", p.name], cwd=racine,
                         capture_output=True, text=True).stdout.strip()
    return datetime.fromisoformat(out) if out else datetime.fromtimestamp(p.stat().st_mtime)

pages = sorted((p for p in racine.glob("*.html") if p.name != "index.html"),
               key=date, reverse=True)
cartes = "\n".join(
    f'''  <a class="carte" href="{html.escape(p.name)}">
    <span class="t">{html.escape(titre(p))}</span>
    <span class="d">Mis à jour le {d.day} {MOIS[d.month - 1]} {d.year}</span>
  </a>''' for p in pages for d in [date(p)])

page = f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Activités — Pascal Lapalme</title>
<link href="https://fonts.googleapis.com/css2?family=Viga&family=Noto+Sans:wght@400;600&display=swap" rel="stylesheet">
<style>
:root{{--bleu:#3F6DB8;--rouge:#A0262B;--bord:#E2E6EF}}
body{{margin:0;font-family:'Noto Sans',sans-serif;background:#F5F6FA;color:#141519}}
header{{background:#fff;border-bottom:4px solid transparent;border-image:linear-gradient(90deg,var(--bleu),var(--rouge)) 1;padding:18px 28px}}
h1{{font-family:'Viga';font-weight:400;font-size:30px;margin:0}}
main{{max-width:900px;margin:28px auto;padding:0 16px;display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:16px}}
.carte{{display:flex;flex-direction:column;gap:8px;background:#fff;border:2px solid var(--bord);border-radius:16px;padding:18px 20px;text-decoration:none;color:inherit;transition:border-color .15s,transform .15s}}
.carte:hover{{border-color:var(--bleu);transform:translateY(-2px)}}
.t{{font-family:'Viga';font-size:20px;color:var(--bleu)}}
.d{{font-size:14px;color:#6B7280}}
footer{{text-align:center;color:#9AA3B5;font-size:13px;margin:10px 0 30px}}
</style>
</head>
<body>
<header><h1>Activités</h1></header>
<main>
{cartes}
</main>
<footer>{len(pages)} activité{"s" if len(pages) > 1 else ""} — liste mise à jour automatiquement</footer>
</body>
</html>
'''
(racine / "index.html").write_text(page, encoding="utf-8")
print(f"index.html : {len(pages)} pages")
