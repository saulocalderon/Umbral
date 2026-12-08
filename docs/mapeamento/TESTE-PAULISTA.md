🇧🇷 Português | 🇺🇸 [English](TESTE-PAULISTA.en.md) · [Mapeamento](README.md)

# Avenida Paulista no Unreal: da Consolação ao Paraíso

<p align="center"><img src="../img/paulista-v3-masp-rua.jpg" alt="A Avenida Paulista no Unreal Engine 5.8, versão 3: o MASP com a estrutura vermelha e a caixa de vidro, visto da calçada, com prédios em volumes simples e árvores em forma de bola." width="100%"></p>

*Versão 3 (volumes simples), vista da calçada da Avenida Paulista em frente ao MASP. Os prédios ainda são caixas lisas e as árvores são bolas verdes.*

<p align="center"><img src="../img/paulista-v3-gazeta.jpg" alt="A Avenida Paulista no Unreal Engine 5.8, versão 3, perto do Edifício Gazeta: a avenida com o canteiro central de grama e as fileiras de árvores entre torres em tons claros." width="100%"></p>

*Versão 3, perto do Edifício Gazeta: a avenida, o canteiro central e as fileiras de árvores.*

## O que é

Depois do [teste visual do MASP](TESTE-MASP.md), montamos a **Avenida Paulista inteira**, da Consolação ao Paraíso (Praça Oswaldo Cruz), passando pela Rua Augusta, com cerca de um quarteirão de profundidade de cada lado. São uns 2,7 km de avenida. Há duas versões:

| | Versão 3 (volumes simples) | Versão 4 (plantas reais) |
|---|---|---|
| Nível no Unreal | `/Game/Umbral/Testes/L_Paulista` | `/Game/Umbral/Testes/L_Paulista_v4` |
| Prédios | 12.754 caixas orientadas, recortadas das plantas do OpenStreetMap, com cores sólidas sorteadas | 6.726 plantas reais da camada unificada (GeoSampa), extrudadas até a altura real; o OpenStreetMap completa 98 lacunas |
| Fachadas | cor lisa | grade de janelas por andar (cerca de 2,9 m em prédios residenciais, 3,6 m em escritórios), em quatro tipos: janelas na parede, faixas horizontais, cortina de vidro e parede lisa; térreo com vitrine |
| Cores | paleta clara sorteada | tags de cor do OpenStreetMap (5 prédios), piloto de cores (7) e a paleta de São Paulo (`paleta_fallback.json`) para o resto |
| Marcos | Conjunto Nacional, Gazeta (com antena), Casa das Rosas | os mesmos, mais a **FIESP** (Av. Paulista 1313, torre que afina para cima) e o Itaú Cultural |
| Árvores | 789, tronco com três bolas | 11.701: 4.545 em posição real (camada `geoportal:arvore` do GeoSampa), 54 do OpenStreetMap e 7.102 colocadas dentro das copas mapeadas pelo GeoSampa (927 delas no Trianon, mais denso) |
| Formas de árvore | bola | 9 formas procedurais, 2 variantes cada: tipuana, sibipiruna, ipê amarelo, roxo e verde, palmeira, árvore pequena de rua, árvore de mata e quaresmeira |
| Ruas | avenida com canteiro, ruas transversais, calçadas | asfalto, calçadas com meio-fio, canteiro central de grama e faixas de pista tracejadas |
| Desempenho | 23.529 atores separados (o Windows avisou falta de memória) | prédios e ruas juntados em 82 malhas (uma de prédios e uma de ruas por quadrado de 400 m, com Nanite); árvores instanciadas |
| Situação | **rodou** no Unreal; imagens acima | **ainda não testada no Unreal**: o computador de teste ficou offline no meio da execução |

O **MASP detalhado** do teste anterior (pilares e vigas vermelhos, caixa de vidro, teto em caixotões) fica nas duas versões. A luz é a mesma; o acabamento vem depois, de uma vez só.

### Lanchonete na Av. Paulista, 1000

A versão 4 tem uma fachada de lanchonete no térreo do **Edifício Paulista Mil** (Av. Paulista, 1000), no lado voltado para a avenida: vitrine de vidro, faixa vermelha com filetes amarelos, marquise vermelha e uma placa de texto genérica **"LANCHONETE"**. Não usamos o logotipo nem os arcos dourados do McDonald's (marca registrada).

