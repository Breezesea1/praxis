# 0014. Distribute the native CLI and configuration separately

Superseded by [ADR-0015](0015-native-workflow-files.md). The following describes the retired distribution model.

Publish a .NET 11 Native AOT executable per OS and architecture. A release asset named `praxis-config.zip` carries the validated contents of `harness/` including the public names in `praxis.json`. It excludes client installations, evaluation fixtures, the reference clone and user state.

Pull, first install without a cached package and online update contact GitHub. Use GitHub Release metadata with optional process-scoped GH_TOKEN or GITHUB_TOKEN and verify the asset digest before parsing the archive in memory. The repository owner controls both metadata and content. This detects download corruption and does not independently authenticate a publisher. Trust the chosen repository before loading any instructions. Local imports require a digest from a trusted channel.

Cache by SHA-256 under the user's local application data directory or PRAXIS_HOME. Replace the current pointer only after validation. Local builds use --root and never consult the cache. Export writes a new directory. Client activation and remote publication remain separate actions.
