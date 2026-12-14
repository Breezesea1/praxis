using System.Text.RegularExpressions;

namespace Praxis;

internal static class Registry
{
    const string Asset = "praxis-config.zip";
    const int Limit = 20 * 1024 * 1024;
    internal const string DefaultRepo = "Breezesea1/praxis";
    internal static string Cache => Path.GetFullPath(Environment.GetEnvironmentVariable("PRAXIS_HOME") ??
        Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Praxis"));
    static string Active => Path.Join(Cache, "current");
    internal static string? Current => File.Exists(Active) ? File.ReadAllText(Active).Trim() : null;

    internal static string? Origin(string hash)
    {
        var file = Archive(hash) + ".origin";
        return File.Exists(file) ? File.ReadAllText(file).Trim() : null;
    }
    static string Archive(string hash)
    {
        if (!Regex.IsMatch(hash, @"\A[a-f0-9]{64}\z")) throw new InvalidDataException("Expected SHA-256");
        return Path.Join(Cache, hash + ".zip");
    }

    public static async Task Pull(string repo, string tag)
    {
        if (!Regex.IsMatch(repo, @"\A[\w-]+/[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\z") ||
            !Regex.IsMatch(tag, @"\A[a-zA-Z0-9_-][a-zA-Z0-9_.-]*\z"))
            throw new ArgumentException("Expected owner/repository and release tag");
        using var http = new HttpClient { MaxResponseContentBufferSize = Limit, Timeout = TimeSpan.FromSeconds(60) };
        http.DefaultRequestHeaders.UserAgent.ParseAdd("Praxis/1.0");
        var token = Environment.GetEnvironmentVariable("GH_TOKEN") ?? Environment.GetEnvironmentVariable("GITHUB_TOKEN");
        if (!string.IsNullOrWhiteSpace(token))
            http.DefaultRequestHeaders.Authorization = new("Bearer", token);
        await Download(http, repo, tag);
    }

    internal static async Task Download(HttpClient http, string repo, string tag)
    {
        var endpoint = tag == "latest" ? tag : "tags/" + tag;
        using var response = await http.GetAsync($"https://api.github.com/repos/{repo}/releases/{endpoint}");
        if (response.StatusCode == System.Net.HttpStatusCode.NotFound)
            throw new InvalidOperationException($"Release unavailable for {repo} ({tag}). Check the tag and GH_TOKEN read access, or use praxis import.");
        response.EnsureSuccessStatusCode();
        var release = Input.Json(await response.Content.ReadAsByteArrayAsync());
        var assets = release.GetProperty("assets").EnumerateArray().Where(a => a.GetProperty("name").GetString() == Asset).ToArray();
        if (assets.Length != 1) throw new InvalidDataException($"Release must contain {Asset}");
        var asset = assets[0];
        var digest = asset.GetProperty("digest").GetString();
        if (digest == null || !digest.StartsWith("sha256:", StringComparison.Ordinal))
            throw new InvalidDataException("Release asset lacks GitHub SHA-256");
        var id = asset.GetProperty("id").GetInt64();
        using var request = new HttpRequestMessage(HttpMethod.Get, $"https://api.github.com/repos/{repo}/releases/assets/{id}");
        request.Headers.Accept.ParseAdd("application/octet-stream");
        using var download = await http.SendAsync(request);
        download.EnsureSuccessStatusCode();
        var data = await download.Content.ReadAsByteArrayAsync();
        Activate(data, digest[7..], repo);
    }

    public static void Activate(byte[] bytes, string hash, string? origin = null)
    {
        var source = Verified(bytes, hash);
        _ = new Bundle(source);
        Directory.CreateDirectory(Cache);
        WriteAtomic(Archive(hash), bytes, true);
        if (origin != null) WriteAtomic(Archive(hash) + ".origin", System.Text.Encoding.UTF8.GetBytes(origin), true);
        SetActive(hash);
    }

    internal static void WriteAtomic(string path, byte[] data, bool overwrite)
    {
        var stage = path + "." + Guid.NewGuid().ToString("N");
        try
        {
            File.WriteAllBytes(stage, data);
            File.Move(stage, path, overwrite);
        }
        finally { File.Delete(stage); }
    }

    public static void Use(string hash)
    {
        _ = new Bundle(Load(hash));
        SetActive(hash);
    }

    static void SetActive(string hash)
    {
        WriteAtomic(Active, System.Text.Encoding.ASCII.GetBytes(hash), true);
        Console.WriteLine($"Active configuration: {hash}");
    }

    public static void List()
    {
        Console.WriteLine(Cache);
        if (!Directory.Exists(Cache)) return;
        var current = File.Exists(Active) ? File.ReadAllText(Active).Trim() : null;
        foreach (var path in Directory.EnumerateFiles(Cache, "*.zip").Order(StringComparer.Ordinal))
        {
            var hash = Path.GetFileNameWithoutExtension(path);
            if (Regex.IsMatch(hash, @"\A[a-f0-9]{64}\z"))
                Console.WriteLine((hash == current ? "* " : "  ") + hash);
        }
    }

    static Sources Verified(byte[] data, string hash)
    {
        if (data.Length > Limit || hash != Sources.Hash(data))
            throw new InvalidDataException("Configuration SHA-256 mismatch");
        return new Sources(data);
    }

    public static Sources Load(string? hash = null)
    {
        if (hash == null && !File.Exists(Active))
            throw new InvalidOperationException("No cached configuration. Run praxis pull or specify --root <repository>.");
        hash ??= File.ReadAllText(Active).Trim();
        return Verified(File.ReadAllBytes(Archive(hash)), hash);
    }
}
