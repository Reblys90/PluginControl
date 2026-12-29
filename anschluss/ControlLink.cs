using System;
using System.Collections.Generic;
using System.Globalization;
using System.Text.Json.Nodes;
using Dalamud.Plugin;
using Dalamud.Plugin.Ipc;

namespace PluginControlLink;

// Meldet die wichtigsten Optionen eines Plugins an "Plugin Control" (https://github.com/Reblys90/PluginControl).
// Offers a plugin's main options to "Plugin Control". Copy this file into your plugin, no other dependency.
//
//   link = new ControlLink(pluginInterface)
//       .Toggle("chat", "Meldung im Chat", "Notify in chat", () => config.Chat, v => { config.Chat = v; Save(); })
//       .Number("size", "Größe", "Size", 80, 200, "%", () => config.Percent, v => { config.Percent = v; Save(); });
//   ...
//   link.Dispose();   // in Dispose() des Plugins / in your plugin's Dispose()
//
// Ohne Plugin Control passiert nichts. / Does nothing when Plugin Control is not installed.
internal sealed class ControlLink : IDisposable
{
    private readonly List<(string Id, Func<JsonObject> Describe, Action<string> Set)> options = new();
    private readonly ICallGateProvider<string> describe;
    private readonly ICallGateProvider<string, string, bool> set;

    public ControlLink(IDalamudPluginInterface pluginInterface)
    {
        describe = pluginInterface.GetIpcProvider<string>($"{pluginInterface.InternalName}.ControlOptions");
        set = pluginInterface.GetIpcProvider<string, string, bool>($"{pluginInterface.InternalName}.ControlSet");
        describe.RegisterFunc(Describe);
        set.RegisterFunc(Set);
    }

    public void Dispose()
    {
        describe.UnregisterFunc();
        set.UnregisterFunc();
    }

    public ControlLink Toggle(string id, string de, string en, Func<bool> get, Action<bool> change, string tipDe = "", string tipEn = "") =>
        Add(id, "toggle", de, en, tipDe, tipEn, o => o["value"] = get() ? "true" : "false", v => change(v == "true"));

    public ControlLink Number(string id, string de, string en, int min, int max, string unit, Func<int> get, Action<int> change, string tipDe = "", string tipEn = "") =>
        Add(id, "number", de, en, tipDe, tipEn, o =>
        {
            o["min"] = min;
            o["max"] = max;
            o["unit"] = unit;
            o["value"] = get().ToString(CultureInfo.InvariantCulture);
        }, v => change(Math.Clamp(int.Parse(v, CultureInfo.InvariantCulture), min, max)));

    public ControlLink Choice(string id, string de, string en, (string Value, string De, string En)[] choices, Func<string> get, Action<string> change, string tipDe = "", string tipEn = "") =>
        Add(id, "choice", de, en, tipDe, tipEn, o =>
        {
            var list = new JsonArray();
            foreach (var c in choices) list.Add((JsonNode)new JsonObject { ["value"] = c.Value, ["de"] = c.De, ["en"] = c.En });
            o["choices"] = list;
            o["value"] = get();
        }, v => { if (Array.Exists(choices, c => c.Value == v)) change(v); });

    public ControlLink Button(string id, string de, string en, Action click, string tipDe = "", string tipEn = "") =>
        Add(id, "button", de, en, tipDe, tipEn, _ => { }, _ => click());

    private ControlLink Add(string id, string type, string de, string en, string tipDe, string tipEn, Action<JsonObject> fill, Action<string> change)
    {
        options.Add((id, () =>
        {
            var o = new JsonObject { ["id"] = id, ["type"] = type, ["de"] = de, ["en"] = en, ["tipDe"] = tipDe, ["tipEn"] = tipEn };
            fill(o);
            return o;
        }, change));
        return this;
    }

    private string Describe()
    {
        var list = new JsonArray();
        foreach (var option in options) list.Add((JsonNode)option.Describe());
        return new JsonObject { ["v"] = 1, ["options"] = list }.ToJsonString();
    }

    private bool Set(string id, string value)
    {
        foreach (var option in options)
        {
            if (option.Id != id) continue;
            option.Set(value);
            return true;
        }
        return false;
    }
}
