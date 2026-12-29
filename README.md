<img src="icon.png" width="96" align="right" alt="Plugin Control">

# Plugin Control

**Deutsch** | [English](README.en.md)

Verwaltet deine Plugins an einem Ort: ein Reiter je Plugin mit den wichtigsten Schaltern

> **Nutzung auf eigenes Risiko.** Drittprogramme verstoßen gegen die Nutzungsbedingungen von FF14.

## Installation

1. Im Spiel mit **Esc** das Systemmenü öffnen und **Dalamud-Einstellungen** wählen (oder `/xlsettings` eingeben). Dort in den Reiter **Experimentell** gehen, auf Englisch „Experimental“.
2. Unter **Drittanbieter-Quellen** („Custom Plugin Repositories“) diese Adresse eintragen, mit **+** hinzufügen und speichern:
   ```
   https://raw.githubusercontent.com/Reblys90/PluginControl/main/repo.json
   ```
3. Im Systemmenü **Dalamud Plugins** wählen (oder `/xlplugins` eingeben), nach **Plugin Control** suchen und installieren.

> **Eine Adresse für alles:** Über diese Adresse findest du [alle Plugins von Reblys](https://github.com/Reblys90/PluginControl#alle-plugins-von-reblys) im Installer, auch neue. Jedes lässt sich einzeln installieren, auch ohne Plugin Control. Mit Plugin Control kannst du sie alle an einem Ort verwalten, sie erscheinen dort automatisch.

**Öffnen:** im Plugin-Installer unter „Installierte Plugins“, über „Plugins“ in der Serverleiste oder mit `/plugincontrol`.

## Funktionen

- **Übersicht:** alle Plugins in einer Liste, je Zeile An/Aus, Öffnen und Einstellungen.
- **Reiter:** die wichtigsten Schalter eines Plugins. Plugins anderer Entwickler bekommen nur einen Reiter, wenn sie Schalter freigeben.
- **Alles an einem Ort:** Plugins von Reblys lassen sich ganz im Reiter bedienen, mit allen Seiten und Einstellungen, sobald sie das unterstützen. Das eigene Fenster gibt es weiterhin.
- **Plugins von Reblys erscheinen von selbst**, auch neue. Dafür schaut Plugin Control alle 6 Stunden in die öffentlichen GitHub-Repos. Dabei werden keine Spieldaten verschickt.
- **Andere Plugins hinzufügen:** in der „Übersicht“ aus den installierten auswählen. Für YesAlready gibt es zusätzlich An/Aus der Bestätigungen und Pause.
- **Partner-Plugins:** Trägt Reblys Plugins anderer Entwickler ein, erscheinen sie von selbst und lassen sich ganz im Reiter bedienen, wenn sie mitmachen. Fehlt eines, führt der Knopf in der „Übersicht“ auf die Seite des Entwicklers, dort stehen Installation, Hilfe und Spenden.
- **Schnellzugriff:** Linksklick auf „Plugins“ in der Serverleiste zeigt die Schalter aller Plugins, Rechtsklick öffnet das Fenster.
- **Installieren und Aktualisieren:** Die Knöpfe öffnen den Dalamud-Installer an der richtigen Stelle.

**Eigenes Plugin anschließen:** So gibst du als Entwickler Optionen frei: [Anleitung](anschluss/README.md).

## Alle Plugins von Reblys

<!-- plugins:start (kommt automatisch von sammeln.py) -->

- **[Plugin Control](https://github.com/Reblys90/PluginControl)**: Verwaltet deine Plugins an einem Ort: ein Reiter je Plugin mit den wichtigsten Schaltern
- **[Char Organizer](https://github.com/Reblys90/CharOrganizer)**: Alle Chars aufgeräumt: Leisten, Makros, HUD und Sets

<!-- plugins:ende -->

Alle Repos: [github.com/Reblys90](https://github.com/Reblys90?tab=repositories)

## Neuigkeiten

<!-- neu:start (kommt automatisch aus CHANGELOG.md) -->

**Letzte Anpassungen** (29.12.2026)
- **Neu:** Partner-Plugins erscheinen von selbst und lassen sich ganz im Reiter bedienen, wenn sie mitmachen; Plugins von Reblys lassen sich ganz im Reiter bedienen, sobald sie es unterstützen; Eine Adresse für alle Plugins von Reblys, jedes bleibt einzeln installierbar
- **Verbesserungen:** Übersicht: An/Aus, Öffnen und Einstellungen direkt in jeder Zeile, keine leeren Reiter mehr; Links zu Partner-Plugins führen auf die Seite des Entwicklers
- **Hotfix:** Die Partnerliste ist nach einem Update sofort aktuell; Neue Versionen erscheinen gleich beim Öffnen des Fensters

**0.1.0** (29.12.2026)
- Ein Reiter je Plugin mit An/Aus, Öffnen und den wichtigsten Schaltern
- Plugins von Reblys erscheinen von selbst, auch neue
- Andere Plugins lassen sich hinzufügen, YesAlready mit Pause
- Schnellzugriff in der Serverleiste

<!-- neu:ende -->

## Fehler oder Wunsch?

Bitte als [Issue](https://github.com/Reblys90/PluginControl/issues) melden, am besten mit Versionsnummer und Bild.

---

Kein offizielles Produkt von SQUARE ENIX. FINAL FANTASY XIV © SQUARE ENIX
