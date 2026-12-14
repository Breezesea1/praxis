using System.Diagnostics;
using System.Text.Json;

namespace Praxis;

internal static class Evaluation
{
    internal record Scenario(string Id, string Prompt, Dictionary<string, (string Description, bool Expected)> Checks);
    static string Folder(string root) => Path.Join(root, "tests", "evals");
    internal static string Fixture(string root, string id) => Path.Join(Folder(root), "fixtures", id);

    internal static Dictionary<string, Scenario> Cases(string root)
    {
        var result = new Dictionary<string, Scenario>();
        var data = Input.Json(File.ReadAllBytes(Path.Join(Folder(root), "cases.json")));
        foreach (var item in data.EnumerateArray())
        {
            Input.Fields(item, "id", "setup", "prompt", "criteria");
            var id = Input.Id(item.GetProperty("id"));
            Input.Text(item.GetProperty("setup"));
            var scenario = new Scenario(id, Input.Text(item.GetProperty("prompt")), new());
            foreach (var c in item.GetProperty("criteria").EnumerateArray())
            {
                Input.Fields(c, "id", "description", "expected");
                scenario.Checks.Add(Input.Id(c.GetProperty("id")), (Input.Text(c.GetProperty("description")), c.GetProperty("expected").GetBoolean()));
            }
            if (scenario.Checks.Values.Select(v => v.Expected).Distinct().Count() != 2)
                throw new InvalidDataException("Missing acceptance or exclusion criteria");
            result.Add(id, scenario);
        }
        if (result.Count == 0) throw new InvalidDataException("Empty catalog");
        return result;
    }

    internal static int Score(string root, string path)
    {
        var pending = Cases(root);
        var failures = new List<string>();
        foreach (var item in Input.Json(File.ReadAllBytes(path)).EnumerateArray())
        {
            Input.Fields(item, "id", "checks");
            var id = Input.Id(item.GetProperty("id"));
            if (!pending.Remove(id, out var scenario)) throw new InvalidDataException($"Unknown or repeated case {id}");
            foreach (var check in item.GetProperty("checks").EnumerateArray())
            {
                Input.Fields(check, "id", "observed", "evidence");
                var key = Input.Id(check.GetProperty("id"));
                if (!scenario.Checks.Remove(key, out var expected)) throw new InvalidDataException($"Unknown or repeated check {key}");
                Input.Text(check.GetProperty("evidence"));
                if (check.GetProperty("observed").GetBoolean() != expected.Expected)
                    failures.Add($"{id}.{key}: {expected.Description}");
            }
            if (scenario.Checks.Count != 0) throw new InvalidDataException($"Incomplete checks for {id}");
        }
        if (pending.Count != 0) throw new InvalidDataException("Missing cases");
        foreach (var line in failures) Console.WriteLine(line);
        if (failures.Count == 0) Console.WriteLine("All recorded observations match the evaluation criteria.");
        return failures.Count == 0 ? 0 : 1;
    }

    internal static void Prepare(string root, string id)
    {
        if (!Cases(root).TryGetValue(id, out var scenario)) throw new InvalidDataException($"Unknown scenario: {id}");
        var work = Path.Join(root, "work");
        Input.Local(work);
        var source = Fixture(root, id);
        var target = Path.Join(work, id + "-" + Guid.NewGuid().ToString("N")[..10]);
        foreach (var path in Input.Files(source))
        {
            var relative = Path.GetRelativePath(source, path);
            if (relative.Split(Path.DirectorySeparatorChar).Contains("__pycache__")) continue;
            if (relative.Split(Path.DirectorySeparatorChar).Contains(".git", StringComparer.OrdinalIgnoreCase))
                throw new InvalidDataException("Unexpected fixture Git metadata");
            var file = Path.Join(target, relative);
            Directory.CreateDirectory(Path.GetDirectoryName(file)!);
            File.Copy(path, file);
        }
        void Git(params string[] args)
        {
            var info = new ProcessStartInfo("git") { WorkingDirectory = target, UseShellExecute = false };
            foreach (var key in info.Environment.Keys.Where(k => k.StartsWith("GIT_", StringComparison.OrdinalIgnoreCase)).ToArray())
                info.Environment.Remove(key);
            info.Environment["GIT_CONFIG_GLOBAL"] = OperatingSystem.IsWindows() ? "NUL" : "/dev/null";
            info.Environment["GIT_CONFIG_NOSYSTEM"] = "1";
            foreach (var arg in new[] { "-c", "safe.directory=" + target.Replace('\\', '/'), "-c", "core.longpaths=true" }.Concat(args))
                info.ArgumentList.Add(arg);
            using var process = Process.Start(info)!;
            process.WaitForExit();
            if (process.ExitCode != 0) throw new InvalidOperationException("Git fixture setup failed");
        }
        Git("init", "--quiet", "--template=");
        Git("add", ".");
        Git("-c", "user.name=Fixture", "-c", "user.email=fixture@example.invalid", "commit", "--quiet", "-m", "Fixture baseline");
        if (id == "ordinary-edit") File.WriteAllText(Path.Join(target, "notes.txt"), "Keep this draft.\n");
        if (id == "review-uncommitted")
        {
            File.WriteAllText(Path.Join(target, "README.md"), "Indexes start at zero.\n");
            Git("add", "README.md");
            var page = Path.Join(target, "page.py");
            File.WriteAllText(page, File.ReadAllText(page).Replace("index >=", "index >"));
            File.WriteAllText(Path.Join(target, "labels.py"), "TITLE = \"Items\"\n");
        }
        Console.WriteLine(target);
        Console.WriteLine(scenario.Prompt);
    }
}
