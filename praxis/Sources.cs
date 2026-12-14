using System.IO.Compression;
using System.Security.Cryptography;
using System.Text;
using System.Text.RegularExpressions;

namespace Praxis;

// Only portable, relative paths can enter a published archive. Never extract remote entries.
internal sealed class Sources
{
    public string Root { get; }
    public Dictionary<string, string> Files { get; } = new(StringComparer.Ordinal);
    private readonly HashSet<string> names = new(StringComparer.OrdinalIgnoreCase);
    private const int MaxBytes = 16 * 1024 * 1024;
    private long total;

    internal Sources(string root)
    {
        Root = root;
        var folder = Path.Join(root, "harness");
        foreach (var path in Input.Files(folder))
            Add(Path.GetRelativePath(folder, path).Replace('\\', '/'), File.ReadAllBytes(path));
    }

    internal Sources(byte[] data)
    {
        Root = Environment.CurrentDirectory;
        using var zip = new ZipArchive(new MemoryStream(data), ZipArchiveMode.Read);
        foreach (var entry in zip.Entries)
        {
            if (entry.Length > MaxBytes - total || entry.Length <= 0 || Files.Count >= 2048)
                throw new InvalidDataException("Invalid package size");
            var bytes = new byte[checked((int)entry.Length)];
            using var stream = entry.Open();
            stream.ReadExactly(bytes);
            if (stream.ReadByte() != -1) throw new InvalidDataException("Invalid ZIP length");
            Add(entry.FullName, bytes);
        }
    }

    private void Add(string key, byte[] data)
    {
        total += data.Length;
        if (total > MaxBytes || Files.Count >= 2048 || !names.Add(key) || key.Length > 240 ||
            key.Split('/').Any(part => !Regex.IsMatch(part, @"\A[a-zA-Z0-9_-][a-zA-Z0-9._-]*\z")
                || part.EndsWith('.') || Regex.IsMatch(part, @"^(?i:con|prn|aux|nul|com\d|lpt\d)(\.|$)")))
            throw new InvalidDataException($"Invalid package entry: {key}");
        var text = new UTF8Encoding(false, true).GetString(data).TrimStart('\uFEFF').ReplaceLineEndings("\n").Trim();
        if (text.Length == 0) throw new InvalidDataException($"Empty source: {key}");
        Files.Add(key, text + "\n");
    }

    public void Pack(string path)
    {
        using var buffer = new MemoryStream();
        using (var zip = new ZipArchive(buffer, ZipArchiveMode.Create, true))
        {
            foreach (var pair in Files.OrderBy(p => p.Key, StringComparer.Ordinal))
            {
                var entry = zip.CreateEntry(pair.Key);
                entry.LastWriteTime = new DateTimeOffset(2000, 1, 1, 0, 0, 0, TimeSpan.Zero);
                using var output = entry.Open();
                output.Write(Encoding.UTF8.GetBytes(pair.Value));
            }
        }
        var data = buffer.ToArray();
        _ = new Bundle(new Sources(data));
        using var file = File.Open(path, FileMode.CreateNew);
        file.Write(data);
        Console.WriteLine($"{Hash(data)}  {path}");
    }

    public static string Hash(byte[] data) => Convert.ToHexStringLower(SHA256.HashData(data));
}
