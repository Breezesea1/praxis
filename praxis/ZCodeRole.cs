using System.Text;
using System.Text.Json;
using YamlDotNet.Core;
using YamlDotNet.RepresentationModel;

namespace Praxis;

internal static class ZCodeRole
{
    internal static string Render(string name, string description, string body)
    {
        var yaml = $"---\nname: {name}\ndescription: \"{JsonEncodedText.Encode(description)}\"\ninjectAgentsMd: true\n";
        if (name != "worker") yaml += "tools:\n- Read\n- Grep\n- Glob\n";
        return yaml + $"---\n\n{body}";
    }

    // Reproduce the installed package bytes even when ZCode reordered or quoted YAML.
    // This also works with pre-preference records and an empty package cache.
    internal static string? Preferences(string key, byte[] data, string hash)
    {
        if (!key.StartsWith(".zcode/agents/", StringComparison.Ordinal) || !key.EndsWith(".md")) return null;
        try
        {
            var text = new UTF8Encoding(false, true).GetString(data).Replace("\r\n", "\n");
            var (map, body) = Bundle.Header(text);
            if (!map.Tag.IsEmpty || map.Children.Any(pair => !pair.Key.Tag.IsEmpty || !pair.Value.Tag.IsEmpty ||
                pair.Value is YamlSequenceNode sequence && sequence.Children.Any(item => !item.Tag.IsEmpty)))
                return null;
            var name = Path.GetFileNameWithoutExtension(key);
            if (!map.Children.TryGetValue("description", out var desc) ||
                desc is not YamlScalarNode { Value: string description }) return null;
            var canonical = Render(name, description, body);
            if (Sources.Hash(Encoding.UTF8.GetBytes(canonical)) != hash) return null;

            var prefs = new StringBuilder();
            foreach (var field in new[] { "model", "thoughtLevel", "color" })
            {
                if (!map.Children.TryGetValue(field, out var node)) continue;
                if (node is not YamlScalarNode { Value: string value } ||
                    string.IsNullOrWhiteSpace(value) || value.Any(char.IsControl)) return null;
                prefs.Append($"{field}: \"{JsonEncodedText.Encode(value)}\"\n");
                map.Children.Remove(field);
            }
            if (!map.Children.TryGetValue("injectAgentsMd", out var flag) ||
                flag is not YamlScalarNode { Style: ScalarStyle.Plain } ||
                !map.Equals(Bundle.Header(canonical).Meta)) return null;
            return prefs.ToString();
        }
        catch (Exception ex) when (ex is YamlException or InvalidDataException or InvalidCastException
            or InvalidOperationException or ArgumentException)
        {
            return null;
        }
    }

    internal static byte[] Merge(byte[] target, string preferences) =>
        Encoding.UTF8.GetBytes(Encoding.UTF8.GetString(target).Insert(4, preferences));
}
