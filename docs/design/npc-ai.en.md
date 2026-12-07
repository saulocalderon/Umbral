🇧🇷 [Português](ia-dos-npcs.md) | 🇺🇸 English

# NPC AI

Architecture so the non-player characters of **1brau** stop being only a mechanical thing. Artificial intelligence enters the control of the NPCs and the analysis of personalities — dialogue, decision, and the way each one reacts to the player’s magnetism. We will use the Grok API, from xAI, with the key that I, **Saulo Ramos Calderon**, will provide. No key enters the repository.

- Author: Saulo Ramos Calderon
- São Paulo, 6 December 2026
- Version: 1.0
- See also: [1brau Briefing](../../BRIEFING.en.md) and [Karma system](karma-system.en.md)

---

<p align="center"><img src="../marketing/img/arte-10-saida-do-predio.jpg" alt="1brau concept art: people on a sidewalk on Avenida Paulista at dusk." width="100%"></p>

---

## 1. Purpose

The world of 1brau is real São Paulo, and the people in that world need to react like people: remember what the player did, feel the magnetism they emit, change their mind, have virtues and flaws. If the NPC only repeats a dialogue tree, the lesson of cause and effect goes cold.

At the same time, the game cannot stop at every line waiting for a server, nor spend without control. That is why the AI is **hybrid**: Unreal handles moment-to-moment; the model handles speech, decision, and personality analysis, in an asynchronous call, with a cache and a usage cap.

The situations, dialogues, and reactions written by the community in [`docs/ideias/`](../ideias/MODELO.md) feed this system. They do not replace the model: they give it 1brau’s tone and examples of what a good reaction is in this game.

---

## 2. NPC personality profile

Each persistent NPC (and, in the first-version slice, at least those who cross the player in a relevant way) carries a profile stored in the game — not only in the text sent to the API.

| Field | What it represents |
| --- | --- |
| Identity | Name, apparent age, role in the world (a shopkeeper in Liberdade, an office runner on Paulista, a resident, and so on) |
| Traits | Stable temperament: patience, distrust, pride, generosity, fear, humour… |
| Virtues | What that spirit has already earned or does not yet have — the same kind of quality the player works on in the *paracérebro* (para-brain) |
| Karma | A cut of the NPC’s karmic state (`K`, `F`, and whatever the scene needs), so they too are someone in the cycle, not a hollow extra |
| Induction and condition | Where they come from, material condition, any limitations — aligned with the [karma system](karma-system.en.md), in a simplified version |
| Memory with the player | A summary of interactions: what the player did to them or in front of them, whether they helped, stole, attacked, apologized, the last impression |
| Opinion / relationship | A simple value (initial proposal, to be calibrated: −100 to +100) and a short text (“I don’t trust them”, “I owe them a favour”, “I’m afraid”) |
| Sensitivity to magnetism | How open that NPC is to being induced by the player’s `M` |

Background NPCs (passing pedestrians) may have a reduced profile or a reusable archetype, so cost and memory do not explode. Scene NPCs — who provoke, who hire, who suffer the player’s action — deserve a full profile and memory.

Memory should be summarized, not an infinite transcript: a compact of the latest interactions and of the facts that changed the opinion. That fits in the API context and remains playable offline in Unreal, even when the model is not called.

---

## 3. Reaction to the player’s magnetism

Anyone who carries negative karma emits heavy magnetism. The NPC feels that induction and may have hostile actions **unlocked**: harass, refuse, attack, steal more easily (Rule 9 of the [Briefing](../../BRIEFING.en.md)).

This is not only a hidden modifier in the prompt. A proposal of layers:

1. **Game rule (deterministic).** The player’s `M` value, compared with the NPC’s sensitivity and the opinion already formed, unlocks or blocks categories of action (for example: “may refuse service”, “may insult”, “may start a fight”). This holds even if the API fails. The locks of Rule 3 still apply: magnetism does not authorize abuse the game has blocked on purpose.
2. **Interpretation by the model.** When there is an AI call, the prompt includes `M`, what is unlocked, and memory. The model chooses *how* the NPC reacts within what is already released — the tone of the line, whether they hesitate, exaggerate, or hold back because of their own virtue.
3. **Compensation.** An NPC with high virtues or a very positive opinion may partly resist the magnetism. An NPC with heavy karma and little personality yields more. The player’s induction does not erase the other’s personality; it weighs more when the other does not yet have something to stand on.

The player, especially in the first lives, may not see a magnetism bar. They should feel the world change: doors that close, looks, provocations. The AI exists so that feeling is not generic.

---

## 4. Hybrid architecture

