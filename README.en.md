<p align="center"><img src="docs/img/capa-1brau.jpg" alt="1brau — You don't choose where you're born. But you choose who you become." width="100%"></p>

🇧🇷 [Português](README.md) | 🇺🇸 English

# 1brau

> [!IMPORTANT]
> **Current priority: Stage 1 — map the entire city of São Paulo.** The project's total focus right now is only the [mapping](docs/mapeamento/PLAN.en.md). Mapping pull requests are welcome. Contributions for other features (gameplay, characters, NPC AI, syncing with the real city, voting, the Paulista level) wait until mapping is complete.
>
> Right now we are only mapping São Paulo, with the tools already in use: GeoSampa, Google Open Buildings, OpenStreetMap, the Python scripts in [`Tools/city`](Tools/city/) and Cesium in Unreal Engine 5.8, among others. We are looking for new tools and ideas for the mapping: if you have a suggestion, please open an [issue](https://github.com/saulocalderon/Umbral/issues/new) or a [discussion](https://github.com/saulocalderon/Umbral/discussions).

> **[1brau Briefing](BRIEFING.en.md)** — the game’s core ideas and the **fundamental (immutable) rules** on which it is entirely built.
>
> **[Developer guide](docs/DEVELOPER-GUIDE.md)** — what to install, how to take part, rules, and careful notes. Read this guide before you clone the project to program.
>
> **[About the creator, the goals, and how to make the game well](docs/ABOUT.en.md)**
>
> **[Roadmap](ROADMAP.en.md)** — the project stages. Current stage: **mapping the whole city of São Paulo** ([mapping plan](docs/mapeamento/PLAN.en.md)).

1brau is a free, open-source, non-profit open-world game, conceived as a tool for spiritual education. In it, the player lives successive incarnations and experiences, in practice, the law of cause and effect: every choice — honest or dishonest, patient or aggressive — has consequences that do not end with death. Those consequences follow the spirit into the Umbral (a dense lower astral plane), the spiritual region toward which those who lived at a low vibration are drawn; they shape how long one remains there and the conditions of the next reincarnation. Inner progress is stored in the *paracérebro* (para-brain), the system that keeps the virtues you have earned from one life to the next, even when material conditions change completely. The setting is real São Paulo, with a focus on Avenida Paulista and the Liberdade neighbourhood.

1brau is an online game: players connect and share the same world.

The game does not aim to convert anyone or to impose a religion. It offers an experience in which the player personally observes and feels the results of their choices.

The project accepts contributions in **Portuguese or English**.

<table>
<tr>
<td width="33%"><img src="docs/marketing/img/arte-08-olhar-sobre-a-cidade.jpg" alt="1brau concept art: a woman looks out over the avenue at dusk, between a community and the city centre." width="100%"></td>
<td width="33%"><img src="docs/marketing/img/arte-04-menina-correndo-na-comunidade.jpg" alt="1brau concept art: a girl runs and smiles in a community square." width="100%"></td>
<td width="33%"><img src="docs/marketing/img/arte-12-rua-da-comunidade-ao-anoitecer.jpg" alt="1brau concept art: a young man looks down a community street at dusk." width="100%"></td>
</tr>
</table>

[Art gallery and marketing kit](docs/marketing/README.en.md)


## Who created it

**Saulo Ramos Calderon** is the author of 1brau and the creator of the YouTube channel [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (“Spirituality with Simplicity and Feet on the Ground”, @saulocalderon), with about 325 thousand subscribers (December 2026). He talks about spirituality in a simple, grounded way. He was born in Santos (São Paulo state) and lives in São Paulo. He had been thinking about this game for a long time; the idea took shape during a live stream on his channel.

The **[About 1brau](docs/ABOUT.en.md)** page covers who he is (only what is public), the project’s goals, the game’s ideas, and a concrete plan for making the game genuinely well made.

## Main mechanics

- **Birth and limitations:** each life begins with a birth in a drawn condition (rich or poor, in different neighbourhoods and contexts). Regardless of social condition, the character is born without certain social and emotional skills — such as patience and automatic kindness — which have to be earned.
- **Paracérebro (para-brain):** what the character truly develops — virtues, self-control, understanding — is recorded in the para-brain and follows the spirit into the next life.
- **Ethical path and temptation:** studying, working honestly, and holding back in the face of provocation bring the character closer to the virtues. Crime offers fast money; the game does not forbid that shortcut, it only records it and returns the consequences.
- **Karma and magnetism:** stealing, killing, or acting with malice accumulates negative karma, which makes the next incarnation harder. Anyone who carries that weight emits a magnetism of aggressiveness: NPCs and other players become more likely to turn hostile.
- **Death does not end the game:** upon discarnation (*desencarne*), the spirit goes to the plane that matches the frequency it vibrated at. Those who acted badly remain in the Umbral for a time proportional to the harm done (counted in real days), and may join *falanges* (phalanxes / factions) and carry out tasks until they are freed. At the extreme limit, the character loses the right to reincarnate on Earth and is sent into planetary exile.
- **Spirituality modules:** the player can encounter various practices and traditions (such as meditation and contact with different religions) from the inside, without the game declaring one of them superior.

## Technologies

The first platform is Windows. The planned foundation of the project is:

- **Unreal Engine 5** — game engine, rendering, and open world
- **Blender** — 3D modelling of scenes and objects
- **OpenStreetMap / Cesium** — geographic reproduction of São Paulo
- **MetaHuman** — realistic human characters (local use only; not committed to the public repository)
- **Epic Online Services** — connecting players in the same world
- **NPC AI** — character dialogue and emotional reactions
- **Git with Git LFS** — versioning of code and large files, open to the community

The full install walkthrough is in the [developer guide](docs/DEVELOPER-GUIDE.md).

## First version

For the project to be viable and for the community to see results early, the first version is a small, complete slice of the experience:

- a playable area in the **Liberdade** neighbourhood and along a **stretch of Avenida Paulista**
- **one complete life:** birth in a drawn condition, initial limitations, moments of provocation, and the choice between the ethical path and crime
- **death and passage through the Umbral:** discarnation, routing according to the frequency vibrated, and a stay in the Umbral

That slice should demonstrate the game’s central principle: choices made in life have consequences that continue after death. The rest of the city, the full reincarnation cycle, and planetary exile are left for later versions.

The [concept document index](docs/README.md) describes the vision, mechanics, and scope in more detail. A PDF will be added to that folder soon.

## Documentation

- **[1brau Briefing](BRIEFING.en.md)** — core ideas and fundamental rules that cannot be removed
- **[Developer guide](docs/DEVELOPER-GUIDE.md)** — setup, how to take part, rules, and careful notes
- **[About 1brau](docs/ABOUT.en.md)** — the creator, the goals, the ideas, and how to make the game well
- **[Roadmap](ROADMAP.en.md)** — project stages: 1) map the city, 2) appearance and proportion patterns, 3) weighted random birth
- [São Paulo mapping plan](docs/mapeamento/PLAN.en.md) — sources, licences, pipeline, and how to help
- [Karma system](docs/design/karma-system.en.md) — ordinary karma, birth, frequency, and the eight planes
- [NPC AI](docs/design/npc-ai.en.md) — personality, magnetism, and the Grok (xAI) API
- [Community situation template](docs/ideias/MODELO.md) — for proposing dialogues and emotional reactions (the template is in Portuguese; you may fill it in English)
- [Art and marketing](docs/marketing/README.en.md) — concept art gallery and press kit

