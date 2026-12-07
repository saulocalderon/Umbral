<p align="center"><img src="docs/img/capa-1brau.jpg" alt="1brau — Você não escolhe onde nasce. Mas escolhe quem se torna." width="100%"></p>

🇧🇷 Português | 🇺🇸 [English](README.en.md)

# 1brau

> [!IMPORTANT]
> **Prioridade atual: Etapa 1 — mapear a cidade de São Paulo inteira.** O foco total do projeto agora é só o [mapeamento](docs/mapeamento/PLANO.md). Pull requests de mapeamento são bem-vindos. Contribuições de outras features (jogabilidade, personagens, IA de NPCs, sincronização com a cidade real, votação, o nível da Paulista) esperam até o mapeamento terminar.
>
> Neste momento estamos mapeando São Paulo com as ferramentas já em uso: GeoSampa, Google Open Buildings, OpenStreetMap, os scripts em Python de [`Tools/city`](Tools/city/) e Cesium no Unreal Engine 5.8, entre outras. Estamos à procura de ferramentas novas e de ideias para o mapeamento: se você tiver uma sugestão, abra uma [issue](https://github.com/saulocalderon/Umbral/issues/new) ou uma [discussão](https://github.com/saulocalderon/Umbral/discussions).

> **[Briefing do 1brau](BRIEFING.md)** — as ideias máximas do jogo e as **regras fundamentais (imutáveis)** em que ele é todo moldado.
>
> **[Guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md)** — o que instalar, como participar, regras e cuidados. Leia este guia antes de clonar o projeto para programar.
>
> **[Sobre o criador, os objetivos e como fazer o jogo bem feito](docs/SOBRE.md)**
>
> **[Roadmap](ROADMAP.md)** — as etapas do projeto. Etapa atual: **mapear a cidade de São Paulo inteira** ([mapeamento](docs/mapeamento/README.md)).

1brau é um jogo de mundo aberto, gratuito, de código aberto e sem fins lucrativos, concebido como uma ferramenta de educação espiritual. Nele, o jogador vive sucessivas encarnações e experimenta, na prática, a lei de causa e efeito: cada escolha — honesta ou desonesta, paciente ou agressiva — gera consequências que não terminam com a morte. Essas consequências acompanham o espírito no Umbral, a região espiritual densa para onde seguem os que viveram em baixa vibração, influenciam o tempo de permanência ali e as condições da reencarnação seguinte. O progresso interior fica guardado no *paracérebro* (para-brain), o sistema que conserva as virtudes conquistadas de uma vida para outra, mesmo quando as condições materiais mudam por completo. O cenário é a São Paulo real, com destaque para a Avenida Paulista e o bairro da Liberdade.

O 1brau é um jogo online: os jogadores se conectam e compartilham o mesmo mundo.

O jogo não pretende converter ninguém nem impor uma religião. Ele oferece uma experiência em que o próprio jogador observa e sente os resultados das suas escolhas.

O projeto aceita contribuições em **português ou inglês**.

<table>
<tr>
<td width="33%"><img src="docs/marketing/img/arte-08-olhar-sobre-a-cidade.jpg" alt="Arte conceitual do 1brau: uma mulher observa a avenida ao entardecer, entre a comunidade e o centro." width="100%"></td>
<td width="33%"><img src="docs/marketing/img/arte-04-menina-correndo-na-comunidade.jpg" alt="Arte conceitual do 1brau: uma menina corre e sorri numa praça de comunidade." width="100%"></td>
<td width="33%"><img src="docs/marketing/img/arte-12-rua-da-comunidade-ao-anoitecer.jpg" alt="Arte conceitual do 1brau: um jovem observa a rua de uma comunidade ao anoitecer." width="100%"></td>
</tr>
</table>

[Galeria de artes e material de marketing](docs/marketing/README.md)


## Quem criou

**Saulo Ramos Calderon** é o autor do 1brau e criador do canal no YouTube [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (@saulocalderon), com cerca de 325 mil inscritos (dezembro de 2026). Ele fala de espiritualidade de um jeito simples e com o pé no chão. Nasceu em Santos (SP) e vive em São Paulo. Já pensava neste jogo há bastante tempo; a ideia ganhou corpo durante uma live no canal.

A página **[Sobre o 1brau](docs/SOBRE.md)** conta quem ele é (só o que é público), os objetivos do projeto, as ideias do game e um plano concreto de como deixar o jogo muito bem feito.

## Mecânicas principais

- **Nascimento e limitações:** cada vida começa com um nascimento em condição sorteada (rica ou pobre, em diferentes bairros e contextos). Independente da condição social, o personagem nasce sem certas habilidades sociais e emocionais — como a paciência e a gentileza automática — que precisam ser conquistadas.
- **Paracérebro:** o que o personagem desenvolve de verdade — virtudes, autocontrole, compreensão — fica registrado no *paracérebro* (para-brain) e acompanha o espírito na vida seguinte.
- **Caminho ético e tentação:** estudar, trabalhar com honestidade e se controlar diante de provocações aproximam o personagem das virtudes. O crime oferece dinheiro rápido; o jogo não proíbe esse atalho, apenas registra e devolve as consequências.
- **Karma e magnetismo:** roubar, matar ou agir com maldade acumula karma negativo, que dificulta a próxima encarnação. Quem carrega esse peso emite um magnetismo de agressividade: NPCs e outros jogadores passam a hostilizá-lo com mais facilidade.
- **Morte não encerra o jogo:** ao desencarnar, o espírito segue para o plano compatível com a frequência em que vibrou. Quem agiu mal permanece no Umbral por um tempo proporcional ao mal praticado (contado em dias reais), podendo integrar falanges e cumprir tarefas até se libertar. No limite extremo, o personagem perde o direito de reencarnar na Terra e é enviado a um exílio planetário.
- **Módulos de espiritualidade:** o jogador pode conhecer práticas e tradições diversas (como meditação e o contato com diferentes religiões) por dentro, sem que o jogo eleja uma delas como superior.

## Tecnologias

A primeira plataforma é o Windows. A base prevista do projeto é:

- **Unreal Engine 5** — motor do jogo, renderização e mundo aberto
- **Blender** — modelagem 3D de cenários e objetos
- **OpenStreetMap / Cesium** — reprodução geográfica de São Paulo
- **MetaHuman** — personagens humanos realistas (uso local; não entra no repositório público)
- **Epic Online Services** — conexão entre jogadores no mesmo mundo
- **IA para NPCs** — diálogos e reações emocionais dos personagens
- **Git com Git LFS** — versionamento de código e de arquivos grandes, aberto à comunidade

O passo a passo de instalação está no [guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md).

## Primeira versão

Para o projeto ser viável e a comunidade ver resultados cedo, a primeira versão é uma fatia pequena e completa da experiência:

- área jogável no bairro da **Liberdade** e em um **trecho da Avenida Paulista**
- **uma vida completa:** nascimento em condição sorteada, limitações iniciais, situações de provocação e a escolha entre o caminho ético e o crime
- **morte e passagem pelo Umbral:** desencarne, encaminhamento conforme a frequência vibrada e permanência no Umbral

Essa fatia deve demonstrar o princípio central do jogo: as escolhas feitas em vida têm consequências que continuam depois da morte. As demais áreas da cidade, o ciclo completo de reencarnações e o exílio planetário ficam para as versões seguintes.

O [documento de conceito](docs/README.md) descreve a visão, as mecânicas e o escopo com mais detalhe. O PDF será disponibilizado nesta pasta em breve.

## Documentação

- **[Briefing do 1brau](BRIEFING.md)** — ideias máximas e regras fundamentais que não podem ser tiradas
- **[Guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md)** — instalação, participação, regras e cuidados
- **[Sobre o 1brau](docs/SOBRE.md)** — o criador, os objetivos, as ideias e como fazer o jogo bem feito
- **[Roadmap](ROADMAP.md)** — etapas do projeto: 1) mapear a cidade, 2) padrões de aparência e proporção, 3) nascimento aleatório ponderado
- [Mapeamento de São Paulo](docs/mapeamento/README.md) — plano, fontes e licenças, caminhamento da Paulista e rascunho do nascimento
- [Sistema kármico](docs/design/sistema-karmico.md) — karma normal, nascimento, frequência e os oito planos
- [IA dos NPCs](docs/design/ia-dos-npcs.md) — personalidade, magnetismo e API do Grok (xAI)
- [Modelo de situações da comunidade](docs/ideias/MODELO.md) — para propor diálogos e reações emocionais
- [Artes e marketing](docs/marketing/README.md) — galeria de artes conceituais e material de imprensa