```mermaid
flowchart LR
    subgraph Unreal["Unreal Engine 5"]
        ST[StateTree / Behavior Tree]
        MOV[Movement, locomotion, perception]
        EV[Events: speech, provocation, crime, help]
        CACHE[Local response cache]
        PERF[NPC profile and memory]
    end
    subgraph Servico["Local service / plugin"]
        FILA[Async queue and rate limit]
        MONT[Prompt and JSON assembly]
    end
    API["Grok API — xAI"]
    ST --> MOV
    EV --> FILA
    PERF --> MONT
    CACHE --> ST
    FILA --> MONT
    MONT --> API
    API --> CACHE
    CACHE --> ST
```

### 4.1 What Unreal does on its own

Moment-to-moment — walking, stopping at a light, steering around, going on alert, fleeing, starting or ending short-range combat, animation — is the job of a **Behavior Tree** and/or **StateTree**, with Unreal’s ordinary AI ecosystem (perception, navmesh, Smart Objects, if that applies).

Those trees also define **when** it is worth calling the model: the player spoke to the NPC, committed a visible act, magnetism crossed a threshold, a community situation was triggered. The API is not called every frame, nor at every step on the sidewalk.

If the API is late or fails, the StateTree uses a reserve line or action (from the cache, the situation bank, or a short fallback). The NPC never freezes waiting for the network.

### 4.2 What the model does

Grok comes in to:

- generate the **line** (tone, vocabulary, what is said and what is left unsaid)
- choose the visible **emotion**
- choose the higher-level **action**, within what the game has already released (“refuse”, “help”, “call someone”, “provoke”, “step away”)
- record a **change of opinion** and a new cut of memory
- **analyse personality** in calm moments (outside an urgent conversation): a summary of what that NPC “understood” of the player, for the next scene

Those outputs return as JSON (see section 5) and Unreal applies them: it puts the line on the UI or in audio, fires the corresponding StateTree branch, updates the profile.

### 4.3 Asynchronous calls, cache, and limits

- The call leaves a **queue**, on a thread or process off the game thread.
- **Cache:** the same situation, with the same profile cut and the same `M` in a range, may reuse a recent response. Community situations with lines already written have cache priority: the model is only called when the scene needs variation or specific memory with that player.
- **Rate limit:** a cap of calls per minute, per session and, if possible, per NPC. Background NPCs almost never call; scene NPCs have a larger budget.
- **Deduplication:** several NPCs witnessing the same event do not fire N identical calls; one analysis of the event can be shared, and only the individual line, if needed, branches.
- **Fallbacks:** a short timeout; if it is exceeded, use the cache or text from the idea bank; log it for cost and failure telemetry.

The aim is for the game to have life without being held hostage by the network, and for the cost to stay conscious (section 7).

---

## 5. Prototype

The first step is not to plug the API into the middle of the entire open world. It is a local service (or an Unreal plugin) that receives **the NPC’s state + the event** and returns JSON with `fala` (line), `emocao` (emotion), `acao` (action), and `mudanca_de_opiniao` (change of opinion).

### 5.1 Scope of the prototype

1. A local endpoint (for example, a small HTTP service on the development machine) that reads `XAI_API_KEY` from the environment, never from a committed file.
2. A fixed input and output contract (below).
3. A minimal scene in Unreal: one NPC, the player, two or three situations (a provocation, an act of help, high magnetism).
4. A StateTree with branches “waiting for a response”, “applying JSON”, “fallback”.
5. An in-memory cache and a rough cap of calls per minute.
6. Two or three situations taken from the template in `docs/ideias/`, used as examples in the prompt and as fallback.

If the service responds well, then it is integrated as a plugin or subsystem (for example, a component on the NPC that publishes the event and listens for the result).

### 5.2 Key and configuration

The key is mine, and it enters only the local environment (and, later, a server we control). Required variable:

```text
XAI_API_KEY
```

The repository ships a [`.env.example`](../../.env.example) with the variable names, **with no secret value**. `.env` files are in `.gitignore` and **must not be committed**.

### 5.3 xAI endpoint and models

Official documentation consulted on 6 December 2026:

