# Eigenes Plugin anschließen / Connect your plugin

**Deutsch:** [ControlLink.cs](ControlLink.cs) in dein Plugin kopieren und die gewünschten Optionen anmelden, wie oben in der Datei gezeigt. Danach zeigt Plugin Control sie im Reiter deines Plugins. Wer Plugin Control nicht hat, merkt nichts davon.

**English:** Copy [ControlLink.cs](ControlLink.cs) into your plugin and register the options you want, as shown at the top of the file. Plugin Control then shows them in your plugin's tab. Users without Plugin Control notice nothing.

| Dalamud IPC | |
| --- | --- |
| `<InternalName>.ControlOptions` | `Func<string>`: JSON `{"v":1,"options":[...]}` |
| `<InternalName>.ControlSet` | `Func<string, string, bool>`: id, new value |
| `<InternalName>.ControlDraw` | optional, `Func<bool>`: draws the whole window content into the tab (no `ImGui.Begin`); `false` = shown in its own window |

Option: `id`, `type` (`toggle`, `number`, `choice`, `button`), `de`, `en`, `tipDe`, `tipEn`, `value` (text, `"true"`/`"false"` for toggles), `min`/`max`/`unit` (number), `choices` with `value`/`de`/`en` (choice).