Portuguese originals: [README](README.md), [Briefing](BRIEFING.md), [Roadmap](ROADMAP.md), [Mapeamento](docs/mapeamento/README.md), [Guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md), [Sobre](docs/SOBRE.md), [Sistema kármico](docs/design/sistema-karmico.md), [IA dos NPCs](docs/design/ia-dos-npcs.md).

## How to contribute

1brau is a community project. We need:

- **programmers** (Unreal Engine 5 / C++)
- **3D modellers** and **texture artists**
- **animators**, **sound**, and **testers**
- **people who do not program:** the community can also contribute by writing **dialogues, situations, and emotional reactions**, which will feed NPC behaviour. Use the [template in `docs/ideias/`](docs/ideias/MODELO.md) to send a proposal.

A **Discord** server will be announced soon, and there will be **community Saturdays**. Until then, open an issue or a pull request in this repository.

Read the **[developer guide](docs/DEVELOPER-GUIDE.md)** (full) and the [short contributing guide](CONTRIBUTING.en.md).

## Epic Games assets

Do not commit Epic assets obtained from Fab, Megascans, or MetaHuman to this repository. The license for that content **forbids public redistribution**. They may be used in local development, but they must not enter Git (not even via Git LFS).

## License

This project is under the [MIT](LICENSE) license. Copyright (c) 2026 Saulo Ramos Calderon.

## Author

**Saulo Ramos Calderon**

YouTube channel [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (@saulocalderon)

## Contact

Official channel to reach the project author and owner: **[saulocalderon@gmail.com](mailto:saulocalderon@gmail.com)**
