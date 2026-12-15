using System.Text;
using System.Text.RegularExpressions;

namespace Praxis;

internal static class RolePreferences
{
    internal static string? Extract(string key, byte[] data, string hash)
    {
        if (!key.StartsWith(".codex/agents/", StringComparison.Ordinal) || !key.EndsWith(".toml"))
            return ZCodeRole.Preferences(key, data, hash);

        string text;
        try { text = new UTF8Encoding(false, true).GetString(data).Replace("\r\n", "\n"); }
        catch (DecoderFallbackException) { return null; }

        // Only accept top-level single-line settings around the generated literal.
        // Never strip assignments inside developer_instructions.
        var managed = new StringBuilder();
        var preferences = new Dictionary<string, string>();
        bool inBody = false;
        foreach (var line in text.Split('\n'))
        {
            if (!inBody)
            {
                var match = Regex.Match(line,
                    """^[ \t]*(model|model_reasoning_effort)[ \t]*=[ \t]*(["'])([a-zA-Z0-9._:/+-]+)\2[ \t]*$""");
                if (match.Success)
                {
                    if (!preferences.TryAdd(match.Groups[1].Value, line)) return null;
                    continue;
                }
                inBody = line == "developer_instructions = '''";
            }
            else if (line == "'''") inBody = false;
            managed.Append(line).Append('\n');
        }
        if (inBody || preferences.Count == 0) return null;
        var original = managed.ToString().TrimEnd('\n') + "\n";
        return Sources.Hash(Encoding.UTF8.GetBytes(original)) == hash
            ? string.Join("\n", preferences.Values) + "\n" : null;
    }

    internal static byte[] Merge(string key, byte[] target, string preferences) =>
        key.StartsWith(".codex/agents/", StringComparison.Ordinal)
            ? [.. Encoding.UTF8.GetBytes(preferences), .. target]
            : ZCodeRole.Merge(target, preferences);
}
