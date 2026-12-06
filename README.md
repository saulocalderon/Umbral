# Umbral

> **[Briefing do Umbral](BRIEFING.md)** — as ideias máximas do jogo e as **regras fundamentais (imutáveis)** em que ele é todo moldado.

Umbral é um jogo de mundo aberto, gratuito, de código aberto e sem fins lucrativos, concebido como uma ferramenta de educação espiritual. Nele, o jogador vive sucessivas encarnações e experimenta, na prática, a lei de causa e efeito: cada escolha — honesta ou desonesta, paciente ou agressiva — gera consequências que não terminam com a morte. Essas consequências acompanham o espírito no Umbral, a região espiritual densa para onde seguem os que viveram em baixa vibração, influenciam o tempo de permanência ali e as condições da reencarnação seguinte. O progresso interior fica guardado no paracérebro, o sistema que conserva as virtudes conquistadas de uma vida para outra, mesmo quando as condições materiais mudam por completo. O cenário é a São Paulo real, com destaque para a Avenida Paulista e o bairro da Liberdade.

O jogo não pretende converter ninguém nem impor uma religião. Ele oferece uma experiência em que o próprio jogador observa e sente os resultados das suas escolhas.

## Mecânicas principais

- **Nascimento e limitações:** cada vida começa com um nascimento em condição sorteada (rica ou pobre, em diferentes bairros e contextos). Independente da condição social, o personagem nasce sem certas habilidades sociais e emocionais — como a paciência e a gentileza automática — que precisam ser conquistadas.
- **Paracérebro:** o que o personagem desenvolve de verdade — virtudes, autocontrole, compreensão — fica registrado no paracérebro e acompanha o espírito na vida seguinte.
- **Caminho ético e tentação:** estudar, trabalhar com honestidade e se controlar diante de provocações aproximam o personagem das virtudes. O crime oferece dinheiro rápido; o jogo não proíbe esse atalho, apenas registra e devolve as consequências.
- **Karma e magnetismo:** roubar, matar ou agir com maldade acumula karma negativo, que dificulta a próxima encarnação. Quem carrega esse peso emite um magnetismo de agressividade: NPCs e outros jogadores passam a hostilizá-lo com mais facilidade.
- **Morte não encerra o jogo:** ao desencarnar, o espírito segue para o plano compatível com a frequência em que vibrou. Quem agiu mal permanece no Umbral por um tempo proporcional ao mal praticado (contado em dias reais), podendo integrar falanges e cumprir tarefas até se libertar. No limite extremo, o personagem perde o direito de reencarnar na Terra e é enviado a um exílio planetário.
- **Módulos de espiritualidade:** o jogador pode conhecer práticas e tradições diversas (como meditação e o contato com diferentes religiões) por dentro, sem que o jogo eleja uma delas como superior.

## Tecnologias

A primeira plataforma é o Windows. A base prevista do projeto é:

- **Unreal Engine 5** — motor do jogo, renderização e mundo aberto
- **Blender** — modelagem 3D de cenários e objetos
- **OpenStreetMap / Cesium** — reprodução geográfica de São Paulo
- **MetaHuman** — personagens humanos realistas
- **Epic Online Services** — conexão entre jogadores no mesmo mundo
- **IA para NPCs** — diálogos e reações emocionais dos personagens
- **Git com Git LFS** — versionamento de código e de arquivos grandes, aberto à comunidade

## Primeira versão

Para o projeto ser viável e a comunidade ver resultados cedo, a primeira versão é uma fatia pequena e completa da experiência:

- área jogável no bairro da **Liberdade** e em um **trecho da Avenida Paulista**
- **uma vida completa:** nascimento em condição sorteada, limitações iniciais, situações de provocação e a escolha entre o caminho ético e o crime
- **morte e passagem pelo Umbral:** desencarne, encaminhamento conforme a frequência vibrada e permanência no Umbral

Essa fatia deve demonstrar o princípio central do jogo: as escolhas feitas em vida têm consequências que continuam depois da morte. As demais áreas da cidade, o ciclo completo de reencarnações e o exílio planetário ficam para as versões seguintes.

O [documento de conceito](docs/README.md) descreve a visão, as mecânicas e o escopo com mais detalhe. O PDF será disponibilizado nesta pasta em breve.

## Documentação de design

- **[Briefing do Umbral](BRIEFING.md)** — ideias máximas e regras fundamentais que não podem ser tiradas
- [Sistema kármico](docs/design/sistema-karmico.md) — karma normal, nascimento, frequência e os oito planos
- [IA dos NPCs](docs/design/ia-dos-npcs.md) — personalidade, magnetismo e API do Grok (xAI)
- [Modelo de situações da comunidade](docs/ideias/MODELO.md) — para propor diálogos e reações emocionais

## Como contribuir

O Umbral é um projeto comunitário. Precisamos de:

- **programadores** (Unreal Engine 5 / C++)
- **modeladores 3D** e **texturistas**
- **quem não programa:** a comunidade também pode contribuir escrevendo **diálogos, situações e reações emocionais**, que vão alimentar o comportamento dos NPCs. Use o [modelo em `docs/ideias/`](docs/ideias/MODELO.md) para enviar uma proposta.

Um servidor no **Discord** será anunciado em breve. Enquanto isso, abra uma issue ou um pull request neste repositório. Veja também o [guia de contribuição](CONTRIBUTING.md).

## Assets da Epic Games

Não commite neste repositório assets da Epic obtidos no Fab, Megascans ou MetaHuman. A licença desses conteúdos **proíbe a redistribuição pública**. Eles podem ser usados no desenvolvimento local, mas não devem entrar no Git (nem mesmo via Git LFS).

## Licença

Este projeto está sob a licença [MIT](LICENSE). Copyright (c) 2026 Saulo Ramos Calderon.

## Autor

**Saulo Ramos Calderon**

Canal no YouTube [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (@saulocalderon)
