# When to Use

Use Codex when a cross-model perspective or tool genuinely helps (delegation is opt-in, not mandatory):

- **Code/diff review & security audits** — finder or adversarial-refuter passes over a diff, or security verification of auth, input validation, paths, crypto, or secrets (running dual-use security payloads here also keeps them out of the root Claude session).
- **Bug diagnosis & second opinions** — subtle races, state corruption, unfamiliar protocols, or breaking a deadlock.
- **Parallel bounded sweeps** — N-unit test conversions, migrations, or mechanical refactors fanned out across parallel lanes.
- **Image generation (`$imagegen`)** — logos, banners, illustrations (see `reference/imagegen.md`).
- **Disposable throwaway scripts** — bulk munging or scratch harnesses out of production paths.
