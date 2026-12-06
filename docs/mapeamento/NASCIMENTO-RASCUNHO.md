🇧🇷 Português · [Roadmap](../../ROADMAP.md)

# Nascimento aleatório ponderado — RASCUNHO

> **Rascunho.** Isto é a Etapa 3 do [roadmap](../../ROADMAP.md) e só será fechado depois do mapeamento da cidade. Os números abaixo são um ponto de partida para discussão, não uma regra.

## Princípio

O lugar de nascimento é sorteado (regra do [Briefing](../../BRIEFING.md)), mas **o sorteio segue a população real, não a área do mapa**. Como há muito mais pessoas pobres do que ricas ou de classe média, nascer numa região popular ou numa favela é bem mais provável do que nascer nos Jardins. Sempre há aleatoriedade: o raro é raro, não impossível.

Esse "karma normal" (condições de nascimento) muda o começo da vida — casa, risco, escola, deslocamento, acesso a saúde — mas **não é mais forte que a personalidade**.

## Pesos iniciais do corredor Paulista → Heliópolis (soma 100)

| Zona de nascimento | O que se vê ao "acordar" | Condição | Peso |
|---|---|---|---:|
| Jardins / Cerqueira César | Rua arborizada, portaria, silêncio relativo | Alta | 3 |
| Torres residenciais da Paulista / Consolação | Vista da avenida, elevador, ruído | Média-alta | 7 |
| Vila Mariana / Paraíso | Prédio baixo, padaria, metrô perto | Média | 15 |
| Bela Vista / Bixiga | Sobrado, cortiço, ladeira, teatro | Média-popular | 15 |
| Ipiranga tradicional | Casa, comércio de bairro, entorno do museu | Média-popular | 18 |
| Sacomã formal | Conjuntos, avenida, periferia consolidada | Popular | 12 |
| Heliópolis — ruas consolidadas | Alvenaria, comércio local, rua com nome | Popular | 18 |
| Heliópolis — vielas | Viela estreita, casa encostada, acesso a pé | Popular / precário | 12 |

Assim, cerca de 75% dos nascimentos caem em condição média-popular ou popular e só 10% em condição alta ou média-alta. Na média, a primeira vida nasce longe do vão do MASP, e chegar à Paulista vira parte do caminho.

## Como fica quando a cidade inteira estiver mapeada

1. Usar a população e a renda do **Censo 2022 do IBGE por setor censitário** (ver "Ideias futuras" no roadmap) para dar a cada setor um peso = número de moradores.
2. Dentro de cada setor, sortear um domicílio entre as edificações residenciais do inventário (GeoSampa).
3. A faixa de renda do setor define a condição inicial (casa, família, escola, risco), com uma variação aleatória.
4. Favelas e núcleos (camada HABISP do GeoSampa) precisam de plantas completas antes de receber nascimentos, para não nascer "no vazio".

## Cuidados

- Nascer numa favela é cotidiano, não "tour da pobreza": vizinho, rádio, cheiro de comida, viela que dá na rua maior.
- Toda zona de nascimento precisa de um interior jogável (nem que seja um cômodo), porque o nascimento é uma cena, não um alfinete no mapa.
- Nenhuma região é descrita de forma estereotipada.
