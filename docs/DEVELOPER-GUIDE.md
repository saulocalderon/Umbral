🇧🇷 [Português](GUIA-DO-DESENVOLVEDOR.md) | 🇺🇸 English

# Developer guide — 1brau

Everything you need to join the project, install the tools, contribute, and respect the rules that hold the game together.

1brau is a free, open-source, non-profit open-world game, conceived as a tool for spiritual education. The primary platform for development and builds is **Windows**. Documentation, Blender art, and design ideas are welcome in any language, and also from macOS or Linux.

We accept contributions in **Portuguese or English**.

---

## Contents

1. [Quick overview and immutable rules](#1-quick-overview-and-immutable-rules)
2. [Hardware requirements](#2-hardware-requirements)
3. [What to install, and how](#3-what-to-install-and-how)
4. [Clone and open the project](#4-clone-and-open-the-project)
5. [How to take part](#5-how-to-take-part)
6. [Rules](#6-rules)
7. [Careful notes](#7-careful-notes)
8. [Folder structure and conventions](#8-folder-structure-and-conventions)
9. [FAQ and troubleshooting](#9-faq-and-troubleshooting)

---

## 1. Quick overview and immutable rules

Start with the **[1brau Briefing](../BRIEFING.en.md)**. It holds the game’s core ideas and the **12 fundamental (immutable) rules** on which the whole of 1brau is built.

Every contribution — code, Blueprint, art, audio, situation, or dialogue — **must respect those rules**. They can be deepened and calibrated, but the principle of each one stays. In short:

1. You are born at random (there is no birth-selection menu).
2. The game is actions and reactions (visible cause and effect).
3. There are locks and controls, so the world and the educational purpose do not break.
4. Each life has a lifespan, proportional to the conditions of that incarnation.
5. Wrongdoing makes one side easier (money, shortcuts) and collects on the other (karma, the Umbral, the next birth).
6. In the first life you remember nothing and have no access to the process; access grows life after life.
7. Death does not end the game: it is a passage to the plane that matches your frequency.
8. Inner progress is not lost: it is stored in the *paracérebro* (para-brain) and follows you into the next life.
9. Negative karma emits magnetism; the world and other people react to it.
10. Freedom of choice, with no religious imposition and no tradition singled out as superior.
11. The project is open, free, and non-profit. Being open source does not take authorship away from Saulo Ramos Calderon.

Sibling documents:

- [About the creator, the goals, and how to make the game well](ABOUT.en.md)
- [Karma system](design/karma-system.en.md)
- [NPC AI](design/npc-ai.en.md)
- [Community situation template](ideias/MODELO.md) (Portuguese template; you may fill it in English)
- [Contributing](../CONTRIBUTING.en.md) (short version; this guide is the full detail)

---

## 2. Hardware requirements

Official Epic source, checked on 6 December 2026: [Hardware and Software Specifications for Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine).

### Minimum (to open the editor and work carefully)

Epic’s official documentation lists minimum **software** requirements and a **recommended** hardware profile, not a rigid “minimum GPU/RAM” table. In practice, for Windows development:

| Item | Practical guidance |
| --- | --- |
| OS | Windows 10 22H2 (64-bit) or Windows 10 Enterprise 21H2, matching the [official minimum to run the engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) |
| CPU | Quad-core Intel or AMD, 2.5 GHz or faster |
| Memory | 16 GB of RAM is a tight floor; the editor and shader compiles will suffer. Prefer 32 GB |
| GPU | DirectX 12 compatible, with up-to-date drivers. Without that, Nanite and Lumen are compromised |
| Disk | SSD, with plenty of headroom (see below) |

### Recommended (comfortable UE5 development)

From Epic’s official recommended hardware table:

| Item | Official requirement |
| --- | --- |
| OS | Windows 11 |
| CPU | Quad-core Intel or AMD, 2.5 GHz or faster |
| Memory | 32 GB of RAM |
| Graphics RAM | 8 GB or more |
| GPU | DirectX 12 compatible graphics card with the latest drivers |

Epic notes that some features still run on DirectX 11, but recommends DirectX 12 for most games. For **Lumen with hardware ray tracing** and MegaLights, the docs call for a GPU from the **NVIDIA RTX 2000 series or newer**, **AMD RX 6000 series or newer**, or **Intel Arc A-Series or newer**, with Shader Model 6 enabled in the project. **Nanite** and Virtual Shadow Maps require DirectX 12 with Shader Model 6 (and atomics). Details: the same [specifications page](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine), section *Requirements for UE5 Rendering Features*.

For local C++ compilation, Epic suggests a practical baseline of a machine with **12 to 16 cores** when distributed compilation is not in use.

In-game performance target (see [ABOUT.en.md](ABOUT.en.md)): **RTX 3060 / RTX 3070** laptops should run the playable slice at an acceptable quality. That is a *playtest* target, not the minimum to open the editor.

### Disk space

Budget this honestly. Typical figures, not an exact Epic promise:

- A **Unreal Engine 5** install: about **60–100 GB or more**, depending on the version and components (platform targets, templates, debug symbols).
- On top of the engine: the project, the **Derived Data Cache** (shaders, Nanite, compression), `Saved/`, packaged builds, and Visual Studio often need **another 100 GB**.
- Put the engine and the project on a **large SSD** (preferably dedicated, or with a lot of free space). A spinning HDD makes the editor and shader compilation too slow for daily work.
- A healthy starting point is **200 GB free** on that SSD, before the project even grows.

---

## 3. What to install, and how

Primary platform: **Windows 10 or Windows 11**. The order below avoids rework.

### 3.1 Git and Git LFS

This repository is already set up for Git LFS (see `.gitattributes`). Without LFS, binaries download as pointers and the Unreal project will not open properly.

In PowerShell or Command Prompt, with [winget](https://learn.microsoft.com/windows/package-manager/winget/):

```powershell
winget install --id Git.Git -e --source winget
winget install --id GitHub.GitLFS -e --source winget
```

Close and reopen the terminal, then:

```powershell
git --version
git lfs version
git lfs install
```

`git lfs install` enables LFS for your Git user account (per machine, not per repository). Do this **before** cloning.

### 3.2 Epic Games Launcher and Unreal Engine 5

1. Install the launcher:

   ```powershell
   winget install --id EpicGames.EpicGamesLauncher -e --source winget
   ```

   Or download it from [https://store.epicgames.com/download](https://store.epicgames.com/download).
2. Sign in with **your Epic account** (free). Unreal only installs after login.
3. Under *Unreal Engine* → *Library* → *Engine versions* → *Install*, pick the engine version.

**Unreal Engine 5 version for this project: 5.8 (5.8.4).** `Umbral.uproject` pins `"EngineAssociation": "5.8"`. **Everyone on the team must use exactly the same version (5.8.x)**. Mixed versions break assets, modules, and CI. Do not install “any 5.x”, and do not let the editor “convert” the project to another version.

If the team ever decides to move up a version, that is a collective decision: update this paragraph and the `.uproject` in the same PR.

**Cesium for Unreal plugin (real São Paulo map and terrain):** version **2.32.0** for UE 5.8 (`CesiumForUnreal-58-v2.32.0.zip` from [CesiumGS/cesium-unreal releases](https://github.com/CesiumGS/cesium-unreal/releases)). Extract it into `Plugins/CesiumForUnreal/` inside the project. That folder is in `.gitignore` (over 1 GB of binaries), so each person installs their own; `Umbral.uproject` already enables the plugin. It compiles together with the project the first time (slow).

Install the engine on the large SSD. The launcher lets you choose the drive and folder at install time.

Docs: [Install Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/install-unreal-engine).

### 3.3 Visual Studio (C++)

1brau will be a **C++ and Blueprint** project. People who only write situations or model in Blender do not need Visual Studio. Anyone who opens the `.uproject` to program or to generate project files does.

Official source, checked on 6 December 2026: [Setting Up Visual Studio for Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine).

The Community edition is free and sufficient.

**Which Visual Studio to install** depends on the UE version the project pins (official compatibility table on the same page):

| Unreal Engine | Visual Studio (official summary) |
| --- | --- |
| 5.4 to 5.7 | Visual Studio **2022** (17.8 or later; 17.14 recommended on 5.6/5.7) |
| 5.7 | VS 2022 is the default; VS 2026 is listed as experimental |
| 5.8 or 5.9 | Current docs ask for **Visual Studio 2026** for general development (VS 2022 17.14+ still appears in the 5.8 table, with caveats). Recheck the official page when the version is pinned |

The project is pinned to **UE 5.8**. Epic points to Visual Studio 2026 for general development on 5.8, but **Visual Studio 2022 Community 17.14** (MSVC 14.44 toolchain, workloads *Game development with C++* and *Desktop development with C++*) built the 1brau project successfully on UE 5.8.4 and is what the main project machine uses. Anyone who prefers VS 2026 should follow Epic official page. Do not mix toolchains on the same branch.

**Workloads** to tick in the installer (*Workloads* tab), matching what Epic asks for:

- **Game development with C++**
- **Desktop development with C++**
- **.NET desktop development**
- **.NET Multi-platform App UI development** (required in the current documentation)

**Components**, in the *Installation details* panel, under *Game development with C++*:

- C++ profiling tools
- C++ AddressSanitizer (recommended)
- **Windows 10 or 11 SDK** — the official page cites 10.0.18362 as a floor, and in the software table a minimum of **10.0.22621.0**, recommended **10.0.26100 or newer**
- Unreal Engine installer (optional, but listed by Epic)
- The installer pulls in the matching **MSVC** and **.NET**; if Visual Studio warns about missing components when you open the `.sln`, accept *Install*

Example with winget (Visual Studio 2022 Community; adjust workloads if you need VS 2026):

```powershell
winget install --id Microsoft.VisualStudio.2022.Community -e --source winget --override "--wait --passive --add Microsoft.VisualStudio.Workload.NativeGame --add Microsoft.VisualStudio.Workload.NativeDesktop --add Microsoft.VisualStudio.Workload.ManagedDesktop --includeRecommended"
```

Then open **Visual Studio Installer** → *Modify* and confirm the workloads and the Windows SDK are actually ticked. `winget` alone sometimes leaves a component out.

If this is the first time Unreal runs on the machine, the launcher installs prerequisites (including redistributables). Anyone who built the engine from source should run the installer under `Engine/Extras/Redist/en-us/`, as Epic describes in the same documentation.

### 3.4 Blender

For modelling, UVs, and export (FBX/glTF) into Unreal:

```powershell
winget install --id BlenderFoundation.Blender -e --source winget
```

Or download from [https://www.blender.org/download/](https://www.blender.org/download/). Anyone can model in Blender on Windows, Mac, or Linux; final integration and import into the project happen on Windows.

### 3.5 Optional: VS Code or Rider

Epic also documents support for **VS Code** and **JetBrains Rider** instead of Visual Studio for C++ editing. They are not required. If you use one of them, still install the C++ workloads and the Windows SDK (the engine needs the MSVC compiler on Windows).

### 3.6 macOS and Linux

- **macOS and Linux** are fine for: documentation, issues, the template in `docs/ideias/`, and art work in Blender.
- **Windows is required** to generate project files, compile, package, and validate the game in this repository, while the first platform is Windows.
- People on a Mac can follow development through remote access to a Windows machine, if they have one. That does not replace the official Windows build.

### 3.7 Quick check on Windows

In a terminal:

```powershell
git --version
git lfs version
git lfs env
```

In *Apps*: Epic Games Launcher, Visual Studio 2022 (or the edition that matches the UE version), Blender. In the Epic launcher: Unreal Engine at the project’s agreed version, once it exists.

---

## 4. Clone and open the project

The public repository is [https://github.com/saulocalderon/Umbral](https://github.com/saulocalderon/Umbral).

It holds the Unreal Engine 5.8 project (`Umbral.uproject`, the C++ module in `Source/`, and the content in `Content/`), the settings in `Config/`, the mapping scripts in `Tools/`, and the documentation in `docs/`, plus the license, `.gitignore`, `.gitattributes` (LFS), and `.env.example`.

### 4.1 Clone

Fork on GitHub if you are contributing from outside, then:

```powershell
git clone https://github.com/YOUR_USER/Umbral.git
cd Umbral
git lfs install
git lfs pull
```

For a direct clone of the official repository (read-only, or if you have push access):

```powershell
git clone https://github.com/saulocalderon/Umbral.git
cd Umbral
git lfs install
git lfs pull
```

If you skip `git lfs pull`, `.uasset` files, textures, audio, and meshes may be left as LFS pointers (a few bytes). See the [FAQ](#9-faq-and-troubleshooting).

### 4.2 Open the project in Unreal

1. Confirm the installed Unreal version is **the same** one declared in the `.uproject` (5.8), and that the Cesium for Unreal plugin is in `Plugins/CesiumForUnreal/` (see [section 3.2](#32-epic-games-launcher-and-unreal-engine-5)).
2. Right-click the `.uproject` → *Generate Visual Studio project files* (or, in Unreal, *Tools* → *Refresh Visual Studio Project*).
3. Open the `.uproject` in Unreal Editor, or open the `.sln` in Visual Studio and build the game target (*Development Editor*, *Win64*).
4. If the editor asks to rebuild modules, accept. The first launch compiles shaders and can take a long time; leave the machine on and the SSD with free space.

Do not commit generated files: `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `.sln`, `.vs/` — they are already in `.gitignore`.

Copy `.env.example` to `.env` (on your machine only) when you work with the NPC API. Never commit `.env`.

---

## 5. How to take part

### 5.1 Roles

You do not need to program to help.

| Role | What you do |
| --- | --- |
| C++ / Blueprint programming | Gameplay, karmic systems, tools, AI integration, UI |
| 3D modelling | Scenes and props, preferably in Blender, with a compatible license |
| Texturing / lookdev | Original or redistributable materials and textures |
| Animation | Characters, light cinematics, NPC previews |
| Sound | Ambience, Foley, original music with a clear license |
| Writing (no programming) | Situations, dialogues, and emotional reactions using the [template in `docs/ideias/`](ideias/MODELO.md) |
| Testing | Play the playable slices, report bugs, feel whether Rule 5 (compensation) is clear |
| Documentation | Translation, clearer guides, ethical review of scenes |

A **Discord** server will be announced soon. In parallel, we plan **community Saturdays** — sessions to align tasks, review PRs, and play whatever is playable together. Until Discord exists, the meeting point is this repository (issues and pull requests).

### 5.2 Flow: fork, branch, and pull request

1. Open an **issue** describing the idea or the problem before a large piece of work. That way we avoid two PRs on the same binary file.
2. Fork (if you do not have permission on the repo) and create a **branch** from `main`.
3. Work on the branch, with clear commits.
4. Open a **pull request** into `main`, explaining what changed, how you tested it, and which Briefing rules the change supports.
5. Wait for **code review**. Do not merge your own substantial change without another pair of eyes, when someone is available to review.
6. Reply to comments; update the same branch (do not open a new PR for the same topic).

### 5.3 Branch names

Use a prefix and a short summary, lowercase, with hyphens:

```text
feat/npc-magnetism
fix/lfs-gitignore
docs/developer-guide
art/liberdade-sidewalk
design/market-stall-situation
chore/update-gitignore
```

Usual prefixes: `feat/`, `fix/`, `docs/`, `art/`, `audio/`, `design/`, `chore/`.

### 5.4 Commit messages

**Imperative** mood, in **Brazilian Portuguese or English** (both are welcome). A short sentence that completes “this commit…”.

Good:

```text
Add karmic scoring for the traffic provocation
Fix NPC speech fallback when the API fails
Document the Epic asset ban in the guide
```

Avoid: `tweak`, `wip`, `update files`, `whatever the editor suggested`.

### 5.5 Issues and labels

Use issues for bugs, design proposals, art tasks, and questions. When labels are created on the repository, the intended use is:

- `bug`, `enhancement`, `docs`, `art`, `design`, `good first issue`
- `precisa-de-discussao` — challenges or deepens a rule; waits for the author or a design review
- `bloqueado` — depends on something the Briefing has not defined yet (for example, karma types 2 and 3)

Do not invent karma types 2 and 3, extra names for the lower planes, or mechanics that contradict an immutable rule. Leave open what the Briefing left open.

### 5.6 Code and content review

- C++ and Blueprints: at least one review from someone who knows the area, when the team can provide it.
- Art and audio: check the license and the correct folder **before** merge.
- Situations and dialogue: 1brau’s tone, cause and effect, and ethical care with dark scenes (educate, do not glorify).
- When CI exists (automated builds, lint, LFS checks), the PR needs to pass the checks.

---

## 6. Rules

1. **Respect the immutable rules in the [Briefing](../BRIEFING.en.md).** A contribution that weakens them does not land, however elegant the code is.
2. **Code of conduct (summary).** Treat people with respect. There is no room for hate, harassment, discrimination, or personal attacks. 1brau is not a stage for proselytizing or imposing religion — not in the game, not in the repository, and not on the future Discord. Design disagreement is discussed on the merits, calmly.
3. **Project brand.** The MIT license covers the code and associated documentation, under the terms in [LICENSE](../LICENSE). That does **not** authorize commercial use of the official *1brau* name, brand, and identity as if they were yours: do not present a fork as “the” 1brau, do not sell the name, and do not use the channel’s or the game’s communication to look like the official project. Authorship of the work belongs to Saulo Ramos Calderon.
4. **License of contributions.** By contributing, you agree to license your contribution under the repository’s [MIT](../LICENSE) license.
5. **Credit.** Contributors keep their credit. Names go into the game credits and into Git history. Do not erase someone else’s authorship. Do not commit under another person’s name.

---

## 7. Careful notes

These points prevent legal, technical, and ethical harm. Please read them carefully.

### 7.1 Never commit Epic assets or third-party content without a compatible license

**Do not put in Git** (not even via LFS) content obtained from **Fab**, **Megascans**, **MetaHuman**, the Epic marketplace, or any package whose license **forbids public redistribution**. Epic’s license for that content bars publishing it in a public repository. You may use it **on your machine only**, for local development. Folders such as `Content/Megascans/`, `Content/Fab/`, and `Content/MetaHumans/` are already in `.gitignore`.

In the public repository, only include:

- **original** assets of yours or of the community, with the license noted;
- or **CC0** / **CC BY** content (or an equivalent that is clearly redistributable), with the required attribution and a license file or a record in `docs/` or next to the asset.

When in doubt, do not commit. Open an issue.

### 7.2 Binaries through Git LFS only, and GitHub’s quota

`.uasset`, `.umap`, FBX, Blend, textures, audio, and the other types listed in `.gitattributes` already go through **Git LFS**. Do not force Git to version those files as text.

GitHub includes a **limited quota of LFS storage and monthly bandwidth**. Check the current figures in [About Git Large File Storage](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage). Exceeding the quota blocks clone and pull for the whole team. So: do not upload unnecessary packs, do not duplicate 8K textures “just to try”, and prefer formats and resolutions that fit the current slice.

### 7.3 Never commit secrets

- Do not commit `.env`, keys, tokens, or `XAI_API_KEY`.
- The repository only ships [`.env.example`](../.env.example), **with no secret value**.
- The Grok (xAI) API key is provided by the project’s author and lives only in the local environment (and, later, on a server the project controls). In a player build, the key does **not** travel inside the client. See [NPC AI](design/npc-ai.en.md).
- If a key leaks in a commit, it must be **revoked** in the provider’s console; deleting the file in a later commit is not enough.

### 7.4 Merging `.uasset` and `.umap` files

Unreal assets are **binary**: Git **cannot merge** two edits to the same asset. If two people edit the same `.uasset` on different branches, someone loses work.

- Agree who touches which asset (issue or Discord).
- Use **`git lfs lock`** on the file before editing, and `git lfs unlock` after the push, once file locking is enabled on the repository.
- Prefer several smaller assets over one “super map” that everyone has to edit on the same day.

### 7.5 Do not version Unreal or IDE junk

Do not commit `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `Build/`, `.vs/`, `.sln`, `.xcworkspace`. If Git suggests them, the `.gitignore` missed a path — mention it in the PR, do not force-add.

### 7.6 One Unreal version for everyone

Everyone uses the same UE version, the one the `.uproject` declares. Do not “upgrade the engine on your PC” and commit the project on a new version without team agreement.

### 7.7 Sensitive themes and 1brau content

The game deals with crime, death, the Umbral (a dense lower astral plane), *falanges* (phalanxes / factions), and hard tasks. That exists to **educate** about cause and effect, not to **glorify** harm, violence, or humiliation.

- Dark scenes need a pedagogical purpose and a narrative/ethics review.
- No graphic sexual content.
- No use of the image or identity of **real people** (do not model, record, or name a real person without formal authorization — and, as a rule, do not do that in this project).
- NPCs are fiction, even when the setting is real São Paulo.

### 7.8 Privacy of player data

When there are accounts, multiplayer, or telemetry: collect the minimum, explain what is stored, do not commit player dumps, and do not expose personal data in issues, logs, or debug clips. The game is online by design: people connect and share the same world. Early development builds start in local, single-player mode, before networking (dedicated servers / Epic Online Services) is added; the privacy rule already applies so we do not build a bad habit.

Gameplay code should be written replication-ready from the start: server-authoritative, using Unreal Engine replication, even while the prototype still runs locally.

### 7.9 NPC AI cost and quality

The Grok (xAI) API has a per-token cost and a rate limit. Do not call the model every frame, or for every passer-by. Use a queue, a cache, fallbacks, and a call cap, as described in [NPC AI](design/npc-ai.en.md). Measure it in the prototype. A living scene with a few good calls is better than an “intelligent” world and an impossible bill.

---

## 8. Folder structure and conventions

Proposed layout for when the Unreal project lands in the repository (names can be adjusted in the engine’s first commit, but the prefixes below should be consistent from day one):

```text
Umbral/
  README.md
  BRIEFING.md
  CONTRIBUTING.md
  LICENSE
  .gitignore
  .gitattributes
  .env.example
  docs/                    # briefing, guides, design, community ideas
  Config/                  # project .ini files (when they exist)
  Source/                  # game C++
    Umbral/
      Public/
      Private/
  Content/
    Characters/
    Maps/
    Blueprints/
    Meshes/
    Materials/
    Textures/
    Animations/
    Audio/
    UI/
    VFX/
    Cinematics/
    Data/                  # Data Assets, Data Tables
    AI/                    # Behavior Trees, StateTrees, Blackboards
  Plugins/                 # redistributable plugins only, with a clear license
```

Documentation stays under `docs/`. Community situations stay under `docs/ideias/`.

### Naming prefixes (Unreal)

Use PascalCase after the prefix. Avoid spaces and accents in asset names.

| Prefix | Type |
| --- | --- |
| `BP_` | Actor / gameplay Blueprint |
| `WBP_` | Widget Blueprint (UI) |
| `SM_` | Static Mesh |
| `SK_` | Skeletal Mesh |
| `SKEL_` / `PHYS_` | Skeleton / Physics Asset |
| `T_` | Texture |
| `M_` | Material |
| `MI_` | Material Instance |
| `A_` / `AS_` | Animation / Anim Sequence |
| `ABP_` | Anim Blueprint |
| `BT_` | Behavior Tree |
| `BB_` | Blackboard |
| `ST_` | StateTree |
| `DT_` | Data Table |
| `DA_` | Data Asset |
| `E_` | Enum (or a clear C++ suffix) |
| `BPI_` | Blueprint Interface |
| `P_` / `NS_` | Niagara |
| `SFX_` / `MUS_` / `CUE_` | Sound, music, Sound Cue |
| `LS_` | Level Sequence |
| `LVL_` or a map name | Level / `.umap` (e.g. `LVL_Liberdade_01`) |

In C++, follow Epic’s conventions: `A` for Actors, `U` for UObjects, `F` for structs, `I` for interfaces, `E` for enums, and correct `UCLASS` / `UPROPERTY` / `UFUNCTION` macros. Identifiers in English; comments may be in Portuguese or English.

---

## 9. FAQ and troubleshooting

### The clone looks “light” and assets will not open / files are only a few bytes

Git LFS did not pull the content. Check:

```powershell
git lfs install
git lfs pull
git lfs ls-files
```

If `git lfs ls-files` lists the files but the size on disk is a pointer, the `pull` failed (network, authentication, or the **LFS bandwidth quota**). Do not commit those pointers while “fixing” the asset on top.

### Visual Studio or Unreal complains about missing components

Open Visual Studio Installer → *Modify* and tick the workloads in [section 3.3](#33-visual-studio-c), including the Windows SDK. When you first open the `.sln`, if a missing-components warning appears, accept *Install*. Also install the [engine prerequisites](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) if you did not use the launcher.

### The first editor launch is taking a very long time (shaders)

That is expected. Unreal compiles shaders and fills the Derived Data Cache. Leave the machine on, avoid putting Windows to sleep in the middle, and do not wipe the DDC every session. On a spinning disk the wait explodes: use an SSD. Close other heavy programs and keep RAM free.

### Disk space ran out during install or in the editor

The engine, the DDC, and Visual Studio fill a disk quickly. Free space, move the DDC to an SSD with headroom (Unreal: *Editor Preferences* → *Derived Data Cache*), and do not install UE on the system partition if that partition is small. Without free space, the editor corrupts caches and builds fail in confusing ways.

### “Engine version mismatch” when opening the `.uproject`

You are not on the same Unreal version as the project. Install the agreed version; do not let the editor “convert” the project to a newer version and then commit that without team agreement.

### Can I do all development on a Mac?

You can write documentation, ideas, and Blender models. To compile and validate the game in this repository, use Windows (or a remote Windows machine). The first platform is Windows.

### Where do I put the xAI key?

Only in a local `.env` (not versioned) or in an environment variable on your machine. Never in Git, never in a screenshot pasted into an issue.

### May I send a PR that “fills in” karma types 2 and 3?

No. The author has not detailed them yet. The Briefing asks that they not be invented along the way.

---

If this guide does not cover your question, open an issue. If the question is about a game rule, the document that prevails is the [Briefing](../BRIEFING.en.md).

*1brau — Developer guide · Project community · 6 December 2026*