Em inglês: [README](README.en.md), [Briefing](BRIEFING.en.md), [Roadmap](ROADMAP.en.md), [Mapping plan](docs/mapeamento/PLAN.en.md), [Developer guide](docs/DEVELOPER-GUIDE.md), [About](docs/ABOUT.en.md), [Karma system](docs/design/karma-system.en.md), [NPC AI](docs/design/npc-ai.en.md).

## Como contribuir

O 1brau é um projeto comunitário. Precisamos de:

- **programadores** (Unreal Engine 5 / C++)
- **modeladores 3D** e **texturistas**
- **animadores**, **som** e **testers**
- **quem não programa:** a comunidade também pode contribuir escrevendo **diálogos, situações e reações emocionais**, que vão alimentar o comportamento dos NPCs. Use o [modelo em `docs/ideias/`](docs/ideias/MODELO.md) para enviar uma proposta.

Um servidor no **Discord** será anunciado em breve, e haverá **sábados comunitários**. Enquanto isso, abra uma issue ou um pull request neste repositório.

Leia o **[guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md)** (completo) e o [guia curto de contribuição](CONTRIBUTING.md).

## Assets da Epic Games

Não commite neste repositório assets da Epic obtidos no Fab, Megascans ou MetaHuman. A licença desses conteúdos **proíbe a redistribuição pública**. Eles podem ser usados no desenvolvimento local, mas não devem entrar no Git (nem mesmo via Git LFS).

## Licença

Este projeto está sob a licença [MIT](LICENSE). Copyright (c) 2026 Saulo Ramos Calderon.

## Autor

**Saulo Ramos Calderon**

Canal no YouTube [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (@saulocalderon)

## Contato

Canal oficial para falar com o autor e proprietário do projeto: **[saulocalderon@gmail.com](mailto:saulocalderon@gmail.com)**