- Overview and quick start: [https://docs.x.ai/docs/overview](https://docs.x.ai/docs/overview)
- Official models and prices: [https://docs.x.ai/docs/models](https://docs.x.ai/docs/models)
- Structured outputs (JSON Schema): [https://docs.x.ai/developers/model-capabilities/text/structured-outputs](https://docs.x.ai/developers/model-capabilities/text/structured-outputs)
- Chat Completions, OpenAI-compatible, currently marked as legacy: [https://docs.x.ai/developers/model-capabilities/legacy/chat-completions](https://docs.x.ai/developers/model-capabilities/legacy/chat-completions)

**OpenAI-compatible base URL:** `https://api.x.ai/v1`

Authentication: `Authorization: Bearer $XAI_API_KEY` header.

Official documentation indicates that new integrations should prefer the **Responses API**:

```text
POST https://api.x.ai/v1/responses
```

**Chat Completions** still exists on the same host (`POST https://api.x.ai/v1/chat/completions`) and is the “drop-in” path for OpenAI clients pointing `base_url="https://api.x.ai/v1"`. The documentation itself treats it as a predecessor and recommends migrating to Responses. In the prototype, the preferred path is Responses with structured output (`text.format` in JSON Schema), which is how the API guarantees an object in the format Unreal expects. If, in the integration, a client or plugin only speaks Chat Completions, that legacy endpoint is used explicitly, with the same schema in `response_format`, knowing it is not the path xAI recommends for something new.

**Current models** cited in the models documentation (always recheck the official page, because the list changes):

- `grok-4.7` — the main model indicated by xAI for text and reasoning at the time of writing
- also documented: `grok-4.6`, `grok-4.5`, `grok-4.3`, among others

Initial proposal, to be calibrated in practice: use `grok-4.7` for personality analysis and key scenes; measure in the prototype whether a cheaper model in the same family (when official documentation shows a lower price for the same task) works for short, frequent lines. The model name lives in an environment variable (see `.env.example`), not hardcoded throughout the code.

Minimal example in the spirit of the official documentation (Responses API):

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["XAI_API_KEY"],
    base_url="https://api.x.ai/v1",
)

# The full schema goes in text.format; see section 5.5.
response = client.responses.create(
    model=os.getenv("XAI_MODEL", "grok-4.7"),
    input=[{"role": "system", "content": "..."},
           {"role": "user", "content": "..."}],
)
```


### 5.4 Input schema (state + event)

```json
{
  "npc": {
    "id": "npc_liberdade_01",
    "nome": "Dona Aparecida",
    "papel": "comerciante na Liberdade",
    "tracos": ["desconfiada", "trabalhadora", "protetora da família"],
    "virtudes": ["constância"],
    "karma": { "K": -4, "F": 52 },
    "opiniao_do_jogador": -10,
    "resumo_da_relacao": "Já viu o jogador passar apressado; ainda não trocaram mais que um bom-dia.",
    "memoria_recente": [
      "O jogador parou na banca ontem e pagou certo."
    ],
    "sensibilidade_magnetismo": 60
  },
  "jogador": {
    "magnetismo_M": 35,
    "acoes_hostis_desbloqueadas": ["recusar_atendimento", "destratar_verbalmente"],
    "acesso_ao_processo": "primeira_vida",
    "ultimo_ato_visivel": "levantou a voz com um pedestre no mesmo quarteirão"
  },
  "evento": {
    "tipo": "conversa",
    "local": "Liberdade",
    "resumo": "O jogador se aproxima e pede um desconto agressivamente.",
    "fala_do_jogador": "Me dá um preço melhor, vai. Você pode.",
    "situacao_comunidade_id": null
  }
}
```

Field names stay in Portuguese because they are the contract with Unreal. Meaning: `nome` name, `papel` role, `tracos` traits, `virtudes` virtues, `opiniao_do_jogador` opinion of the player, `resumo_da_relacao` relationship summary, `memoria_recente` recent memory, `sensibilidade_magnetismo` magnetism sensitivity, `jogador` player, `acoes_hostis_desbloqueadas` unlocked hostile actions, `acesso_ao_processo` access to the process, `ultimo_ato_visivel` last visible act, `fala_do_jogador` player line, `situacao_comunidade_id` community-situation id.

### 5.5 Output schema

The service returns exactly these fields, so Unreal can apply them without guessing at free text:

```json
{
  "fala": "Desconto eu não dou assim no grito. Se quiser, espera a promoção, ou leva do jeito que está.",
  "emocao": "firmeza_desconfiada",
  "acao": "recusar_atendimento_especial",
  "mudanca_de_opiniao": {
    "houve": true,
    "resumo": "Ficou mais fechada: sentiu o tom agressivo e o magnetismo pesado.",
    "ajuste_de_relacionamento": -8
  }
}
```

Corresponding JSON Schema, for `text.format` on the Responses API (and to validate the response before Unreal applies it):

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["fala", "emocao", "acao", "mudanca_de_opiniao"],
  "properties": {
    "fala": {
      "type": "string",
      "description": "NPC line, in Brazilian Portuguese, natural, short enough for the game (two or three sentences at most)."
    },
    "emocao": {
      "type": "string",
      "description": "Visible emotion, as a short identifier in Portuguese or snake_case, e.g. medo, raiva, firmeza_desconfiada, compaixao."
    },
    "acao": {
      "type": "string",
      "description": "High-level action Unreal knows how to run, within what the event released."
    },
    "mudanca_de_opiniao": {
      "type": "object",
      "additionalProperties": false,
      "required": ["houve", "resumo", "ajuste_de_relacionamento"],
      "properties": {
        "houve": { "type": "boolean" },
        "resumo": {
          "type": "string",
          "description": "One sentence to store in the NPC’s memory."
        },
        "ajuste_de_relacionamento": {
          "type": "integer",
          "description": "Delta of the opinion of the player; negative worsens the relationship.",
          "minimum": -100,
          "maximum": 100
        }
      }
    }
  }
}
```

Unreal only accepts an `acao` that is on that scene’s allowed list. If the model returns something off the list, the service discards it and uses the fallback. The `fala` goes through a basic filter (length, absence of content the game’s locks forbid) before it appears on screen.

### 5.6 Prompt example

System (a summary of the tone; the final text may live in a configuration file and does not need to be hardcoded):

```text
You are the intelligence that interprets an NPC in the game 1brau, by Saulo Ramos Calderon.
1brau is a tool for spiritual education: actions and reactions, cause and effect.
Reply only with the requested JSON, in Brazilian Portuguese.

Rules:
- Speak as that person, in their place and condition, without system jargon.
- Do not mention karma bars, “points”, “quests”, or the name of the API.
- Respect the actions already unlocked or blocked by the game. Do not invent violence or abuse beyond what the event allows.
- The player’s magnetism weighs on attitudes, but the NPC’s personality and virtues also weigh.
- If there is a community situation in the context, use it as a reference for tone and choice, without copying word for word when memory with the player asks for another reaction.
- The line is short. A change of opinion only happens if the event actually changed something.
```

User: the input JSON from section 5.4, plus, when there is one, a “Reference situations” block with one or two texts from `docs/ideias/`.

---

## 6. How the community feeds the system

People who do not program write situations, dialogues, and reactions in the [template in `docs/ideias/`](../ideias/MODELO.md): the conflict, the place, the choices, the karmic consequences, the lines.

That material enters in three layers:

1. **Scene bank.** A reviewed situation can be triggered in the world (an Unreal event) with the choices and karma effects already described. That does not depend on the API and already makes the game playable.
2. **A few examples in the prompt (few-shot).** When the model is called in a similar scene, the service attaches a situation from the `docs/ideias/` folder as a tone reference — not as a rigid script.
3. **Fallback.** If the API does not respond, the line and action planned in the community template are what the NPC does.

The contribution flow remains an issue or a pull request, as in the repository guide. Situations that have not yet been reviewed do not go into the production prompt. Personality analysis the model does after a scene may, in the future, be exported back as a draft for the community to comment on — that is a wish, not a commitment of the first version.

---

## 7. Cost, latency, and practical care

I do not invent a monthly budget here, nor a “guaranteed” response time. Prices and models change; the source is the official page [https://docs.x.ai/docs/models](https://docs.x.ai/docs/models).

On that page, on 6 December 2026, xAI published, among others, the following prices per million tokens (there is a higher band when the prompt goes past 200k tokens; there is also a cached-input price). Examples from the official table on that day: `grok-4.7` at US$ 2.00 input and US$ 6.00 output in the band below 200k, with cached input at US$ 0.50; `grok-4.3` at US$ 1.25 input and US$ 2.50 output in the same band, with cache at US$ 0.20. Those numbers are only a reference from the day this document was written. Before any cost decision, check the page.

Design consequences, independent of the exact price:

- A short, stable system prompt favours input caching, when the API offers it.
- Small JSON on the way out reduces completion tokens, which the official table charges more for than input.
- A few well-chosen calls are worth more than an “intelligent” NPC every second.
- Measure in the prototype: average tokens per call, calls per play session, cache hit rate, fallback rate, and real latency on the development machine.
- The latency of a network call to a language model varies with the model, the load, and the network. That is why the call is asynchronous and the NPC acts with a fallback if the response does not arrive in time. This document does not promise a number of milliseconds.
- In a player build, the key does not travel inside the open client. The safe path is a service of ours, with the key on the server, when the game leaves the development machine.

---

## 8. Open questions

- Which official model, after the prototype is measured, becomes the default for frequent lines, and which one is used for personality analysis.
- The acceptable budget of calls per session, once we have real numbers.
- How many NPCs with full memory the first version can sustain in Liberdade and on the stretch of Paulista.
- Whether speech will be text only, or whether voice comes in later (xAI documents a voice API; that is later, and does not enter the prototype).
- How multiplayer shares an NPC’s opinion when several players cross them — and how one person’s magnetism does not rewrite the other’s scene without a rule.
- The review ritual for situations in `docs/ideias/` before they enter the prompt.

---

*1brau — NPC AI · Saulo Ramos Calderon · v1.0 · 6 December 2026*
