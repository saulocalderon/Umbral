🇧🇷 Português | 🇺🇸 [English](ROADMAP.en.md)

# Roadmap do 1brau

> [!IMPORTANT]
> **Prioridade atual: Etapa 1 — mapear a cidade de São Paulo inteira.** O foco total do projeto agora é só o [mapeamento](docs/mapeamento/PLANO.md). Pull requests de mapeamento são bem-vindos. Contribuições de outras features (jogabilidade, personagens, IA de NPCs, sincronização com a cidade real, votação, o nível da Paulista) esperam até o mapeamento terminar.
>
> Neste momento estamos mapeando São Paulo com as ferramentas já em uso: GeoSampa, Google Open Buildings, OpenStreetMap, os scripts em Python de [`Tools/city`](Tools/city/) e Cesium no Unreal Engine 5.8, entre outras. Estamos à procura de ferramentas novas e de ideias para o mapeamento: se você tiver uma sugestão, abra uma [issue](https://github.com/saulocalderon/Umbral/issues/new) ou uma [discussão](https://github.com/saulocalderon/Umbral/discussions).

O 1brau vai ser construído por etapas. Cada etapa só começa quando a anterior estiver bem estudada. As regras fundamentais do [Briefing](BRIEFING.md) valem para todas.

<p align="center"><img src="docs/marketing/img/arte-13-poster-portal-masp-paulista.jpg" alt="Cartaz do 1brau: um viajante atravessa um portal na Avenida Paulista, junto ao MASP." width="80%"></p>

## Etapa 1 — Mapear a cidade (etapa atual, foco total)

Antes de qualquer outra coisa, a gente estuda São Paulo inteira, do jeito que ela é: todos os prédios, casas, ruas, vielas, praças, relevo e marcos, em todas as subprefeituras, do centro às periferias e às favelas.

- Inventário de **todas as edificações do município** (cerca de 2,8 milhões no GeoSampa), com planta e altura, separadas por subprefeitura e distrito.
- Ruas, vielas e caminhos de pedestre (OpenStreetMap), relevo e marcos da cidade.
- Lacunas mapeadas: onde os dados abertos não mostram a cidade real (principalmente nas favelas), e como completar.
- Roteiro de rua (caminhamento), começando pela Avenida Paulista e pelo corredor Paulista → Vila Mariana → Ipiranga → Sacomã → Heliópolis.

Plano completo, fontes e licenças: **[docs/mapeamento](docs/mapeamento/README.md)**.

## Etapa 2 — Padrões de aparência e de proporção

Com a cidade estudada, definir como cada região se parece e em que proporção: tipos de prédio e de casa, materiais, fachadas, densidade, escala das ruas, vegetação, comércio, quantidade de pessoas e de carros. Esses padrões viram regras de geração procedural (PCG) no Unreal, e os marcos (MASP, Conjunto Nacional, Museu do Ipiranga etc.) são modelados à mão.

## Etapa 3 — Nascimento aleatório ponderado

O lugar onde o personagem nasce é sorteado, mas o sorteio segue a cidade real: **há muito mais pessoas pobres do que ricas ou de classe média**, então nascer numa região popular ou numa comunidade é bem mais provável do que nascer nos Jardins. Sempre com uma certa aleatoriedade. O primeiro rascunho dos pesos está em [docs/mapeamento/NASCIMENTO-RASCUNHO.md](docs/mapeamento/NASCIMENTO-RASCUNHO.md).

## Próximas etapas

A definir. Elas serão pensadas depois do mapeamento, com a comunidade.

## Ideias futuras: sincronização com a cidade real

> **Atenção:** são ideias para o futuro, **não** trabalho atual. Nada disso começa antes de a Etapa 1 estar pronta, e cada ideia ainda precisa de estudo de dados, licenças e privacidade.

A ideia é que algumas coisas do jogo acompanhem a São Paulo de verdade, a partir de dados abertos:

- **Renda e população:** o Censo 2022 do IBGE, por setor censitário (praticamente quarteirão a quarteirão), como base do nascimento aleatório ponderado: quantas pessoas moram em cada lugar e com que renda.
- **Saúde:** dados do DATASUS e da Prefeitura (doenças, mortalidade, hospitais e postos por região) para definir a expectativa de vida e o risco de doença conforme o lugar de nascimento, como já diz o briefing.
- **Movimentação:** os ônibus em tempo real da SPTrans (API Olho Vivo) e os horários (GTFS) do metrô e da CPTM, para o trânsito e o transporte do jogo seguirem a cidade.
- **Clima e hora:** chuva, temperatura, dia e noite iguais aos de São Paulo naquele momento.
- **Segurança:** estatísticas de criminalidade por região da Secretaria da Segurança Pública (SSP-SP) para definir o risco de ataque em cada lugar.
- **Política dentro do jogo:** os jogadores votam, no próprio jogo, em vereadores e em um prefeito **do 1brau**. As decisões desses eleitos mudam a cidade (saúde, polícia, impostos) e têm consequências kármicas. **Partidos e candidatos reais ficam de fora**, para a comunidade continuar apartidária e o jogo não virar briga política.
