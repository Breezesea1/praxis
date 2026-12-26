using System.Text.Json;
using System.Text.Json.Serialization;
using System.Text.RegularExpressions;

namespace Praxis;

internal sealed record Installed(string Home, string[] Hosts, string Version, string? Previous,
    Dictionary<string, string> Hashes, Dictionary<string, byte[]> Originals, string[] Created);

internal sealed record Change(string Key, byte[]? Before, byte[]? After);
internal sealed record Pending(string Home, string? PriorState, Change[] Changes);

[JsonSerializable(typeof(Installed))]
[JsonSerializable(typeof(Pending))]
internal partial class InstallJson : JsonSerializerContext;

internal sealed class Installation
{
    private readonly string home = Path.GetFullPath(Environment.GetEnvironmentVariable("PRAXIS_USER_HOME")
        ?? Environment.GetFolderPath(Environment.SpecialFolder.UserProfile));
    private readonly string stateFile = Path.Join(Registry.Cache, "installation.json");
    private readonly string journal = Path.Join(Registry.Cache, "pending.json");
    private static readonly string[] Both = ["codex", "zcode"];
    private static string[] Hosts(string target) => target == "both" ? Both : [target];

    public int Run(string[] args)
    {
        bool dry = args.Contains("--dry-run");
        bool replace = args.Contains("--replace");
        bool offline = args.Contains("--offline");
        var command = args.Where(a => a is not ("--dry-run" or "--replace" or "--offline")).ToArray();
        if (command is not (["install", "codex" or "zcode" or "both"] or
            ["uninstall", "codex" or "zcode" or "both"] or ["uninstall" or "status" or "rollback" or "update"])
            || replace && args[0] != "install" || offline && args[0] != "update" || dry && args[0] == "status")
            throw new ArgumentException("Invalid client command. See praxis --help.");

        if (!Directory.Exists(home)) throw new DirectoryNotFoundException(home);
        Input.Local(home);
        Input.Local(Registry.Cache);
        Input.Local(stateFile);
        Input.Local(journal);
        using var gate = dry || args[0] == "status" ? null : Lock();
        if (File.Exists(journal))
        {
            if (gate == null) throw new IOException("Pending client operation. Retry the interrupted command to recover.");
            Recover();
        }
        var old = File.Exists(stateFile)
            ? JsonSerializer.Deserialize(File.ReadAllBytes(stateFile), InstallJson.Default.Installed)
                ?? throw new InvalidDataException("Invalid installation record")
            : null;
        if (old != null && old.Home != home)
            throw new InvalidDataException("Installation record belongs to another user directory.");
        var local = new Dictionary<string, (byte[] Bytes, string Preferences)>();
        bool Modified(string key, string hash)
        {
            var bytes = Read(key);
            if (bytes == null) return true;
            if (Sources.Hash(bytes) == hash) return false;
            if (RolePreferences.Extract(key, bytes, hash) is not string prefs) return true;
            local.Add(key, (bytes, prefs));
            return false;
        }
        var drift = old?.Hashes.Where(p => Modified(p.Key, p.Value)).Select(p => p.Key).ToArray() ?? [];
        if (args[0] == "status")
        {
            Console.WriteLine($"User directory: {home}");
            Console.WriteLine($"Selected package: {Registry.Current ?? "none"}");
            Console.WriteLine(old == null ? "Not installed" :
                $"Installed: {string.Join(", ", old.Hosts)} {old.Version}\nPrevious: {old.Previous ?? "none"}\nManaged files: {old.Hashes.Count}");
            foreach (var key in drift) Console.WriteLine($"Modified or missing: {key}");
            return drift.Length == 0 ? 0 : 1;
        }
        if (drift.Length > 0)
            throw new IOException("Modified or missing files. Preserve your changes and restore the installed copies first:\n" + string.Join("\n", drift));
        if (old == null && args[0] != "install")
            throw new InvalidOperationException("Praxis is not installed.");

        string[] hosts = old?.Hosts ?? [];
        string? version = old?.Version;
        string? previous = old?.Previous;
        switch (args[0])
        {
            case "install":
                hosts = hosts.Union(Hosts(command[1])).Order(StringComparer.Ordinal).ToArray();
                if (old != null && hosts.Length == old.Hosts.Length)
                {
                    Console.WriteLine("Already installed. Use update to change versions.");
                    return 0;
                }
                if (version == null && Registry.Current == null && !dry)
                    Registry.Pull(Registry.DefaultRepo, "latest").GetAwaiter().GetResult();
                version ??= Registry.Current ?? throw new InvalidOperationException("Run pull or import before previewing.");
                break;
            case "uninstall":
                hosts = hosts.Except(Hosts(command.ElementAtOrDefault(1) ?? "both")).ToArray();
                if (hosts.Length == old!.Hosts.Length) throw new InvalidOperationException("Requested client is not installed.");
                break;
            case "update":
                if (dry) Console.WriteLine("Previewing the selected cache only. Use update --offline to apply this preview.");
                if (!offline && !dry && Registry.Origin(old!.Version) is string repo)
                    Registry.Pull(repo, "latest").GetAwaiter().GetResult();
                version = Registry.Current ?? throw new InvalidOperationException("Run pull or import first.");
                if (version == old!.Version)
                {
                    Console.WriteLine("Selected version already installed.");
                    return 0;
                }
                previous = old.Version;
                break;
            case "rollback":
                version = old!.Previous ?? throw new InvalidOperationException("No previous installation version.");
                previous = null;
                break;
        }

        // A partial uninstall never depends on the download cache.
        var desired = new Dictionary<string, byte[]>();
        if (args[0] == "uninstall")
        {
            if (hosts.Length != 0)
                foreach (var key in old!.Hashes.Keys.Where(k => Shared(k) || hosts.Any(h => k.StartsWith("." + h + "/"))))
                    desired.Add(key, Read(key)!);
        }
        else
        {
            var bundle = new Bundle(Registry.Load(version));
            desired = bundle.ForClients(hosts);
            var owned = (old?.Hashes.Keys.AsEnumerable() ?? []).Select(Target).ToHashSet();
            var collisions = hosts.Append("agents").SelectMany(h =>
            {
                Input.Local(Path.Join(home, "." + h));
                return bundle.ForeignSkills(Path.Join(home, "." + h, "skills"), owned);
            }).ToArray();
            if (collisions.Length > 0)
                throw new IOException("Conflicting skills (remove the other provider first):\n" + string.Join("\n", collisions));
        }

        Apply(old, hosts, version!, previous, desired, local, dry, replace);
        return 0;
    }

