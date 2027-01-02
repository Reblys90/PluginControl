#!/usr/bin/env python3
"""Schreibt alle eigenen Plugins in eine gemeinsame repo.json, damit in Dalamud eine Adresse reicht,
und mit Link in die READMEs.

python3 sammeln.py GITHUBNAME [REPO ...]    genannte Repos kommen dazu, falls GitHub sie noch nicht auflistet
"""
import json
import pathlib
import re
import subprocess
import sys

if len(sys.argv) < 2:
    sys.exit(__doc__)
user, extra = sys.argv[1], sys.argv[2:]
own = "PluginControl"
path = pathlib.Path(__file__).resolve().parent / "repo.json"


def gh(*args):
    """Antwort von GitHub, None = gibt es nicht. Bei jedem anderen Fehler abbrechen, sonst fehlten Plugins in der Liste."""
    run = subprocess.run(["gh", "api", *args], capture_output=True, text=True, encoding="utf-8")
    if run.returncode == 0:
        return run.stdout
    if "HTTP 404" in run.stderr:
        return None
    sys.exit(f"GitHub: {run.stderr.strip()}")


repos, page = [], 1
while True:
    found = json.loads(gh(f"users/{user}/repos?per_page=100&page={page}") or "[]")
    repos += [r["name"] for r in found if not r["fork"] and not r["archived"] and not r["private"]]
    if len(found) < 100:
        break
    page += 1

# Private Repos sind noch nicht fertige Plugins, die bleiben draussen
for repo in [r for r in extra if r not in repos]:
    about = gh(f"repos/{user}/{repo}")
    if about and not json.loads(about)["private"]:
        repos.append(repo)

entries = [e for e in json.loads(path.read_text(encoding="utf-8-sig")) if e["InternalName"] == own]
seen = {own}
for repo in repos:
    if repo == own:
        continue
    text = gh("-H", "Accept: application/vnd.github.raw+json", f"repos/{user}/{repo}/contents/repo.json")
    if text is None:
        continue  # kein Plugin
    try:
        plugins = json.loads(text.lstrip("\ufeff"))
    except ValueError:
        sys.exit(f"{repo}: repo.json ist kaputt")
    for entry in plugins if isinstance(plugins, list) else []:
        name = isinstance(entry, dict) and entry.get("InternalName")
        if name and name not in seen and entry.get("DownloadLinkInstall"):
            seen.add(name)
            entries.append(entry)

entries = entries[:1] + sorted(entries[1:], key=lambda e: e.get("Name", "").lower())
# gemeinsamer Suchbegriff: "reblys" zeigt im Plugin-Installer alle eigenen Plugins
for entry in entries:
    tags = entry.get("Tags") or []
    if not any(t.lower() == "reblys" for t in tags):
        entry["Tags"] = [*tags, "reblys"]
path.write_text(json.dumps(entries, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def side(text, lang):
    # "deutsch / englisch", bei mehreren Schraegstrichen gilt der in der Mitte
    cuts = [m.start() for m in re.finditer(" / ", text)]
    if not cuts:
        return text
    cut = min(cuts, key=lambda c: abs(c - len(text) / 2))
    return (text[:cut], text[cut + 3:])[lang]


# von Reblys eingetragene Partner, ohne "repo" ist es keiner
foreign = path.parent / "fremde.json"
partners = [f for f in json.loads(foreign.read_text(encoding="utf-8"))["plugins"] if f.get("name") and f.get("repo")] if foreign.is_file() else []
partners.sort(key=lambda f: f["name"].lower())

for file, lang in (("README.md", 0), ("README.en.md", 1)):
    readme = path.parent / file
    lines = [f"- **[{e.get('Name', e['InternalName'])}]({e.get('RepoUrl') or f'https://github.com/{user}'})**: {side(e.get('Punchline', ''), lang)}"
             for e in entries]  # Plugin Control steht immer zuerst
    if partners:
        lines += ["", ("**Partner-Plugins von anderen Entwicklern**, Installation, Hilfe und Spenden auf ihrer Seite:",
                       "**Partner plugins by other developers**, install, support and donations on their page:")[lang], ""]
        lines += [f"- **[{f['name']}]({f['repo']})**" + (f": {text}" if (text := f.get(("de", "en")[lang], "")) else "") for f in partners]
    old = readme.read_text(encoding="utf-8")
    new = re.sub(r"(<!-- plugins:start[^\n]*-->\n).*?(<!-- plugins:ende -->)", lambda m: m[1] + "\n" + "".join(l + "\n" for l in lines) + "\n" + m[2], old, flags=re.S)
    if new != old:
        readme.write_text(new, encoding="utf-8")

print("In der gemeinsamen Liste: " + ", ".join(e.get("Name", e["InternalName"]) for e in entries))