O OpenStreetMap **não confirma** um McDonald's no número 1000. Ele registra McDonald's na Av. Paulista nos números 810, 1811 e 2034, e outros perto, na Rua Augusta 1858 e na Rua Pamplona 734. O número 1000 aparece como "Edifício Paulista Mil". A fachada foi colocada no 1000 a pedido; se o endereço certo for outro, é só mudar.

## Como rodar

Requisitos: Windows, **Unreal Engine 5.8** com o projeto Umbral, Python 3 com `numpy`, `shapely` 2.x e `pyproj`. Os scripts estão em [`Tools/unreal/paulista`](../../Tools/unreal/paulista/README.md).

1. **Ligue os plugins de Python** no editor (Edit > Plugins): *Python Editor Script Plugin* e *Editor Scripting Utilities*. Essa mudança no `Umbral.uproject` fica só na sua máquina.
2. **Baixe o OpenStreetMap** do corredor (blocos, eixo da avenida e árvores/endereços):
   ```powershell
   python Tools\unreal\paulista\fetch_osm_tiles.py --out <pasta-de-dados> --extra
   ```
3. **Versão 3:** junte os blocos em `paulista_scene.json`:
   ```powershell
   python Tools\unreal\paulista\prep_paulista.py --data <pasta-de-dados>
   ```
4. **Versão 4:** no computador que tem a camada unificada e acesso ao GeoSampa, recorte os prédios e baixe as camadas de árvores e de cobertura vegetal:
   ```powershell
   python Tools\unreal\paulista\coleta.py --assets C:\UmbralAssets --out <pasta-de-dados>\dados
   python Tools\unreal\paulista\prep_v4.py --data <pasta-de-dados>
   python Tools\unreal\paulista\trees_v4.py --out <pasta-de-dados>\out
   ```
5. **Monte o nível:**
   ```powershell
   .\Tools\unreal\paulista\run_paulista.ps1 -Version v3 -DataDir <pasta-de-dados>
   .\Tools\unreal\paulista\run_paulista.ps1 -Version v4 -DataDir <pasta-de-dados>
   ```
   O script instala o dispatcher `init_unreal.py` em `Content\Python\` (pasta local), copia os dados para a pasta de trabalho e inicia um vigia que fecha e reabre o editor com a flag `v3.flag` ou `v4.flag`. O editor continua aberto no nível no fim. Não usamos `-ExecutePythonScript`, porque ele fecha o editor quando o script termina.

Para andar pela cena: clique na viewport, segure o botão direito do mouse e use **W, A, S, D** (Q e E descem e sobem).

## Fontes de dados

- **Prefeitura do Município de São Paulo — GeoSampa**, licença **CC BY-SA 4.0**: plantas e alturas dos prédios (camada unificada de edificações) e as camadas de árvores (`geoportal:arvore`) e de cobertura vegetal (`geoportal:cobertura_vegetal`). https://geosampa.prefeitura.sp.gov.br
- **OpenStreetMap**: ruas, parques, eixo da avenida, nomes e endereços, cores de prédio quando existem e árvores. **© colaboradores do OpenStreetMap**, licença **ODbL 1.0**: https://www.openstreetmap.org/copyright
- **Paleta de cores de reserva** (`paleta_fallback.json`): proposta nossa, ainda não conferida em campo.

As regras de licença estão em [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md). Os extratos, as malhas geradas e os níveis ficam **fora do Git**. Nenhuma imagem do Google Street View, Esri ou Bing foi usada como dado.

## O que ainda falta

- **Testar a versão 4 no Unreal** e conferir as imagens.
- O terreno é plano: não há o relevo real da avenida.
- A maioria das cores dos prédios vem da paleta, não da cor real.
- A maioria das espécies de árvore é sorteada de uma mistura típica das ruas de São Paulo: só 106 pontos do GeoSampa dizem a espécie. As árvores colocadas dentro das copas mapeadas são uma estimativa de posição.
- Luz e acabamento (materiais de verdade) vêm depois.
