🇧🇷 [Português](CONTRIBUTING.md) | 🇺🇸 English

# Contributing

<p align="center"><img src="docs/marketing/img/arte-02-poster-escolhas-e-renascimentos.jpg" alt="1brau poster: a young man between a community and the city, looking up. You don't choose where you're born. But you choose who you become." width="80%"></p>

> [!IMPORTANT]
> **Current priority: Stage 1 — map the entire city of São Paulo.** The project's total focus right now is only the [mapping](docs/mapeamento/PLAN.en.md). Mapping pull requests are welcome. Contributions for other features (gameplay, characters, NPC AI, syncing with the real city, voting, the Paulista level) wait until mapping is complete.
>
> Right now we are only mapping São Paulo, with the tools already in use: GeoSampa, Google Open Buildings, OpenStreetMap, the Python scripts in [`Tools/city`](Tools/city/) and Cesium in Unreal Engine 5.8, among others. We are looking for new tools and ideas for the mapping: if you have a suggestion, please open an [issue](https://github.com/saulocalderon/Umbral/issues/new) or a [discussion](https://github.com/saulocalderon/Umbral/discussions).

Thank you for wanting to help build 1brau. This is a free, non-profit community project. We accept contributions in **Portuguese or English**.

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

By contributing, you agree to license your contribution under the project’s [MIT license](LICENSE). Contributors keep their credit. The official 1brau name and brand are not for someone else’s commercial use; see the rules in the guide.

## Contact

To reach the project author and owner, the official channel is email **[saulocalderon@gmail.com](mailto:saulocalderon@gmail.com)**. Tool suggestions and ideas can also go to Issues or Discussions.