    static FileStream Lock()
    {
        Directory.CreateDirectory(Registry.Cache);
        var path = Path.Join(Registry.Cache, "installation.lock");
        Input.Local(path);
        return new FileStream(path, FileMode.OpenOrCreate, FileAccess.ReadWrite, FileShare.None);
    }

    static bool Shared(string key) => key.StartsWith(".agents/", StringComparison.Ordinal);

    // Never use an unchecked path from a persisted record as a write destination.
    string Target(string key)
    {
        if (key != Bundle.MagpieCheck &&
            !Regex.IsMatch(key, @"\A(?:\.(?:codex|zcode)/(?:AGENTS\.md|agents/(?:worker|reviewer|explorer)\.(?:toml|md))|\.agents/(?:CATALOG\.md|coordination\.md|NOTICE\.md|LICENSE\.mattpocock|skills/[a-z0-9-]+/(?:[\w.-]+/)*[\w.-]+\.(?:md|sh|yaml)))\z"))
            throw new InvalidDataException($"Unexpected managed path: {key}");
        var path = home;
        foreach (var part in key.Split('/'))
        {
            if (part.StartsWith('.') && path != home || part.EndsWith('.'))
                throw new InvalidDataException($"Unexpected path component: {part}");
            path = Path.Join(path, part);
            Input.Local(path);
        }
        return path;
    }

    byte[]? Read(string key)
    {
        var path = Target(key);
        if (Directory.Exists(path)) throw new IOException($"Expected a file: {path}");
        return File.Exists(path) ? File.ReadAllBytes(path) : null;
    }

    static bool Matches(byte[]? data, string hash) => data != null && Sources.Hash(data) == hash;
    static bool Same(byte[]? a, byte[]? b) => a == null ? b == null : b != null && a.SequenceEqual(b);
    string? StateHash() => File.Exists(stateFile) ? Sources.Hash(File.ReadAllBytes(stateFile)) : null;

    // The atomic installation record is the commit point. A crash before it leaves
    // the old record in place. Only undo writes still matching our planned bytes.
    void Recover()
    {
        var pending = JsonSerializer.Deserialize(File.ReadAllBytes(journal), InstallJson.Default.Pending)
            ?? throw new InvalidDataException("Invalid recovery record");
        if (pending.Home != home) throw new InvalidDataException("Recovery belongs to another user directory.");
        if (pending.PriorState == StateHash())
        {
            var created = new HashSet<string>();
            foreach (var change in pending.Changes.Reverse())
            {
                var current = Read(change.Key);
                if (Same(current, change.Before)) continue;
                if (!Same(current, change.After))
                    throw new IOException($"Recovery paused to preserve local edits: {change.Key}");
                Write(new Change(change.Key, change.After, change.Before), created);
            }
            Console.WriteLine("Recovered interrupted file changes.");
        }
        File.Delete(journal);
    }

