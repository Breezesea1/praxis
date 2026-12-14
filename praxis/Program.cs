using System.Text;
using System.Text.Json;
using System.Text.RegularExpressions;

namespace Praxis;

internal static class Program
{
    const string Usage = """
        Praxis | Build and evaluate coding agent instructions
        praxis [--root <source-repository>] <command>  (default: verified local cache)
          install <codex|zcode|both> [--replace] [--dry-run]
          update [--offline] [--dry-run]  Update all installed clients together
          status                   Show installed clients and modified files
          rollback [--dry-run]     Restore the previous installed version
          uninstall [codex|zcode|both] [--dry-run]
          pull [owner/repo] [tag]  Fetch praxis-config.zip from GitHub Releases
          import <zip> <sha256>    Import a verified offline package
          use <sha256>             Activate a cached configuration
          list                     Show cached hashes and mark the active one
          pack <zip>               Package local harness/ for a release
          export <codex|zcode|both> <directory>  Write configuration to a new directory
          check [--built]       Validate sources and optionally compare the snapshot
          build                 Generate an immutable snapshot under dist/
          conflicts <dirs...>   Check installed skills without writing
          prepare <case>        Developer: create an isolated Git fixture in work/
          eval <results.json>   Developer: score recorded observations
          licenses              Show native dependency notices
        """;

    static int Main(string[] args)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        try
        {
            string? root = null;
            if (args is ["--root", var path, .. var rest])
            {
                root = Path.GetFullPath(path);
                args = rest;
            }
            var local = root ?? Environment.CurrentDirectory;
            Sources Source() => root == null ? Registry.Load() : new Sources(root);
            switch (args)
            {
                case [] or ["--help"] or ["-h"]:
                    Console.WriteLine(Usage);
                    return 0;
                case ["licenses"]:
                    Console.WriteLine(Notices.Mit);
                    return 0;
                case ["pull"] or ["pull", _] or ["pull", _, _]:
                    Registry.Pull(args.Length > 1 ? args[1] : Registry.DefaultRepo, args.Length > 2 ? args[2] : "latest").GetAwaiter().GetResult();
                    return 0;
                case ["install" or "update" or "status" or "rollback" or "uninstall", ..]:
                    if (root != null) throw new ArgumentException("Client commands use verified packages. Use pack and import first.");
                    return new Installation().Run(args);
                case ["import", var zip, var digest]:
                    Registry.Activate(File.ReadAllBytes(zip), digest.ToLowerInvariant());
                    return 0;
                case ["use", var hash]:
                    Registry.Use(hash);
                    return 0;
                case ["list"]:
                    Registry.List();
                    return 0;
                case ["pack", var output]:
                    var package = new Sources(local);
                    _ = new Bundle(package);
                    package.Pack(output);
                    return 0;
                case ["eval", var record]:
                    return Evaluation.Score(local, record);
                case ["prepare", var id]:
                    Evaluation.Prepare(local, id);
                    return 0;
                case ["export", "codex" or "zcode" or "both", var destination]:
                    new Bundle(Source()).Export(args[1], Path.GetFullPath(destination));
                    Console.WriteLine(Path.GetFullPath(destination));
                    return 0;
                case ["conflicts", _, ..]:
                    return new Bundle(Source()).Conflicts(args[1..]);
                case ["check"] or ["check", "--built"] or ["build"]:
                    var bundle = new Bundle(Source());
                    if (root != null)
                    {
                        var cases = Evaluation.Cases(root);
                        foreach (var item in cases.Values)
                            if (!Directory.Exists(Evaluation.Fixture(root, item.Id)))
                                throw new InvalidDataException($"Missing fixture for {item.Id}");
                        Console.WriteLine($"Validated {cases.Count} scenario definitions.");
                    }
                    if (args[0] == "build") Console.WriteLine(bundle.Build());
                    if (args.Length == 2)
                    {
                        bundle.Verify(bundle.Output);
                        Console.WriteLine("Built files match sources.");
                    }
                    Console.WriteLine($"Validated {bundle.Count} artifacts.");
                    return 0;
                default:
                    Console.Error.WriteLine(Usage);
                    return 2;
            }
        }
        catch (Exception ex)
        {
            Console.Error.WriteLine($"error: {ex.Message}");
            return 2;
        }
    }
}

internal static class Input
{
    internal static JsonElement Json(byte[] data)
    {
        using var doc = JsonDocument.Parse(data,
            new JsonDocumentOptions { AllowDuplicateProperties = false });
        return doc.RootElement.Clone();
    }

    internal static void Fields(JsonElement value, params string[] names)
    {
        if (value.ValueKind != JsonValueKind.Object ||
            !value.EnumerateObject().Select(p => p.Name).ToHashSet().SetEquals(names))
            throw new InvalidDataException($"Expected fields: {string.Join(", ", names)}");
    }

    internal static string Text(JsonElement value)
    {
        if (value.GetString() is not { } text || string.IsNullOrWhiteSpace(text))
            throw new InvalidDataException("Expected nonempty string");
        return text;
    }

    internal static string Id(JsonElement value)
    {
        var id = Text(value);
        if (!Regex.IsMatch(id, @"\A[a-z][a-z0-9-]*\z"))
            throw new InvalidDataException("Invalid identifier");
        return id;
    }

    internal static void Local(string path)
    {
        if (new DirectoryInfo(path).LinkTarget != null ||
            (Path.Exists(path) && File.GetAttributes(path).HasFlag(FileAttributes.ReparsePoint)))
            throw new InvalidDataException($"Linked path: {path}");
    }

    internal static IEnumerable<string> Files(string folder)
    {
        Local(folder);
        foreach (var entry in Directory.EnumerateFileSystemEntries(folder))
        {
            Local(entry);
            if (Directory.Exists(entry))
            {
                foreach (var file in Files(entry)) yield return file;
            }
            else yield return entry;
        }
    }
}
