using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;
using YamlDotNet.RepresentationModel;

namespace Praxis;

internal sealed class Bundle
{
    internal const string MagpieCheck = ".codex/praxis/magpie_v2.py";
    private readonly SortedDictionary<string, byte[]> files = new(StringComparer.Ordinal);
    private readonly HashSet<string> skills = new(StringComparer.Ordinal);
    public string Output { get; }
    public int Count => files.Count - 1;
    internal Dictionary<string, byte[]> ForClients(string[] hosts) => files
        .Where(p => p.Key.StartsWith(".agents/", StringComparison.Ordinal) ||
            hosts.Any(host => p.Key.StartsWith("." + host + "/", StringComparison.Ordinal)))
        .ToDictionary();

    internal IEnumerable<string> ForeignSkills(string folder, HashSet<string> owned)
    {
        Input.Local(folder);
        if (!Directory.Exists(folder)) yield break;
        foreach (var dir in Directory.EnumerateDirectories(folder))
        {
            var entry = Path.Join(dir, "SKILL.md");
            if (owned.Contains(entry)) continue;
            if (skills.Contains(Path.GetFileName(dir).ToLowerInvariant()))
            {
                yield return dir;
                continue;
            }
            if (!File.Exists(entry)) continue;
            var header = Header(File.ReadAllText(entry).ReplaceLineEndings("\n")).Meta;
            if (skills.Contains(header["name"].ToString().Trim().ToLowerInvariant())) yield return dir;
        }
    }
    private void Add(string key, string text) => files.Add(key, Encoding.UTF8.GetBytes(text));

    public Bundle(Sources src)
    {
        var input = new Dictionary<string, string>(src.Files);
        string Take(string key) => input.Remove(key, out var text) ? text : throw new InvalidDataException($"Missing {key}");
        var config = Input.Json(Encoding.UTF8.GetBytes(Take("praxis.json")));
        Input.Fields(config, "skills");
        foreach (var item in config.GetProperty("skills").EnumerateArray())
            if (!skills.Add(Input.Id(item))) throw new InvalidDataException("Duplicate skill");
        if (skills.Count == 0) throw new InvalidDataException("Empty skill list");

        foreach (var name in new[] { "NOTICE.md", "LICENSE.mattpocock", "coordination.md" })
            Add(".agents/" + name, Take(name));
        var core = Take("core.md");
        string[] platforms = ["codex", "zcode"];
        foreach (var host in platforms)
            Add($".{host}/AGENTS.md", core + "\n" + Take($"platforms/{host}.md"));
        // Older packages predate the helper. CheckLinks requires it when referenced.
        if (input.Remove("platforms/magpie_v2.py", out var script))
            Add(MagpieCheck, script);
        foreach (var role in new[] { "explorer", "worker", "reviewer" })
            Role(role, Take($"roles/{role}.md"));

        var manual = new HashSet<string>();
        var explicitLines = new StringBuilder();
        var automatic = new StringBuilder();
        foreach (var name in skills.Order(StringComparer.Ordinal))
        {
            var key = $"skills/{name}/SKILL.md";
            if (!input.TryGetValue(key, out var text)) throw new InvalidDataException("Missing " + key);
            var (meta, desc, _) = Definition(name, text, true);
            var optIn = Flag(meta, "disable-model-invocation", false);
            var auto = true;
            if (input.TryGetValue($"skills/{name}/agents/openai.yaml", out var policy))
            {
                var yaml = Mapping(policy);
                if (yaml.Children.TryGetValue("policy", out var node))
                    auto = Flag((YamlMappingNode)node, "allow_implicit_invocation", true);
            }
            if (optIn == auto) throw new InvalidDataException($"{name}: inconsistent invocation policy");
            if (optIn) manual.Add(".agents/" + key);
            (optIn ? explicitLines : automatic).Append($"- [{name}]({key})  {desc}\n");
        }
        Add(".agents/CATALOG.md", "# Praxis skills\n\n[Sources and attribution](NOTICE.md)\n\n## Explicit only\n\n" +
            explicitLines + "\n## Available on demand\n\n" + automatic);
        foreach (var (key, text) in input)
        {
            var parts = key.Split('/');
            if (parts.Length < 3 || parts[0] != "skills" || !skills.Contains(parts[1]))
                throw new InvalidDataException($"Unpackaged harness source: {key}");
            if (Path.GetExtension(key) is not (".md" or ".sh") && key != $"skills/{parts[1]}/agents/openai.yaml")
                throw new InvalidDataException($"Unsupported skill resource: {key}");
            Add(".agents/" + key, text);
        }
        CheckLinks(manual);
        var manifest = "{\n" + string.Join(",\n", files.Select(p => $"  \"{p.Key}\": \"{Sources.Hash(p.Value)}\"")) + "\n}\n";
        Add("manifest.json", manifest);
        Output = Path.Combine(src.Root, "dist", Sources.Hash(files["manifest.json"])[..16]);
    }

