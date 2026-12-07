🇧🇷 [Português](SOBRE.md) | 🇺🇸 English

# About 1brau

Who created the game, what it is for, which ideas must not be lost, and how the community can make it genuinely well made.

<p align="center"><img src="marketing/img/arte-01-poster-o-jogo-da-sua-jornada.jpg" alt="1brau poster: a young man on the avenue, a birth, and the spiritual plane. You don't choose where you're born. But you choose who you become." width="80%"></p>

---

## Who created it

**Saulo Ramos Calderon** is the author of 1brau and the creator of the YouTube channel [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (“Spirituality with Simplicity and Feet on the Ground”, @saulocalderon). As of December 2026, the channel has about **325 thousand subscribers**. There, Saulo talks about spirituality in a simple, grounded way.

He was born in Santos (São Paulo state) and lives in São Paulo.

Saulo had been thinking about this game for a long time. The idea **took shape** (*ganhou corpo*) during a live stream on his channel — it stopped being only a long-held thought and became a project the community can build together. Authorship of the work is his; the building is for anyone who wants to contribute. Being open source does not take that authorship away.

Channel: [https://www.youtube.com/@saulocalderon](https://www.youtube.com/@saulocalderon)

---

## Goals

1brau was conceived as a **tool for spiritual education for the world**, not as a product to sell:

- Be **100% free**, **open source**, and **non-profit**.
- Show, in practice, the **law of cause and effect**: every choice has a consequence that does not end with death.
- Do this **without converting anyone and without imposing a religion**. Players may encounter practices and traditions from the inside, if they wish; the game does not single one out as superior.
- Prefer **feeling** the consequences to hearing a lecture. A game in which someone lives the dilemma teaches more than a talk they only listen to.
- Be built as a **community**, with programmers, artists, writers, and testers, in Brazil and worldwide. We accept contributions in Portuguese or English.

---

## The game’s ideas

The governing document is the **[Briefing](../BRIEFING.en.md)**, with the **11 fundamental (immutable) rules**. What follows is only a portrait, for anyone who arrives through this page.

The player lives **successive incarnations**. Each life begins with a **random birth**: gender, material condition, place, family, health, the induction of the father’s and mother’s DNA. There is no menu to choose where to be born. In the **first life**, you remember nothing and cannot yet see the karmic process; the more lives you live, the more access you gain.

The game is **actions and reactions**. Everything you do reacts negatively or positively and shapes where you go, how you go, the state of your mind, and what you are able to do. **Wrongdoing makes one side easier** (money, shortcuts) and **collects on the other** (karma, magnetism, the Umbral, a harder next birth). The ethical path is more difficult and is rewarded. Crime is not forbidden: it is recorded and paid back.

Each life has a **span**, proportional to place, illness, flaw, attacks, and those conditions. **Dying does not end the game**: the spirit goes to the plane that matches the **frequency** it vibrated at. There are eight planes: the physical dimension; the three lower astral dimensions that form the **Umbral** (a dense lower astral plane — a city of illumination and of the power of control, with few actions, a stay measured in real days, *falanges* / phalanxes, and, at the extreme, planetary exile); and the four higher astral dimensions (fourth to seventh). The seventh asks for almost zero karma. Any negative reaction lowers your frequency.

What a person truly develops — virtues, self-control, understanding — is stored in the ***paracérebro*** (para-brain) and follows the spirit into the next life, even when material conditions change completely. The induction you are born with does not change during that life, but it is not stronger than personality, once personality exists. Personality is acquired by living a great deal and starting to get it right.

Anyone who carries negative karma emits **magnetism**. NPCs and other players feel it, and the world becomes more hostile. NPCs should not be only a mechanical dialogue tree: [NPC AI](design/npc-ai.en.md), using the Grok (xAI) API, handles speech, decisions, and personality analysis, with caching and a cost cap.

The physical setting is **real São Paulo**, with the first version focused on **Liberdade** and a stretch of **Avenida Paulista**: one complete life, the choice between the ethical path and crime, death, and passage through the Umbral. The long reincarnation cycle and exile come in later versions, but the rules above already apply from the start.

There are **three types of karma**. So far only the first is described: **ordinary karma** (*karma normal*), the karma of birth. Types 2 and 3 will be detailed by the author; they must not be invented along the way.

---

## How to make 1brau genuinely well made

A game with this reach only turns out well if quality is a habit, not a polish pass at the end. The plan below is the intelligent way to build: a small, complete slice, a high standard, and growth in phases.

### 1. Vertical slice first

We do not start with the whole city. The first version is a playable, closed slice: **Liberdade + a stretch of Paulista**, **one life** (random birth, provocations, work, temptation), **death**, and **passage through the Umbral**. That slice has to prove the game’s thesis: choices continue after death. Only then do the map, the reincarnation cycle, and the higher planes get width.

### 2. Playable milestones, not only technical tasks

Each work cycle ends in something you can **play**: being born and walking through Liberdade; a provocation with two real ways out; a crime that helps and then collects; a discarnation that routes you onward. Milestones like these let the audience test early, and let the team see whether Rule 5 is felt, not only described.

### 3. Art-direction bible and reference board

Before `Content/` fills up with loose assets, the project needs an **art-direction bible** and a **reference board**: palette, street scale, materials of Liberdade and Paulista, the visual tone of the Umbral (dense, controlled, not a horror spectacle). New art follows that compass. References of real São Paulo help; likenesses of real people do not belong here.

### 4. One Unreal version and one coding standard

Everyone uses the **same Unreal Engine 5 version**, once it is pinned. Naming conventions (`BP_`, `SM_`, `T_`, `M_`, …), folder structure, and the [developer guide](DEVELOPER-GUIDE.md) apply to the whole team. C++ follows Epic’s conventions. Mixed versions and loose names cost more than the time it takes to agree at the start.

### 5. Review and, where possible, automated builds

Pull requests go through **review** (code, art, license, ethical tone). When it is viable, **CI** lands: automatic Windows builds, LFS checks, whatever tests we can automate. No one merges a large change only because “it opens on my machine”.

### 6. Playtesting with the audience

The channel’s community and people who arrive through GitHub are real **testers**, not only spectators. Short cycles: ship a slice, gather what was felt (not only what broke), adjust, ship again. The test that matters is: did the person understand the consequence of the choice without a lecture in the middle of the screen?

### 7. Performance budgets

The performance target for the playable slice is laptops in the **RTX 3060 / RTX 3070** class: a stable frame rate, stutter under control, view distance and Lumen/Nanite quality matched to that target. Budgets for polygons, textures, lights, and visible NPCs are written down and respected. Beauty that only runs on an Epic workstation does not serve this project.

### 8. Accessibility and two languages from day one

UI, subtitles, and documentation are born in **Brazilian Portuguese and English**. Accessibility comes in early: text size, contrast, captions, remappable controls, options for people who are uncomfortable with intense effects. Translating everything at the end is more expensive and comes out worse.

### 9. Narrative and ethics review

Umbral scenes, *falanges*, and crime exist to **educate, not to glorify**. Before a dark scene goes into the game, someone reviews purpose, tone, and limits: no graphic sexual content, no real people, no turning harm into an aesthetic reward. The Briefing already asks for this; production needs a ritual, not a forgotten warning.

### 10. NPC AI with quality and cost under control

AI exists so an NPC feels like a person, not so the API is billed for every step on the sidewalk. Queue, cache, fallback, and a call cap, as in the [AI document](design/npc-ai.en.md). We measure tokens, latency, and fallback rate in the prototype. One true, inexpensive line is worth more than an unviable “intelligent” world.

### 11. A culture of documentation

What the team decides, the team writes down. The Briefing, the karma system, this page, the developer guide, and the situations in `docs/ideias/` are part of the product. A rule calibrated only in chat is lost. Documentation in Portuguese and English, with the PR pointing to what changed.

### 12. Credit for the people who build it

Contributors are visible: Git history, in-game credits, mentions in releases. The project is Saulo’s; credit for each piece belongs to the person who made it. That is not a marketing extra. It is respect.

### 13. Roadmap phases (initial)

1. **Foundation** — documentation, rules, repository, tools, an agreed Unreal version, the first `.uproject`.
2. **Vertical slice** — Liberdade + a stretch of Paulista, one life, death, Umbral; art guided by the bible; NPCs with early magnetism.
3. **Proof of the thesis** — audience playtests, calibration of the compensation of wrongdoing, an AI prototype with measured cost, accessibility and both languages in the UI.
4. **Widening** — more city blocks, the reincarnation cycle, higher planes, and, only when the author details them, karma types 2 and 3; multiplayer with a magnetism rule.
5. **Hardening quality** — stable CI, performance budgets on target, complete credits, polish and ethics reviewed end to end.

None of the phases above authorizes breaking an immutable rule in order to “go faster”.

---

Want to build this with us? Start with the [developer guide](DEVELOPER-GUIDE.md) and the [Briefing](../BRIEFING.en.md).

*1brau — About the project · Saulo Ramos Calderon and community · 6 December 2026*
