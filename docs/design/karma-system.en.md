🇧🇷 [Português](sistema-karmico.md) | 🇺🇸 English

# Karma system

Design document for the karmic system of **1brau**. It gathers, in the form of a specification, what I, **Saulo Ramos Calderon**, explained about karma, birth, personality, frequency, and the planes — and proposes initial variables and numbers so we can start to implement. Where there is a formula or a numeric range, it is marked as an **initial proposal, to be calibrated**. What I have not yet defined has not been invented.

- Author: Saulo Ramos Calderon
- São Paulo, 6 December 2026
- Version: 1.0 (start of the study)
- See also: [1brau Briefing](../../BRIEFING.en.md) (fundamental rules) and [NPC AI](npc-ai.en.md)

---

<p align="center"><img src="../marketing/img/arte-11-espirito-na-chuva.jpg" alt="1brau concept art: on a rainy street at night, a spirit of light approaches a man sitting on the ground." width="100%"></p>

---

## 1. Concepts and definitions

### 1.1 The three types of karma

There are **three types of karma**. So far, I have only described the first: **ordinary karma** (*karma normal*). Types 2 and 3 exist, but they have not yet been detailed by me. This document **does not invent** the other two. They enter here when I explain them. See the section [Open questions](#8-open-questions).

### 1.2 Ordinary karma

**Ordinary karma** is everything you are born with in the place where you were born:

- gender
- being born poor or rich
- viruses and bacteria
- physical reactions
- the father’s and mother’s DNA — the induction with which the child arrives in the world

It is the starting condition of that life, the context in which the spirit is placed.

### 1.3 Birth, DNA, and induction

For a person to be born, two people have to come together. They come together and the child is born — the same process. Only the child is born with an **induction** from the DNA of the two.

What is the father’s and the mother’s DNA? It is what they are, the mixture of the **massa** (the “mass” / spiritual substance they come from): what each one did in past lives. Mixing mine with yours, we create a **context**. The child does not copy one of the two: they arrive induced by that mixture.

That induction **does not change** over the course of that life. It is the starting given. But it **is not stronger than personality** — it only is, if the person does not yet have personality.

### 1.4 Personality and the *paracérebro* (para-brain)

Personality is acquired by **living a great deal and starting to get it right**. It does not come ready-made at birth.

In the game, what a person truly develops — virtues, self-control, understanding — stays in the **paracérebro** (para-brain) and follows the spirit into the next life, even when material conditions change completely. The para-brain is the inner progress that is not lost.

Regardless of social condition, every character is born with limitations: they start without certain social and emotional skills (for example, patience and automatic kindness). Those qualities have to be earned. If the para-brain already holds virtues from previous lives, they may make getting it right easier — but, in the first life, the player has no conscious access to that (Rule 6 of the [Briefing](../../BRIEFING.en.md)).

### 1.5 Actions, reactions, and karmic energetic matters

Everything a person does in life reacts negatively or positively. These are the karmic energetic matters. They induce:

- where they go (the plane at discarnation, the place of the next birth)
- how they go
- the state of their mind afterwards
- the things they will be able to do

The ethical path is harder than crime. Wrongdoing, on one side, gives facilities (wealth, money, a shortcut); on the other, it is compensatory: the karmic cost comes at the other end. See Rule 5 of the Briefing.

### 1.6 Magnetism

Negative karma emits a heavy **magnetism**, of aggressiveness. NPCs and other players feel that induction and have hostile actions unlocked against the character (harass, attack, steal more easily). Violence practiced returns as a more hostile environment.

### 1.7 Vibratory frequency

Frequency is the vibratory level at which the person places themselves through their actions. Any negative reaction lowers the frequency. It is frequency, at discarnation, that routes the spirit to one of the eight planes.

### 1.8 The eight planes

- The **physical dimension** (life on Earth).
- The **three lower astral dimensions**, which form the **Umbral** (a dense lower astral plane). A place of low frequency. The people in that place are in a **city of illumination and of the power of control**. You do not have many actions. The stay is proportional to karma, in **real days**. There may be **falanges** (phalanxes / factions) and hard tasks until one is freed. At the extreme, **planetary exile**: the right to reincarnate on Earth is lost, and the spirit is sent to a more primitive and difficult planet.
- The **four higher astral dimensions**: the **fourth**, the **fifth**, the **sixth**, and the **seventh**. More freedom the higher you go. To reach the seventh, almost zero karma is required — almost none, not having done anything wrong.

### 1.9 Lifespan on the physical plane

Each life has a span, proportional to the place one lives, to illnesses, to flaws, to attacks, and to those conditions (Rule 4 of the Briefing). Discarnation comes; one does not live forever in that incarnation.

### 1.10 Progressive access to the process

In the first life, the player is born and remembers nothing. They have no access to the process (visible karma, memory of other lives, understanding of the para-brain). The more lives they live, the more access they gain. The system may record everything from the first life; what changes is what the player perceives and can use.

---

## 2. Proposed variables

Everything in this section is an **initial proposal, to be calibrated**. The names and ranges give the team a common starting point. No number below is an immutable rule; the immutable rules are in the Briefing.

### 2.1 Karmic balance — `K`

Represents the weight the spirit carries, the result of the actions of this life and of what came from previous ones.

- Proposed range: `K` is a real number, typically between **-100** and **+100** in an ordinary life, and may go beyond that in extreme cases.
- `K < 0` weighs downward (magnetism, the Umbral, a worse birth).
- `K` near **0** (and without a serious history) is the condition for the seventh dimension.
- `K` below an extreme threshold `K_exilio` (proposal: **-80**, to be calibrated) starts the evaluation of planetary exile, especially if the harm is repeated life after life.

The balance may also be stored in two accumulators, `K_pos` and `K_neg`, for analysis and for the types of karma I have yet to detail. For routing and magnetism, the balance `K = K_pos - K_neg` is used (initial proposal, to be calibrated).

### 2.2 Vibratory frequency — `F`

- Proposed range: **0 to 100**.
- Low values draw one toward the Umbral; high values, toward the higher planes.
- Proposed update after each relevant action:

```text
F ← clamp(F + ΔF, 0, 100)
```

where `ΔF` is positive in consistent ethical successes and negative in negative reactions. **Any negative reaction lowers the frequency.** The magnitude of `ΔF` is an initial proposal, to be calibrated (see section 4).

### 2.3 Birth induction — `I`

Induction is the context with which the person is born, generated from the DNA (the “mass”) of the two parents and from the prior karma of the spirit that incarnates.

- `I` is a profile, not a single number. Initial proposal, to be calibrated, of components:
  - `I.genero` — gender condition of the birth
  - `I.condicao_material` — poor or rich, and the degree
  - `I.lugar` — neighbourhood, family context, environment
  - `I.saude` — predispositions (viruses, bacteria, physical reactions, flaws)
  - `I.traco` — tendencies inherited from the mixture of the parents’ masses
- **`I` does not change** during that life.
- `I` influences the starting point (resources, health, base lifespan, facilities and difficulties), but **does not rule more than personality** when personality exists.

### 2.4 Personality / para-brain level — `P`

- Proposed range: **0 to 100**.
- Low `P`: induction weighs more on automatic reactions; the person does not yet “have personality” in the sense I described.
- High `P`: what was earned by living and getting it right can override induction.
- `P` is fed by the para-brain (virtues, self-control, understanding) and grows over many lives, not from a single success.
- Comparison proposal (initial proposal, to be calibrated): if `P` is below a threshold `P_min` (for example **20**), induction `I` leads the default reactions; above that, `P` can begin to contradict `I`.

### 2.5 Magnetism — `M`

- Proposed range: **0 to 100**, where 0 is neutral and 100 is the heaviest magnetism.
- Initial proposal, to be calibrated:

```text
M ← clamp(-min(K, 0) * α_M, 0, 100)
```

with `α_M = 1` as a starting point (that is, `M` follows the magnitude of negative karma, capped at 100). High `M` unlocks hostile actions in NPCs and in other players against the character. See [NPC AI](npc-ai.en.md).

### 2.6 Lifespan — `T`

Remaining time of the incarnation on the physical plane, in game time (and, if it makes sense in calibration, with an anchor in real session duration).

Initial proposal, to be calibrated:

```text
T_base  ← f_lugar(I.lugar, I.condicao_material)
T       ← T_base
          - penalty for illnesses and flaws (I.saude and events)
          - penalty for attacks suffered
          - other conditions of the life
T       ← max(T, T_min)
```

`T_base`, the penalties, and `T_min` are left for calibration. The principle is that of Rule 4: time is proportional to place, illness, flaw, attack, and those conditions.

### 2.7 Stay in the Umbral — `U`

If discarnation routes one to the Umbral, the stay is proportional to karma, in **real days**.

Initial proposal, to be calibrated:

```text
U_dias ← clamp(round(|min(K, 0)| * β_U), U_min, U_max)
```

Starting example, to be calibrated: `β_U = 0.1` (a `K` of −50 ≈ 5 days), `U_min = 1` day, `U_max = 30` days. The “five or six days” I mentioned in the concept fit in that range; they are not yet the closed value.

---

## 3. Birth generation

Birth joins three things: the spirit that will incarnate, the two parents who come together, and the world’s draw — always random, never chosen by the player (Rule 1).

### 3.1 The spirit

It brings from before, when this is not the first incarnation:

- the karmic balance `K` (and the history that matters for exile)
- the para-brain / personality `P`
- the access already earned to the process (memory and understanding)

In the **first life**, `K` starts from a neutral value (proposal: **0**, to be calibrated), `P` starts low (proposal: **0 to 10**, to be calibrated), and the player **remembers nothing** and **has no access** to the process.

### 3.2 The parents

Two people come together (NPCs or, in the future, players). Each one has their own DNA: what they are, the mixture of the mass they come from, what they did in past lives. The game records, for each parent, a “mass” profile (traits, lived karma, condition).

### 3.3 The induction

Initial proposal, to be calibrated:

1. The meeting of the parents in the world is drawn (or a meeting that actually happened is used).
2. The two masses are mixed to form the **context** `I.traco`.
3. The spirit’s prior karma **biases** the draw of material condition, place, and health: negative karma makes it harder; worked karma may ease it, without turning birth into an automatic reward and without removing randomness.
4. Gender, physical predispositions, viruses, and bacteria enter the draw, biased by `I` and by `K`, never chosen in a menu.
5. `I` is recorded and **stays fixed** until the next discarnation and reincarnation.
6. The initial limitations are applied (virtues not yet available, except what the para-brain has already unlocked and what that life’s access allows to be used).

Social condition (poor or rich) is part of ordinary karma, not an interface prize. Being born rich may be a material facility and, at the same time, another kind of trial; being born poor, another. The bias from prior karma needs to be felt, not announced as a scoreboard punishment — especially in the first lives, when the player still cannot see the process.


---

## 4. How actions are scored

Every relevant action generates a karmic energetic reaction: movement in `K`, in `F`, sometimes in `P`, and an update of `M`.

### 4.1 Scoring principles

- Crime and wrongdoing **make one side easier** (money, wealth, a shortcut) and **collect on the other** (`K` falls, `F` falls, `M` rises).
- The ethical path is harder and slower in material ease, and is rewarded in `K`, `F`, and in the para-brain.
- Holding back in the face of provocation brings one closer to a virtue; exploding or being dishonest moves one away.
- Any negative reaction lowers `F`.
- Scoring should be felt in the world (opportunity, hostility, the mind, what one is able to do), not only on a bar — especially while the player still has little access to the process.

### 4.2 Example table (initial proposal, to be calibrated)

| Type of action | Example | `ΔK` | `ΔF` | Side effect |
| --- | --- | ---: | ---: | --- |
| Serious crime | killing | −15 to −25 | −12 to −20 | `M` rises; immediate facility possible |
| Crime | stealing, attacking with malice | −6 to −12 | −6 to −10 | material gain possible; `M` rises |
| Dishonesty, lesser cruelty | cheating, humiliating | −2 to −5 | −3 to −6 | — |
| Explosion in the face of provocation | traffic aggression, a violent reply | −1 to −3 | −2 to −5 | moves away from a virtue |
| Serious omission when one could have helped | — | −1 to −4 | −1 to −3 | — |
| Honest work, study, constancy | lawful livelihood, dedication | +1 to +3 | +1 to +2 | little immediate material gain |
| Self-control in the face of provocation | not striking back, keeping balance | +2 to +4 | +2 to +4 | approaches a virtue; feeds `P` |
| Costly ethical act | giving back, helping at a cost to oneself | +4 to +8 | +3 to +6 | good is harder and is rewarded |
| Honest spiritual practice | meditation, respectful company in a tradition | +1 to +3 | +1 to +3 | does not elect a religion; balances thought |

The ranges are an **initial proposal, to be calibrated**. The first version should start with a small set of actions (provocation, work, crime, an ethical gesture) and measure whether the player feels the compensation of Rule 5.

### 4.3 Virtues and `P`

Initial proposal, to be calibrated: each consistent success adds progress in a virtue; the virtue unlocks when the accumulated amount crosses a threshold and, in general, after more than one life. The unlock stays in the para-brain. `P` rises slowly, with the sum of those successes over time — “living a great deal and starting to get it right”.

---

## 5. Frequency, discarnation, and what each plane offers

At discarnation, the spirit is routed according to `F` (and the weight of `K`, especially for exile and for the seventh). The player does not choose the destination from a list.

### 5.1 Proposed mapping (initial proposal, to be calibrated)

| Range of `F` | Plane | Extra condition |
| --- | --- | --- |
| 0–15 | Umbral, lower astral dimension 1 (the densest) | — |
| 16–30 | Umbral, lower astral dimension 2 | — |
| 31–45 | Umbral, lower astral dimension 3 | — |
| — | Planetary exile | `K ≤ K_exilio` (proposal: −80) and reiteration of harm, to be calibrated — may override the `F` range |
| 46–60 | Higher astral dimension: 4th | — |
| 61–75 | Higher astral dimension: 5th | — |
| 76–90 | Higher astral dimension: 6th | — |
| 91–100 | Higher astral dimension: 7th | besides the `F` range, **almost zero karma**: proposal `K ≥ K_setima` (for example **−2**, to be calibrated) and no recent history of serious harm. If `F` is high but `K` does not meet the condition, one is routed to the 6th |

The physical dimension is the plane of incarnation, not a post-death destination. The three lower ranges have no names of their own in this document: I treated them as the three lower astral dimensions of the Umbral. Names and fine differences among them remain open.

### 5.2 Gameplay per plane

**Physical dimension.** São Paulo. Living: work, study, relationships, temptations, illness, attack, the clock of `T`. Full actions, within the locks of Rule 3. Here the essential of `K`, `F`, `M`, and the para-brain is formed.

**Umbral (three lower astral dimensions).** A city of illumination and of the power of control. Few actions: the game locks and controls more. Stay `U` in real days; the player does not return to Earth while serving that time. *Falanges* and hard tasks may be the path of purgation, represented responsibly, without glorifying harm. The denser the dimension, the more control and the less room for action (initial proposal, to be calibrated).

**Higher astral dimensions (4th to 6th).** More freedom than in the Umbral, increasing as one rises. What exactly one does in each will still be studied; the principle is already fixed: discarnating in a better state means a wider field of action, not the same city of control.

**7th dimension.** Almost zero karma. It is the peak of what I have described so far: whoever arrived there almost did not carry what lowers frequency. Any negative reaction lowers `F` and may take the spirit out of that condition. Specific gameplay remains under study; one does not invent a “paradise of rewards” that would break Rule 5 or the requirement of almost no karma.

**Planetary exile.** Off the Earth. A restart in much harsher conditions, for those who persist in harm and cross the extreme threshold. Detail of the planet remains open.

After the stay (or the stage on the higher plane), reincarnation comes: a new birth, with a new induction, biased by karma, and the para-brain intact. Access to the process is whatever that number of lives has already released.

---

## 6. Cycle of life and death

```mermaid
flowchart TD
    A[Spirit with K, P and access to the process] --> B[Two people come together]
    B --> C[Random birth: induction I fixed in this life]
    C --> D{First life?}
    D -->|Yes| E[No memory and no access to the process]
    D -->|No| F[Growing access: memory, karma, para-brain]
    E --> G[Live on the physical plane: actions and reactions]
    F --> G
    G --> H[Lifespan T: place, illness, flaw, attacks]
    H --> I[Discarnation]
    I --> J{Frequency F and balance K}
    J -->|Low F| K1[Umbral: 3 lower astral dimensions]
    J -->|High F| L[Higher astral dimensions: 4th to 7th]
    J -->|Extreme reiterated K| M[Planetary exile]
    K1 --> N[Few actions, city of control, stay in real days, falanges]
    L --> O[More freedom; 7th requires almost zero karma]
    N --> P[Reincarnate]
    O --> P
    P --> A
```

In physical life, in parallel: material facilities of the shortcut versus karmic cost; the ethical path harder and rewarded; magnetism `M` altering the world and the people around.

---

## 7. What enters the first version

For the initial slice (Liberdade, a stretch of Paulista, one life, passage through the Umbral), a cut that is faithful to the rules is enough:

- random birth with simplified induction (material condition, place, limitations)
- scoring of the slice’s actions (provocation, work, crime, an ethical gesture)
- early magnetism in the NPCs
- discarnation and routing to the Umbral or to a simplified higher plane
- a stay in the Umbral in real days, with few actions
- still **without** requiring karma types 2 and 3, the long reincarnation cycle, exile, and a playable 7th dimension — although the rules that point toward them already hold in the design

---

## 8. Open questions

- **What are karma types 2 and 3?** I said there are three types and, in this document and in the Briefing, only the first is described: ordinary karma, the karma of birth. The other two must not be filled in by guesswork. When I explain them, this section and the variables will be updated.
- How type 2 and type 3 relate to `K`, `F`, induction, and the para-brain.
- Closed calibration of the ranges of `F`, of `K_exilio`, of `U_dias`, and of `T`.
- Names and gameplay differences among the three lower astral dimensions, beyond the principle already fixed (few actions, control, a proportional stay).
- Detailed gameplay of the 4th, 5th, 6th, and 7th.
- How the *falanges* and their tasks appear in an educational and responsible way.
- How planetary exile is played, and what the planet is.
- Virtues besides patience and kindness, and the pace of unlocking in the para-brain.
- The exact curve of access to the process: what is revealed in each following life.
- Multiplayer: how magnetism unlocks actions between players, and what the player does in the Umbral while others are still incarnated.

---

*1brau — Karma system · Saulo Ramos Calderon · v1.0 · 6 December 2026*
