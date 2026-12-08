🇧🇷 Português | 🇺🇸 [English plan](PLAN.en.md) · [Roadmap](../../ROADMAP.md)

# Mapeamento de São Paulo (Etapa 1)

<p align="center"><img src="../marketing/img/arte-09-rua-a-noite.jpg" alt="Arte conceitual do 1brau: cena noturna numa rua molhada de São Paulo." width="100%"></p>


A primeira etapa do 1brau é mapear a cidade inteira, do jeito que ela é. Esta pasta reúne o estudo:

- **[PLANO.md](PLANO.md)** — o plano de mapeamento da cidade toda: fontes, licenças, o que pode entrar no jogo e o que é só referência, pipeline, cobertura por subprefeitura e como ajudar. ([English](PLAN.en.md))
- **[FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md)** — cada fonte de dados, a licença verificada e o crédito obrigatório.
- **[CAMINHAMENTO-PAULISTA.md](CAMINHAMENTO-PAULISTA.md)** — roteiro de rua: a Avenida Paulista inteira, as descidas e o corredor até Heliópolis.
- **[NASCIMENTO-RASCUNHO.md](NASCIMENTO-RASCUNHO.md)** — *rascunho* dos pesos do nascimento aleatório (mais gente pobre do que rica).
- **[TESTE-MASP.md](TESTE-MASP.md)** — teste visual do MASP no Unreal Engine 5.8: como rodar, fontes (OpenStreetMap, ODbL), o que falta e próximos passos (a Avenida Paulista inteira). ([English](TESTE-MASP.en.md))
- **[TESTE-PAULISTA.md](TESTE-PAULISTA.md)** — a Avenida Paulista inteira no Unreal, da Consolação ao Paraíso: versão 3 (volumes simples, rodou) e versão 4 (plantas reais do GeoSampa, fachadas, árvores; ainda não testada no Unreal). ([English](TESTE-PAULISTA.en.md))

Os scripts estão em [`Tools/city`](../../Tools/city/README.md). **Os dados baixados não ficam no Git**: cada pessoa roda os scripts e guarda os dados fora do repositório.
