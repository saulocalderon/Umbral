🇧🇷 [Português](ROADMAP.md) | 🇺🇸 English

# 1brau roadmap

> [!IMPORTANT]
> **Current priority: Stage 1 — map the entire city of São Paulo.** The project's total focus right now is only the [mapping](docs/mapeamento/PLAN.en.md). Mapping pull requests are welcome. Contributions for other features (gameplay, characters, NPC AI, syncing with the real city, voting, the Paulista level) wait until mapping is complete.
>
> Right now we are only mapping São Paulo, with the tools already in use: GeoSampa, Google Open Buildings, OpenStreetMap, the Python scripts in [`Tools/city`](Tools/city/) and Cesium in Unreal Engine 5.8, among others. We are looking for new tools and ideas for the mapping: if you have a suggestion, please open an [issue](https://github.com/saulocalderon/Umbral/issues/new) or a [discussion](https://github.com/saulocalderon/Umbral/discussions).

1brau will be built in stages (*etapas*). Each stage starts only once the previous one has been studied well. The fundamental rules in the [Briefing](BRIEFING.en.md) apply to all of them.

<p align="center"><img src="docs/marketing/img/arte-13-poster-portal-masp-paulista.jpg" alt="1brau poster: a traveller walks through a portal on Avenida Paulista, beside MASP." width="80%"></p>

## Stage 1 — Map the city (current stage, full focus)

Before anything else, we study the whole of São Paulo as it really is: every building, house, street, alley (*viela*), square, the terrain and the landmarks, in every subprefeitura (borough), from the centre to the outskirts and the favelas.

- An inventory of **every building in the municipality** (about 2.8 million in GeoSampa), with footprint and height, split by subprefeitura and district.
- Streets, alleys and footpaths (OpenStreetMap), terrain and city landmarks.
- Mapped gaps: where open data does not show the real city (mainly in favelas), and how to fill them.
- A street-level walkthrough (*caminhamento*), starting with Avenida Paulista and the Paulista → Vila Mariana → Ipiranga → Sacomã → Heliópolis corridor.

Full plan, sources and licences: **[docs/mapeamento](docs/mapeamento/README.md)** ([plan in English](docs/mapeamento/PLAN.en.md)).

## Stage 2 — Appearance and proportion patterns

With the city studied, define what each area looks like and in what proportions: building and house types, materials, façades, density, street scale, vegetation, shops, numbers of people and cars. These patterns become procedural generation (PCG) rules in Unreal, while landmarks (MASP, Conjunto Nacional, Museu do Ipiranga, etc.) are modelled by hand.

## Stage 3 — Weighted random birth

Where a character is born is drawn at random, but the draw follows the real city: **there are many more poor people than rich or middle-class people**, so being born in a working-class area or a favela is much more likely than being born in Jardins — always with some randomness. The first draft of the weights is in [docs/mapeamento/NASCIMENTO-RASCUNHO.md](docs/mapeamento/NASCIMENTO-RASCUNHO.md) (Portuguese).

## Next stages

To be defined, after the mapping, together with the community.

## Future ideas: syncing with the real city

> **Note:** these are ideas for the future, **not** current work. None of them starts before Stage 1 is done, and each still needs a study of data, licences and privacy.

The idea is for some parts of the game to follow the real São Paulo, using open data:

- **Income and population:** IBGE's 2022 Census by census tract (almost block by block) as the basis for weighted random birth: how many people live in each place and with what income.
- **Health:** DATASUS and City Hall data (diseases, mortality, hospitals and clinics by area) to set life expectancy and disease risk by birthplace, as the briefing already says.
- **Movement:** SPTrans real-time buses (Olho Vivo API) and metro and CPTM schedules (GTFS), so in-game traffic and transport follow the city.
- **Weather and time:** rain, temperature, day and night matching São Paulo at that moment.
- **Safety:** crime statistics by area from the State Public Security Department (SSP-SP) to set the risk of attack in each place.
- **In-game politics:** players vote, inside the game, for **1brau's own** city councillors (*vereadores*) and mayor. Their decisions change the city (health, police, taxes) and carry karmic consequences. **Real-world parties and candidates stay out**, so the community stays non-partisan and the game does not turn into a political fight.