    void Apply(Installed? old, string[] hosts, string version, string? previous,
        Dictionary<string, byte[]> desired, Dictionary<string, (byte[] Bytes, string Preferences)> local,
        bool dry, bool replace)
    {
        // Hash the managed version only. Journal and verify the complete on-disk bytes.
        var hashes = desired.ToDictionary(p => p.Key, p => Sources.Hash(p.Value));
        foreach (var (key, role) in local)
        {
            if (!desired.TryGetValue(key, out var target)) continue;
            if (version == old!.Version || hashes[key] == old.Hashes[key])
            {
                hashes[key] = old.Hashes[key];
                desired[key] = role.Bytes;
            }
            else desired[key] = RolePreferences.Merge(key, target, role.Preferences);
        }
        var backups = new Dictionary<string, byte[]>(old?.Originals ?? []);
        var changes = new List<Change>();
        var conflicts = new List<string>();
        var all = desired.Keys.Union(old?.Hashes.Keys.AsEnumerable() ?? []).Order(StringComparer.Ordinal);
        foreach (var key in all)
        {
            var before = Read(key);
            if (old != null && old.Hashes.TryGetValue(key, out var hash))
            {
                if (local.TryGetValue(key, out var role) ? !Same(before, role.Bytes) : !Matches(before, hash))
                    throw new IOException($"Changed during planning: {key}");
            }
            else if (before != null)
            {
                if (!replace || Shared(key) || key == Bundle.MagpieCheck) conflicts.Add(key);
                else backups.Add(key, before);
            }
            if (!desired.TryGetValue(key, out var after)) backups.Remove(key, out after);
            if (!Same(before, after)) changes.Add(new Change(key, before, after));
        }
        if (conflicts.Count > 0)
            throw new IOException("Existing files. --replace only backs up and replaces client instructions and roles:\n" +
                string.Join("\n", conflicts));
        Console.WriteLine($"Target: {home}\nClients after change: {string.Join(", ", hosts)}\nVersion: {version}");
        Console.WriteLine($"{changes.Count} file changes, {backups.Count} original files backed up while installed.");
        if (dry)
        {
            foreach (var c in changes)
                Console.WriteLine($"{(c.Before == null ? "+" : c.After == null ? "-" : "~")} {c.Key}");
            return;
        }

        foreach (var (key, role) in local)
        {
            if (desired.ContainsKey(key) || role.Preferences.Length == 0) continue;
            var path = Path.Join(Registry.Cache, $"{Path.GetFileNameWithoutExtension(key)}-{Guid.NewGuid():N}{Path.GetExtension(key)}");
            Registry.WriteAtomic(path, role.Bytes, false);
            Console.WriteLine($"Saved personalized role: {path}");
        }
        var created = new HashSet<string>(old?.Created ?? []);
        var pending = new Pending(home, StateHash(), changes.ToArray());
        Registry.WriteAtomic(journal, JsonSerializer.SerializeToUtf8Bytes(pending, InstallJson.Default.Pending), false);
        try
        {
            foreach (var change in changes)
                Write(change, created);
            foreach (var (key, data) in desired)
                if (!Same(Read(key), data)) throw new IOException($"Failed verification: {key}");

            if (hosts.Length == 0) File.Delete(stateFile);
            else
            {
                var state = new Installed(home, hosts, version, previous,
                    hashes, backups,
                    created.Where(d => desired.Keys.Any(k => k.StartsWith(d + "/", StringComparison.Ordinal))).ToArray());
                Registry.WriteAtomic(stateFile, JsonSerializer.SerializeToUtf8Bytes(state, InstallJson.Default.Installed), true);
            }
        }
        catch (Exception failure)
        {
            try { Recover(); }
            catch (Exception ex) { throw new AggregateException("Recovery incomplete; inspect client files", failure, ex); }
            throw;
        }
        finally
        {
            // Only remove empty directories that Praxis created, never an existing user tree.
            foreach (var relative in created.OrderByDescending(p => p.Length))
            {
                if (!all.Any(k => k.StartsWith(relative + "/", StringComparison.Ordinal))) continue;
                var dir = Path.Join(home, relative);
                try
                {
                    if (Directory.Exists(dir) && !Directory.EnumerateFileSystemEntries(dir).Any())
                        Directory.Delete(dir);
                }
                catch (IOException) { }
                catch (UnauthorizedAccessException) { }
            }
        }
        File.Delete(journal);
        Console.WriteLine("Done.");
    }

    void Write(Change change, HashSet<string> created)
    {
        string path = Target(change.Key);
        if (!Same(Read(change.Key), change.Before)) throw new IOException($"Changed during write: {path}");
        if (change.After == null) File.Delete(path);
        else
        {
            var parent = Path.GetDirectoryName(path)!;
            for (var dir = parent; !Directory.Exists(dir); dir = Path.GetDirectoryName(dir)!)
                created.Add(Path.GetRelativePath(home, dir).Replace('\\', '/'));
            Directory.CreateDirectory(parent);
            Registry.WriteAtomic(path, change.After, change.Before != null);
        }
    }
}
