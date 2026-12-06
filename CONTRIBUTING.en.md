🇧🇷 [Português](CONTRIBUTING.md) | 🇺🇸 English

# Contributing

Thank you for wanting to help build Umbral. This is a free, non-profit community project. We accept contributions in **Portuguese or English**.

The full guide — what to install, hardware, roles, pull-request flow, rules, and critical careful notes — is the **[Developer guide](docs/DEVELOPER-GUIDE.md)**. Read it before a large piece of work. This file is only the shortcut.

## What you can do

- **Programming:** Unreal Engine 5 and C++, always with Windows as the initial platform.
- **Art:** 3D modelling, textures, animation, and sound (preferably in Blender, with a redistributable license).
- **Narrative and behaviour:** even if you do not program, you can contribute situations, dialogues, and emotional reactions. Use the [template in `docs/ideias/`](docs/ideias/MODELO.md) and open an issue or a pull request with the completed file.
- **Testing and documentation:** play the playable slices, report bugs, translate, review the ethical tone of scenes.

A **Discord** server will be announced soon, and there will be **community Saturdays**. Until then, the meeting point is this repository.

## Good practice

1. Read the [Briefing](BRIEFING.en.md). Every contribution must respect the **fundamental (immutable) rules**.
2. Open an issue describing the idea or the problem before a large piece of work.
3. Make changes on your own branch (`feat/…`, `fix/…`, `docs/…`) and send a pull request to `main`, with a clear description of what changed. Commit messages in the imperative mood, in Portuguese or English.
4. Do not include Epic assets obtained from Fab, Megascans, or MetaHuman in Git: the license for that content forbids public redistribution.
5. Binary project files (`.uasset`, `.umap`, `.fbx`, `.blend`, textures, audio, and so on) must follow the Git LFS already configured in this repository. Do not commit `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, or secrets (`.env`, `XAI_API_KEY`).
6. Keep the tone of the game: freedom of choice, cause and effect, no religious imposition, and dark scenes that educate — they do not glorify.

More detail, including naming and a FAQ, is in the [developer guide](docs/DEVELOPER-GUIDE.md).

## License

By contributing, you agree to license your contribution under the project’s [MIT license](LICENSE). Contributors keep their credit. The official Umbral name and brand are not for someone else’s commercial use; see the rules in the guide.