    static YamlMappingNode Mapping(string yaml)
    {
        var docs = new YamlStream();
        docs.Load(new StringReader(yaml));
        return (YamlMappingNode)docs.Documents.Single().RootNode;
    }

    static bool Flag(YamlMappingNode map, string key, bool fallback)
    {
        if (!map.Children.TryGetValue(key, out var node)) return fallback;
        if (node is YamlScalarNode { Style: YamlDotNet.Core.ScalarStyle.Plain } scalar &&
            bool.TryParse(scalar.Value, out var flag)) return flag;
        throw new InvalidDataException($"Invalid policy flag: {key}");
    }

    internal static (YamlMappingNode Meta, string Body) Header(string text)
    {
        int end = text.IndexOf("\n---\n", 4, StringComparison.Ordinal);
        if (!text.StartsWith("---\n", StringComparison.Ordinal) || end < 5 || string.IsNullOrWhiteSpace(text[(end + 5)..]))
            throw new InvalidDataException("Expected YAML frontmatter and body");
        return (Mapping(text[4..end]), text[(end + 5)..].Trim() + "\n");
    }

    static (YamlMappingNode, string, string) Definition(string name, string text, bool skill)
    {
        var (meta, body) = Header(text);
        foreach (var key in meta.Children.Keys.Select(k => k.ToString()))
            if (key is not ("name" or "description") && !(skill && key is "argument-hint" or "metadata" or "disable-model-invocation"))
                throw new InvalidDataException($"expected name {name}, description and supported fields");
        if (!meta.Children.TryGetValue("name", out var n) || n.ToString() != name)
            throw new InvalidDataException($"expected name {name}");
        if (!meta.Children.TryGetValue("description", out var d) || d is not YamlScalarNode { Value: string desc }
            || string.IsNullOrWhiteSpace(desc) || desc.Length > 1024)
            throw new InvalidDataException($"Invalid description: {name}");
        return (meta, desc, body);
    }

    void Role(string name, string text)
    {
        var (_, desc, body) = Definition(name, text, false);
        if (body.Contains("'''")) throw new InvalidDataException("Invalid TOML literal");
        string quoted = "\"" + JsonEncodedText.Encode(desc) + "\"";
        var toml = $"name = \"{name}\"\ndescription = {quoted}\n";
        if (name != "worker")
            toml += "sandbox_mode = \"read-only\"\n";
        Add($".codex/agents/{name}.toml", toml + $"\ndeveloper_instructions = '''\n{body}'''\n");
        Add($".zcode/agents/{name}.md", ZCodeRole.Render(name, desc, body));
    }

