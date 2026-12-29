#!/usr/bin/env python3
"""Sammelstelle: ein GitHub-Projekt mit einer Karte je Plugin.

python3 projekt.py              legt es beim ersten Mal an, danach frischt es die Karten auf
python3 projekt.py repo.json    dasselbe mit der Liste aus dieser Datei (so ruft liste.sh es nach jedem Hochladen auf)

Die Plugins kommen aus der gemeinsamen Liste (repo.json in PluginControl), die eingebundenen von anderen aus fremde.json dort. Eigene Karten bleiben unberuehrt,
geloescht wird nur die Karte eines Partners, der ausgetragen wurde.
"""
import json
import pathlib
import re
import subprocess
import sys

USER = "Reblys90"
TITLE = "Plugins von Reblys"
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

def online(file):
    return json.loads(gh("api", "-H", "Accept: application/vnd.github.raw+json", f"repos/{USER}/PluginControl/contents/{file}").lstrip("\ufeff"))


if len(sys.argv) > 1:
    with open(sys.argv[1], encoding="utf-8-sig") as file:
        plugins = json.load(file)
else:
    plugins = online("repo.json")
# Plugins von anderen, die Reblys einbindet: nur Karte und Link zum Original, sie kommen nicht in die Dalamud-Adresse
foreign = pathlib.Path(__file__).resolve().parent / "fremde.json"
foreign = json.loads(foreign.read_text(encoding="utf-8")) if foreign.is_file() else online("fremde.json")
FOREIGN = [f for f in foreign["plugins"] if f.get("name") and f.get("repo")]
# ohne "repo" ist es kein Partner, das Tool kennt nur seine Schalter: eine fruehere Karte kommt weg
DROPPED = {f["internalName"] for f in foreign["plugins"] if not f.get("repo")}

found = json.loads(gh("project", "list", "--owner", USER, "--limit", "200", "--format", "json"))["projects"]
project = next((p for p in found if p["title"] == TITLE), None)
if project is None:
    project = json.loads(gh("project", "create", "--owner", USER, "--title", TITLE, "--format", "json"))
    print("Projekt angelegt.")
number = str(project["number"])

lines = [f"- **[{p['Name']}]({p['RepoUrl']})**: {side(p.get('Punchline', ''), 0)}" for p in plugins]
readme = "\n".join(["Alle Plugins über eine Adresse in Dalamud / all plugins with one address in Dalamud:", "", "```", ADDRESS, "```", "", *lines,
                    "", "**Eingebunden, von anderen Entwicklern / integrated, by other developers**", "",
                    *[f"- **[{f['name']}]({f['repo']})**: {f.get('de', '')}" for f in FOREIGN]])
gh("project", "edit", number, "--owner", USER, "--visibility", "PUBLIC", "--readme", readme,
   "--description", "Alle Dalamud-Plugins von Reblys / all Dalamud plugins by Reblys")



def load():
    return json.loads(gh("project", "item-list", number, "--owner", USER, "--limit", "1000", "--format", "json"))["items"]


def plugin_of(item):
    mark = re.search(r"<!-- plugin:(\w+) -->", (item.get("content") or {}).get("body") or "")
    return mark and mark[1]


cards = {plugin_of(i): i["content"] for i in load() if plugin_of(i) and i["content"].get("id")}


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
        "\n".join([side(text, 0), "", side(text, 1), "", f"**Repo:** {p['RepoUrl']}", f"**Version:** {version}, Dalamud-API {p.get('DalamudApiLevel', '?')}",
                   "", "**Adresse für Dalamud / Dalamud address:**", "```", ADDRESS, "```"]),
        f"{USER}/{p['RepoUrl'].rstrip('/').split('/')[-1]}")

for f in FOREIGN:
    address = ["**Adresse für Dalamud / Dalamud address:**", "```", f["address"], "```", ""] if f.get("address") else []
    put(f["internalName"], f"{f['name']} (eingebunden)",
        "\n".join([f.get("de", ""), "", f.get("en", ""), "", f"**Original:** {f['repo']}", "",
                   *address, "Von einem anderen Entwickler, Installation und Hilfe dort. / By another developer, install and support there."]))

# Spalte "Link" in der Tabelle: das Repo, bei fremden das Original. Klappt das nicht, bleiben die Karten trotzdem.
links = {p["InternalName"]: p["RepoUrl"] for p in plugins} | {f["internalName"]: f["repo"] for f in FOREIGN}


def link_field():
    answer = gh("project", "field-list", number, "--owner", USER, "--limit", "100", "--format", "json", need=False)
    if answer is None:
        return None
    field = next((f for f in json.loads(answer)["fields"] if f["name"] == "Link"), None)
    if field is None:
        answer = gh("project", "field-create", number, "--owner", USER, "--name", "Link", "--data-type", "TEXT", "--format", "json", need=False)
        field = json.loads(answer) if answer else None
        if field:
            print("Spalte Link angelegt")
    return field and field["id"]


items = load()
for item in [i for i in items if plugin_of(i) in DROPPED and i["content"].get("title", "").endswith("(eingebunden)")]:
    if gh("project", "item-delete", number, "--owner", USER, "--id", item["id"], need=False) is not None:
        print(f"Karte entfernt: {item['content']['title']}")
        items.remove(item)
field = link_field()
for item in items if field else []:
    link = links.get(plugin_of(item))
    if link and item.get("link") != link:
        if gh("project", "item-edit", "--id", item["id"], "--project-id", project["id"], "--field-id", field, "--text", link, need=False) is not None:
            print(f"Link gesetzt: {link}")

# Plugin Control steht immer ganz oben; ohne afterId heisst: an die erste Stelle
first = next((i for i in items if plugin_of(i) == "PluginControl"), None)
if first and items[0]["id"] != first["id"]:
    move = "mutation($p: ID!, $i: ID!) { updateProjectV2ItemPosition(input: {projectId: $p, itemId: $i}) { clientMutationId } }"
    if gh("api", "graphql", "-f", f"query={move}", "-f", f"p={project['id']}", "-f", f"i={first['id']}", need=False):
        print("Plugin Control nach oben gesetzt")

print(f"Fertig: {project['url']}")
