#!/usr/bin/env python3
"""Sammelstelle: ein GitHub-Projekt mit einer Karte je Plugin.

python3 projekt.py              legt es beim ersten Mal an, danach frischt es die Karten auf
python3 projekt.py repo.json    dasselbe mit der Liste aus dieser Datei (so ruft liste.sh es nach jedem Hochladen auf)

Die Plugins kommen aus der gemeinsamen Liste (repo.json in PluginControl). Eigene Karten bleiben unberuehrt,
geloescht wird nie etwas.
"""
import json
import re
import subprocess
import sys

USER = "Reblys90"
TITLE = "Plugins von Reblys"
# Plugins von anderen, die Reblys einbindet: nur Karte und Link zum Original, sie kommen nicht in die Dalamud-Adresse
FOREIGN = [
    {"id": "YesAlready", "name": "YesAlready", "repo": "https://github.com/PunishXIV/YesAlready",
     "de": "Bestätigt Abfragen im Spiel automatisch. In Plugin Control ein- und ausschaltbar, mit Pause.",
     "en": "Confirms in-game prompts automatically. Can be switched on, off and paused in Plugin Control."},
]
ADDRESS = f"https://raw.githubusercontent.com/{USER}/PluginControl/main/repo.json"


def gh(*args, need=True):
    run = subprocess.run(["gh", *args], capture_output=True, text=True, encoding="utf-8")
    if run.returncode == 0:
        return run.stdout
    if need:
        sys.exit(f"GitHub: {run.stderr.strip()}")
    print(f"Hinweis: {run.stderr.strip()}")
    return None


def side(text, lang):
    # "deutsch / englisch", bei mehreren Schraegstrichen gilt der in der Mitte
    cuts = [m.start() for m in re.finditer(" / ", text)]
    if not cuts:
        return text
    cut = min(cuts, key=lambda c: abs(c - len(text) / 2))
    return (text[:cut], text[cut + 3:])[lang]


status = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, encoding="utf-8")
if status.returncode != 0:
    sys.exit("Erst bei GitHub anmelden: gh auth login")
if "'project'" not in status.stdout + status.stderr:
    print("GitHub fragt einmalig nach der Erlaubnis fuer Projekte. Bitte im Browser bestaetigen.", flush=True)
    if subprocess.run(["gh", "auth", "refresh", "-h", "github.com", "-s", "project"]).returncode != 0:
        sys.exit("Ohne diese Erlaubnis geht es nicht, nichts geaendert.")

if len(sys.argv) > 1:
    with open(sys.argv[1], encoding="utf-8-sig") as file:
        plugins = json.load(file)
else:
    plugins = json.loads(gh("api", "-H", "Accept: application/vnd.github.raw+json", f"repos/{USER}/PluginControl/contents/repo.json").lstrip("\ufeff"))

found = json.loads(gh("project", "list", "--owner", USER, "--limit", "200", "--format", "json"))["projects"]
project = next((p for p in found if p["title"] == TITLE), None)
if project is None:
    project = json.loads(gh("project", "create", "--owner", USER, "--title", TITLE, "--format", "json"))
    print("Projekt angelegt.")
number = str(project["number"])

lines = [f"- **[{p['Name']}]({p['RepoUrl']})**: {side(p.get('Punchline', ''), 0)}" for p in plugins]
readme = "\n".join(["Alle Plugins über eine Adresse in Dalamud / all plugins with one address in Dalamud:", "", "```", ADDRESS, "```", "", *lines,
                    "", "**Eingebunden, von anderen Entwicklern / integrated, by other developers**", "",
                    *[f"- **[{f['name']}]({f['repo']})**: {f['de']}" for f in FOREIGN]])
gh("project", "edit", number, "--owner", USER, "--visibility", "PUBLIC", "--readme", readme,
   "--description", "Alle Dalamud-Plugins von Reblys / all Dalamud plugins by Reblys")

items = json.loads(gh("project", "item-list", number, "--owner", USER, "--limit", "1000", "--format", "json"))["items"]
cards = {}
for item in items:
    content = item.get("content") or {}
    mark = re.search(r"<!-- plugin:(\w+) -->", content.get("body") or "")
    if mark and content.get("id"):
        cards[mark[1]] = content


def put(key, title, body, repo=None):
    body += f"\n\n<!-- plugin:{key} -->"
    card = cards.get(key)
    if card is None:
        gh("project", "item-create", number, "--owner", USER, "--title", title, "--body", body)
        if repo:
            gh("project", "link", number, "--owner", USER, "--repo", repo, need=False)
        print(f"Neue Karte: {title}")
    elif card.get("title") != title or (card.get("body") or "").replace("\r\n", "\n").strip() != body:
        gh("project", "item-edit", "--id", card["id"], "--title", title, "--body", body)
        print(f"Aufgefrischt: {title}")
    else:
        print(f"Passt schon: {title}")


for p in plugins:
    version = ".".join(p["AssemblyVersion"].split(".")[:3])  # die 4. Stelle wird nirgends gezeigt
    text = p.get("Punchline", "")
    put(p["InternalName"], f"{p['Name']} {version}",
        "\n".join([side(text, 0), "", side(text, 1), "", f"**Repo:** {p['RepoUrl']}", f"**Version:** {version}, Dalamud-API {p.get('DalamudApiLevel', '?')}"]),
        f"{USER}/{p['RepoUrl'].rstrip('/').split('/')[-1]}")

for f in FOREIGN:
    put(f["id"], f"{f['name']} (eingebunden)",
        "\n".join([f["de"], "", f["en"], "", f"**Original:** {f['repo']}", "Von einem anderen Entwickler, Installation und Hilfe dort. / By another developer, install and support there."]))

print(f"Fertig: {project['url']}")