    void CheckLinks(HashSet<string> manual)
    {
        foreach (var (key, bytes) in files)
        {
            bool skill = key.StartsWith(".agents/skills/") && key.EndsWith(".md");
            bool host = key is ".codex/AGENTS.md" or ".zcode/AGENTS.md";
            if (!skill && !host && key != ".agents/coordination.md") continue;
            var text = Regex.Replace(Encoding.UTF8.GetString(bytes), @"(?ms)^```.*?^```[ \t]*$", "");
            if (host && !text.Contains("](../.agents/coordination.md)"))
                throw new InvalidDataException($"Missing coordination.md link in {key}");
            foreach (Match m in Regex.Matches(text, @"\]\(([^)]+)\)"))
            {
                var link = m.Groups[1].Value;
                if (link.StartsWith("https://") || link.StartsWith("http://") || link.StartsWith('#')) continue;
                var parts = key.Split('/').SkipLast(1).ToList();
                foreach (var part in link.Split('#')[0].Split('/'))
                {
                    if (part == "..")
                    {
                        if (parts.Count == 0) throw new InvalidDataException($"broken skill link {link}");
                        parts.RemoveAt(parts.Count - 1);
                    }
                    else if (part != ".") parts.Add(part);
                }
                var target = string.Join('/', parts);
                if (key == ".codex/AGENTS.md" && target == MagpieCheck && files.ContainsKey(target)) continue;
                if (!files.ContainsKey(target) || !target.StartsWith(skill ? ".agents/skills/" : ".agents/", StringComparison.Ordinal))
                    throw new InvalidDataException($"{key}: broken {(skill ? "skill" : "instruction")} link {link}");
                if (!skill && manual.Contains(target)) throw new InvalidDataException($"Route to explicit-only skill {link}");
            }
        }
    }

    public int Conflicts(string[] dirs)
    {
        int count = 0;
        foreach (var dir in dirs)
            foreach (var folder in Directory.EnumerateDirectories(dir).Order(StringComparer.Ordinal))
            {
                var names = new HashSet<string>(StringComparer.OrdinalIgnoreCase) { Path.GetFileName(folder) };
                var entry = Path.Join(folder, "SKILL.md");
                if (File.Exists(entry))
                {
                    var meta = Header(File.ReadAllText(entry).ReplaceLineEndings("\n")).Meta;
                    names.Add(meta["name"].ToString().Trim());
                }
                names.IntersectWith(skills);
                if (names.Count == 0) continue;
                Console.WriteLine($"{folder}: {string.Join(", ", names)}");
                count++;
            }
        Console.WriteLine($"{count} conflicting skill directories. No files changed.");
        return count == 0 ? 0 : 1;
    }

    public void Verify(string path)
    {
        Input.Local(Path.GetDirectoryName(path)!);
        var actual = Input.Files(path).Select(f => Path.GetRelativePath(path, f).Replace('\\', '/')).ToHashSet();
        if (!actual.SetEquals(files.Keys) || files.Any(p => !File.ReadAllBytes(Path.Join(path, p.Key)).SequenceEqual(p.Value)))
            throw new InvalidDataException($"Bundle drift in {path}");
    }

    public string Build()
    {
        Input.Local(Path.GetDirectoryName(Output)!);
        if (!Directory.Exists(Output)) Export("both", Output);
        Verify(Output);
        return Output;
    }

    public void Export(string host, string destination)
    {
        if (Path.Exists(destination)) throw new IOException($"Destination exists: {destination}");
        var parent = Path.GetDirectoryName(destination)!;
        Input.Local(parent);
        Directory.CreateDirectory(parent);
        var stage = Path.Join(parent, ".praxis-" + Guid.NewGuid().ToString("N"));
        Directory.CreateDirectory(stage);
        try
        {
            foreach (var (key, data) in files)
            {
                if (host != "both" && !(key.StartsWith(".agents/") || key.StartsWith("." + host + "/"))) continue;
                var target = Path.Join(stage, key);
                Directory.CreateDirectory(Path.GetDirectoryName(target)!);
                File.WriteAllBytes(target, data);
            }
            if (host == "both") Verify(stage);
            Directory.Move(stage, destination);
        }
        finally { if (Directory.Exists(stage)) Directory.Delete(stage, true); }
    }
}
