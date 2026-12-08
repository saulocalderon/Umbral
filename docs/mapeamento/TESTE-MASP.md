🇧🇷 Português | 🇺🇸 [English](TESTE-MASP.en.md) · [Mapeamento](README.md)

# Teste visual do MASP no Unreal

<p align="center"><img src="../img/masp-teste-paulista.png" alt="O MASP montado no Unreal Engine 5.8, visto da calçada da Avenida Paulista, em frente ao Parque Trianon." width="100%"></p>

*O MASP no Unreal Engine 5.8 (nível `/Game/Umbral/Testes/L_MASP`), visto da calçada da Avenida Paulista. É um rascunho de formas e posições, ainda sem acabamento.*

## O que é este teste

Antes de seguir com o mapeamento da cidade, fizemos um teste visual: montar o **MASP** dentro do Unreal para ver como a cidade vai aparecer no jogo. A cena tem:

- o **MASP** nas medidas publicadas: o vão livre de 70 m, os quatro pilares e as duas vigas de cobertura vermelhos, e a caixa de vidro suspensa;
- o belvedere (a praça embaixo do vão), a Avenida Paulista e as ruas em volta;
- uns 880 volumes de prédios vizinhos, em tons de cinza, e as árvores do Parque Trianon;
- luz de tarde, céu e neblina simples.

Os scripts estão em [`Tools/unreal/masp-teste`](../../Tools/unreal/masp-teste/README.md).

## Como rodar

Requisitos: Windows, **Unreal Engine 5.8** com o projeto Umbral, e Python 3 com `shapely` 2.x para preparar a cena.

1. **Ligue os plugins de Python** no editor (Edit > Plugins): *Python Editor Script Plugin* e *Editor Scripting Utilities*. Essa mudança no `Umbral.uproject` fica **só na sua máquina**, não vai para o Git.
2. **Baixe o entorno do MASP no OpenStreetMap** com a consulta [`overpass_masp.ql`](../../Tools/unreal/masp-teste/overpass_masp.ql) (Overpass API) e salve como `osm.json` numa pasta de trabalho **fora do repositório** (por exemplo, ao lado da pasta do projeto).
3. **Prepare a cena:**
   ```powershell
   python Tools\unreal\masp-teste\prep_scene.py --osm <pasta-de-trabalho>\osm.json --out <pasta-de-trabalho>\scene.json
   ```
4. **Monte o nível:**
   ```powershell
   .\Tools\unreal\masp-teste\run_masp.ps1 -Mode build
   ```
   O script instala o dispatcher `init_unreal.py` em `Content\Python\` (pasta local), cria a flag `RUN_MASP.flag` e abre o editor. O editor roda o script sozinho ao abrir. Não usamos `-ExecutePythonScript`, porque ele fecha o editor quando o script termina.
5. **Só as capturas** de um nível já montado: `.\Tools\unreal\masp-teste\run_masp.ps1 -Mode shots` (flag `SHOTS_MASP.flag`).

Para andar pela cena no editor: clique na viewport, segure o botão direito do mouse e use **W, A, S, D** (Q e E descem e sobem).

## Fontes de dados

- **OpenStreetMap**: plantas e alturas dos prédios vizinhos, ruas e parques, e a planta e a orientação do MASP (way 1370081491). **© colaboradores do OpenStreetMap**, licença **ODbL 1.0**: https://www.openstreetmap.org/copyright
- **Medidas publicadas do MASP** (projeto de Lina Bo Bardi): vão livre de 70 m, pilares, vigas e caixa de vidro.

Os extratos do OSM e o `scene.json` gerado **não vão para o Git**: cada pessoa gera os seus. As regras de licença e separação de fontes estão em [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md). O nível gerado fica em `Content/`, que também é local.

## O que ainda falta

- As vigas vermelhas do meio e o teto de concreto em caixotões embaixo do vão.
- A descida para a Avenida 9 de Julho.
- As cores reais dos prédios vizinhos, que por enquanto são caixas cinza.
- Materiais de verdade (concreto, vidro refletindo a rua, asfalto), luz e câmera ajustadas.
- O eixo do editor (gizmo) aparece no canto da imagem.

## Próximos passos

- Montar a **Avenida Paulista inteira**, da Consolação ao Paraíso, passando pela Rua Augusta, no mesmo estilo deste teste, com os prédios reais e a altura de cada um.
- Depois, fazer o **acabamento e a luz** de uma vez só.
