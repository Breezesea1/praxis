# Deepening

Use the [architect vocabulary](../SKILL.md). Find a decision repeated across callers. Show how moving it behind one interface reduces what each caller must know. Keep the current structure when a new layer would only forward calls.

Choose the smallest check that can expose a failure across the seam.

- **In process.** Exercise the module directly through a caller. Include an invalid transition or failure.
- **Local dependency.** Use an isolated instance or a faithful substitute. Check the real dependency when the result relies on its semantics, such as transaction isolation.
- **Owned service.** Keep transport details behind the interface. Use an adapter for a real variation. Check the contract across the service boundary when serialization, timeouts or retries matter.
- **External service.** Isolate the calls the module needs. Test error handling with controlled responses. State which assumptions about the provider still need confirmation.

Keep internal seams private. Compare the same observable outcomes before and after the change. Retire a lower-level test only after confirming the remaining checks catch the same failures.
