using System.Net;
using Praxis;

var cache = Directory.CreateTempSubdirectory("praxis-test-");
try
{
    Environment.SetEnvironmentVariable("PRAXIS_HOME", cache.FullName);
    var path = Path.Join(cache.FullName, "test.zip");
    new Sources(Environment.CurrentDirectory).Pack(path);
    var bytes = File.ReadAllBytes(path);
    var hash = Sources.Hash(bytes);
    var handler = new ReleaseHandler(bytes, hash);
    using var client = new HttpClient(handler);
    await Registry.Download(client, "example/praxis", "latest");
    if (handler.Requests != 2 || !File.Exists(Path.Join(cache.FullName, hash + ".zip")))
        throw new Exception("Expected a release lookup followed by the asset request");
    handler.Corrupt = true;
    try
    {
        await Registry.Download(client, "example/praxis", "v1");
        throw new Exception("Accepted corrupt release");
    }
    catch (InvalidDataException e) when (e.Message.Contains("SHA-256")) { }
    _ = new Bundle(Registry.Load());
    Console.WriteLine("Simulated latest, tag and failed update passed.");
}
finally { cache.Delete(true); }

sealed class ReleaseHandler(byte[] bytes, string hash) : HttpMessageHandler
{
    public int Requests { get; private set; }
    public bool Corrupt { get; set; }

    protected override Task<HttpResponseMessage> SendAsync(HttpRequestMessage request, CancellationToken token)
    {
        const string url = "https://api.github.com/repos/example/praxis/releases/assets/123";
        Requests++;
        HttpContent content = request.RequestUri?.AbsoluteUri switch
        {
            "https://api.github.com/repos/example/praxis/releases/latest" when !Corrupt
                => Metadata(),
            "https://api.github.com/repos/example/praxis/releases/tags/v1" when Corrupt
                => Metadata(),
            url when request.Headers.Accept.Single().MediaType == "application/octet-stream"
                => new ByteArrayContent(Corrupt ? [0] : bytes),
            _ => throw new Exception("Unexpected URL")
        };
        return Task.FromResult(new HttpResponseMessage(HttpStatusCode.OK) { Content = content });

        HttpContent Metadata() => new StringContent($$"""
            { "assets": [ { "id":123, "name":"praxis-config.zip", "digest":"sha256:{{hash}}" } ] }
            """);
    }
}
