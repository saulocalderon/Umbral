🇧🇷 Português | 🇺🇸 [English](DEVELOPER-GUIDE.md)

# Guia do desenvolvedor — 1brau

Tudo o que você precisa para entrar no projeto, instalar as ferramentas, contribuir e não quebrar as regras que sustentam o jogo.

O 1brau é um jogo de mundo aberto, gratuito, de código aberto e sem fins lucrativos, concebido como ferramenta de educação espiritual. A plataforma principal de desenvolvimento e de build é o **Windows**. Contribuições de documentação, arte no Blender e ideias são bem-vindas em qualquer idioma e também a partir de macOS ou Linux.

Aceitamos contribuições em **português ou inglês**.

---

## Sumário

1. [Visão rápida e regras imutáveis](#1-visão-rápida-e-regras-imutáveis)
2. [Requisitos de hardware](#2-requisitos-de-hardware)
3. [O que instalar e como](#3-o-que-instalar-e-como)
4. [Clonar e abrir o projeto](#4-clonar-e-abrir-o-projeto)
5. [Como participar](#5-como-participar)
6. [Regras](#6-regras)
7. [Cuidados](#7-cuidados)
8. [Estrutura de pastas e convenções](#8-estrutura-de-pastas-e-convenções)
9. [FAQ e solução de problemas](#9-faq-e-solução-de-problemas)

---

## 1. Visão rápida e regras imutáveis

Leia primeiro o **[Briefing do 1brau](../BRIEFING.md)**. Ele reúne as ideias máximas do jogo e as **12 regras fundamentais (imutáveis)** em que o 1brau inteiro é moldado.

Qualquer contribuição — código, Blueprint, arte, áudio, situação ou diálogo — **precisa respeitar essas regras**. Elas podem ser aprofundadas e calibradas, mas o princípio de cada uma permanece. Em resumo:

1. Você nasce aleatoriamente (não há menu de nascimento).
2. O game é ações e reações (causa e efeito visíveis).
3. Há travas e controle, para o mundo e o propósito educativo não se quebrarem.
4. Cada vida tem um tempo, proporcional às condições daquela encarnação.
5. A maldade facilita de um lado (dinheiro, atalho) e cobra do outro (karma, Umbral, próximo nascimento).
6. Na primeira vida você não lembra de nada e não tem acesso ao processo; o acesso cresce vida após vida.
7. A morte não encerra o jogo: é passagem para o plano compatível com a frequência.
8. O progresso interior não se perde: fica no *paracérebro* (para-brain) e segue para a vida seguinte.
9. Karma negativo emite magnetismo; o mundo e as pessoas reagem a isso.
10. Liberdade de escolha, sem imposição religiosa e sem eleger uma tradição como superior.
11. O projeto é aberto, gratuito e sem fins lucrativos. Ser código aberto não tira a autoria de Saulo Ramos Calderon.

Documentos irmãos:

- [Sobre o criador, os objetivos e como fazer o jogo bem feito](SOBRE.md)
- [Sistema kármico](design/sistema-karmico.md)
- [IA dos NPCs](design/ia-dos-npcs.md)
- [Modelo de situações da comunidade](ideias/MODELO.md)
- [Como contribuir](../CONTRIBUTING.md) (versão curta; este guia é o detalhamento)

---

## 2. Requisitos de hardware

Fonte oficial da Epic, consultada em 6 de dezembro de 2026: [Hardware and Software Specifications for Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine).

### Mínimo (para abrir o editor e trabalhar com cuidado)

A documentação oficial da Epic lista requisitos de **software** mínimos e um perfil de hardware **recomendado**, não uma tabela rígida de “mínimo de GPU/RAM”. Na prática, para desenvolver no Windows:

| Item | Orientação prática |
| --- | --- |
| Sistema | Windows 10 22H2 (64 bits) ou Windows 10 Enterprise 21H2, conforme o [mínimo oficial para rodar o motor](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) |
| Processador | Quad-core Intel ou AMD, 2,5 GHz ou mais |
| Memória | 16 GB de RAM é o chão apertado; o editor e a compilação de shaders sofrem. Prefira 32 GB |
| Placa de vídeo | Compatível com DirectX 12, drivers atualizados. Sem isso, Nanite e Lumen ficam comprometidos |
| Disco | SSD, com folga grande (veja abaixo) |

### Recomendado (desenvolvimento confortável no UE5)

Segundo a tabela oficial de hardware recomendado da Epic:

| Item | Requisito oficial |
| --- | --- |
| Sistema | Windows 11 |
| Processador | Quad-core Intel ou AMD, 2,5 GHz ou mais |
| Memória | 32 GB de RAM |
| VRAM | 8 GB ou mais |
| Placa de vídeo | Compatível com DirectX 12, com os drivers mais recentes |

A própria Epic observa que algumas funções ainda rodam em DirectX 11, mas recomenda DirectX 12 para a maior parte dos jogos. Para **Lumen com ray tracing em hardware** e MegaLights, a documentação pede GPU das séries **NVIDIA RTX 2000 ou mais nova**, **AMD RX 6000 ou mais nova**, ou **Intel Arc A-Series ou mais nova**, além de Shader Model 6 habilitado no projeto. **Nanite** e Virtual Shadow Maps exigem DirectX 12 com Shader Model 6 (e atomics). Detalhes: a mesma [página de especificações](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine), seção *Requirements for UE5 Rendering Features*.

Para compilação local de C++, a Epic sugere, como linha de base prática, uma máquina com **12 a 16 núcleos** quando não houver compilação distribuída.

Alvo de desempenho do jogo (orçamento de performance, ver [SOBRE.md](SOBRE.md)): notebooks com **RTX 3060 / RTX 3070** devem rodar a fatia jogável com qualidade aceitável. Isso é meta de *playtest*, não o mínimo para abrir o editor.

### Espaço em disco

Reserve de verdade. Números típicos, não uma promessa exata da Epic:

- Instalação do **Unreal Engine 5**: cerca de **60 a 100 GB ou mais**, conforme a versão e os componentes (alvo de plataforma, templates, debug symbols).
- Além do motor: o projeto, o **Derived Data Cache** (shaders, nanite, compressões), `Saved/`, builds de pacote e o Visual Studio facilmente pedem **mais 100 GB**.
- Coloque o motor e o projeto num **SSD grande** (de preferência dedicado ou com muito espaço livre). HD mecânico torna o editor e a compilação de shaders lentos demais para o dia a dia.
- Uma folga inicial saudável é **200 GB livres** nesse SSD, antes mesmo de o projeto crescer.

---

## 3. O que instalar e como

Plataforma principal: **Windows 10 ou Windows 11**. A ordem abaixo evita retrabalho.

### 3.1 Git e Git LFS

O repositório já está configurado para Git LFS (veja `.gitattributes`). Sem o LFS, os binários baixam como ponteiros e o projeto Unreal não abre direito.

No PowerShell ou no Prompt, com [winget](https://learn.microsoft.com/windows/package-manager/winget/):

```powershell
winget install --id Git.Git -e --source winget
winget install --id GitHub.GitLFS -e --source winget
```

Feche e reabra o terminal, depois:

```powershell
git --version
git lfs version
git lfs install
```

`git lfs install` habilita o LFS na sua conta de usuário do Git (é por máquina, não por repositório). Faça isso **antes** de clonar.

### 3.2 Epic Games Launcher e Unreal Engine 5

1. Instale o launcher:

   ```powershell
   winget install --id EpicGames.EpicGamesLauncher -e --source winget
   ```

   Ou baixe em [https://store.epicgames.com/download](https://store.epicgames.com/download).
2. Entre com a **sua conta da Epic** (gratuita). O Unreal só instala com login.
3. Em *Unreal Engine* → *Library* → *Engine versions* → *Install*, escolha a versão do motor.

**Versão do Unreal Engine 5 deste projeto: 5.8 (5.8.4).** O `Umbral.uproject` fixa `"EngineAssociation": "5.8"`. **Todas as pessoas do time devem usar exatamente a mesma versão (5.8.x)**. Versões diferentes quebram assets, módulos e o CI. Não instale “qualquer 5.x” e não deixe o editor “converter” o projeto para outra versão.

Se um dia o time decidir subir de versão, isso é uma decisão coletiva: atualize este parágrafo e o `.uproject` no mesmo PR.

**Plugin Cesium for Unreal (mapa e relevo reais de São Paulo):** versão **2.32.0** para UE 5.8 (arquivo `CesiumForUnreal-58-v2.32.0.zip` em [CesiumGS/cesium-unreal, releases](https://github.com/CesiumGS/cesium-unreal/releases)). Extraia em `Plugins/CesiumForUnreal/` dentro do projeto. A pasta está no `.gitignore` (são mais de 1 GB de binários), então cada pessoa instala a sua; o `Umbral.uproject` já habilita o plugin. O plugin compila junto com o projeto na primeira vez (demora).

Instale o motor no SSD grande. No launcher, você escolhe o disco e a pasta no momento da instalação.

Documentação: [Install Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/install-unreal-engine).

### 3.3 Visual Studio (C++)

O 1brau será um projeto **C++ e Blueprint**. Quem só escreve situações ou modela no Blender não precisa do Visual Studio. Quem abre o `.uproject` para programar ou gerar arquivos de projeto, precisa.

Fonte oficial, consultada em 6 de dezembro de 2026: [Setting Up Visual Studio for Unreal Engine](https://dev.epicgames.com/documentation/en-us/unreal-engine/setting-up-visual-studio-development-environment-for-cplusplus-projects-in-unreal-engine).

A edição Community é gratuita e suficiente.

**Qual Visual Studio instalar** depende da versão do UE que o projeto fixar (tabela oficial de compatibilidade na mesma página):

| Unreal Engine | Visual Studio (resumo oficial) |
| --- | --- |
| 5.4 a 5.7 | Visual Studio **2022** (17.8 ou posterior; 17.14 recomendado nas 5.6/5.7) |
| 5.7 | VS 2022 é o padrão; VS 2026 aparece como experimental |
| 5.8 ou 5.9 | A documentação atual pede **Visual Studio 2026** para o desenvolvimento geral (VS 2022 17.14+ ainda aparece na tabela da 5.8, com ressalvas). Confirme na página oficial na hora de fixar a versão |

O projeto está fixado no **UE 5.8**. A Epic indica Visual Studio 2026 para o desenvolvimento geral na 5.8, mas o **Visual Studio 2022 Community 17.14** (toolchain MSVC 14.44, workloads *Game development with C++* e *Desktop development with C++*) compilou o projeto 1brau com sucesso no UE 5.8.4, e é o que a máquina principal do projeto usa. Quem preferir o VS 2026 deve seguir a página oficial da Epic. Não misture toolchains no mesmo branch.

**Workloads** a marcar no instalador (aba *Workloads*), alinhados ao que a Epic pede:

- **Game development with C++**
- **Desktop development with C++**
- **.NET desktop development**
- **.NET Multi-platform App UI development** (exigido na documentação atual)

**Componentos**, no painel *Installation details*, expandindo *Game development with C++*:

- C++ profiling tools
- C++ AddressSanitizer (recomendado)
- **Windows 10 ou 11 SDK** — a página oficial cita no mínimo 10.0.18362 e, na tabela de software, mínimo **10.0.22621.0**, recomendado **10.0.26100 ou mais novo**
- Unreal Engine installer (opcional, mas listado pela Epic)
- O instalador puxa o **MSVC** e o **.NET** correspondentes; se o Visual Studio avisar componentes faltando ao abrir o `.sln`, aceite *Install*

Exemplo com winget (Visual Studio 2022 Community; ajuste os workloads se for o VS 2026):

```powershell
winget install --id Microsoft.VisualStudio.2022.Community -e --source winget --override "--wait --passive --add Microsoft.VisualStudio.Workload.NativeGame --add Microsoft.VisualStudio.Workload.NativeDesktop --add Microsoft.VisualStudio.Workload.ManagedDesktop --includeRecommended"
```

Depois, abra o **Visual Studio Installer** → *Modify* e confira se os workloads e o Windows SDK estão mesmo marcados. O `winget` sozinho às vezes deixa um componente de lado.

Se for a primeira vez que o Unreal roda nesta máquina, o launcher instala pré-requisitos (incluindo redistributables). Quem compilou o motor a partir do código-fonte deve rodar o instalador em `Engine/Extras/Redist/en-us/`, como a Epic descreve na mesma documentação.

### 3.4 Blender

Para modelagem, UV e exportação (FBX/glTF) rumo ao Unreal:

```powershell
winget install --id BlenderFoundation.Blender -e --source winget
```

Ou em [https://www.blender.org/download/](https://www.blender.org/download/). Qualquer pessoa pode modelar no Blender no Windows, no Mac ou no Linux; a integração final e o import no projeto acontecem no Windows.

### 3.5 Opcional: VS Code ou Rider

A Epic também descreve suporte a **VS Code** e **JetBrains Rider** no lugar do Visual Studio, para edição de C++. Não são obrigatórios. Se usar um deles, continue com os workloads de C++ e o Windows SDK instalados (o motor precisa do compilador MSVC no Windows).

### 3.6 macOS e Linux

- **macOS e Linux** servem bem para: documentação, issues, o modelo em `docs/ideias/`, e trabalho de arte no Blender.
- **Windows é necessário** para gerar arquivos de projeto, compilar, empacotar e validar o jogo neste repositório, enquanto a primeira plataforma for o Windows.
- Quem está no Mac pode acompanhar o desenvolvimento por acesso remoto a uma máquina Windows, se tiver uma à disposição. Isso não substitui o build oficial no Windows.

### 3.7 Conferência rápida no Windows

No terminal:

```powershell
git --version
git lfs version
git lfs env
```

No *Apps*: Epic Games Launcher, Visual Studio 2022 (ou a edição combinada com a versão do UE), Blender. No launcher da Epic: o Unreal Engine na versão combinada do projeto, quando ela existir.

---

## 4. Clonar e abrir o projeto

O repositório público é [https://github.com/saulocalderon/Umbral](https://github.com/saulocalderon/Umbral).

Ele contém o projeto Unreal Engine 5.8 (`Umbral.uproject`, o módulo C++ em `Source/` e o conteúdo em `Content/`), as configurações em `Config/`, os scripts de mapeamento em `Tools/` e a documentação em `docs/`, além de licença, `.gitignore`, `.gitattributes` (LFS) e `.env.example`.

### 4.1 Clonar

Faça um *fork* no GitHub se for contribuir de fora, depois:

```powershell
git clone https://github.com/SEU_USUARIO/Umbral.git
cd Umbral
git lfs install
git lfs pull
```

No clone direto do repositório oficial (leitura ou quem tem permissão de push):

```powershell
git clone https://github.com/saulocalderon/Umbral.git
cd Umbral
git lfs install
git lfs pull
```

Se pular o `git lfs pull`, arquivos `.uasset`, texturas, áudio e meshes podem ficar só com o ponteiro do LFS (poucos bytes). Veja o [FAQ](#9-faq-e-solução-de-problemas).

### 4.2 Abrir o projeto no Unreal

1. Confirme que a versão do Unreal instalada é **a mesma** declarada no `.uproject` (5.8) e que o plugin Cesium for Unreal está em `Plugins/CesiumForUnreal/` (veja a [seção 3.2](#32-epic-games-launcher-e-unreal-engine-5)).
2. Clique com o botão direito no `.uproject` → *Generate Visual Studio project files* (ou, no Unreal, *Tools* → *Refresh Visual Studio Project*).
3. Abra o `.uproject` no Unreal Editor, ou abra o `.sln` no Visual Studio e compile o alvo do jogo (*Development Editor*, plataforma *Win64*).
4. Se o editor pedir para recompilar módulos, aceite. A primeira abertura compila shaders e pode levar bastante tempo; deixe o computador ligado e o SSD com espaço.

Não faça commit dos arquivos gerados: `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `.sln`, `.vs/` — eles já estão no `.gitignore`.

Cópia de `.env.example` para `.env` (só na sua máquina) quando for trabalhar com a API dos NPCs. Nunca commite o `.env`.

---

## 5. Como participar

### 5.1 Papéis

Você não precisa programar para ajudar.

| Papel | O que faz |
| --- | --- |
| Programação C++ / Blueprint | Gameplay, sistemas kármicos, ferramentas, integração da IA, UI |
| Modelagem 3D | Cenários e objetos, de preferência no Blender, com licença compatível |
| Textura / lookdev | Materiais e texturas originais ou com licença redistribuível |
| Animação | Personagens, cinematicas leves, preview de NPCs |
| Som | Ambientes, Foley, música original com licença clara |
| Escrita (sem programar) | Situações, diálogos e reações emocionais no [modelo `docs/ideias/`](ideias/MODELO.md) |
| Testes | Jogar as fatias jogáveis, relatar bugs, sentir se a Regra 5 (compensação) está clara |
| Documentação | Tradução, clareza dos guias, revisão ética das cenas |

Um servidor no **Discord** será anunciado em breve. Em paralelo, planejamos **sábados comunitários** — encontros para alinhar tarefas, revisar PRs e jogar juntos o que estiver jogável. Até o Discord existir, o ponto de encontro é este repositório (issues e pull requests).

### 5.2 Fluxo: fork, branch e pull request

1. Abra uma **issue** descrevendo a ideia ou o problema antes de um trabalho grande. Assim evitamos dois PRs no mesmo arquivo binário.
2. Faça *fork* (se não tiver permissão no repositório) e crie um **branch** a partir de `main`.
3. Trabalhe no branch, com commits claros.
4. Abra um **pull request** para `main`, explicando o que mudou, como testou e de quais regras do Briefing a mudança se aproxima.
5. Espere o **code review**. Não faça merge da sua própria alteração substancial sem olho de outra pessoa, quando houver quem revise.
6. Responda aos comentários; atualize o mesmo branch (não abra um PR novo para o mesmo assunto).

### 5.3 Nomes de branch

Use um prefixo e um resumo curto, em minúsculas, com hífen:

```text
feat/magnetismo-npc
fix/lfs-gitignore
docs/guia-desenvolvedor
art/liberdade-calcada
design/situacao-banca
chore/atualizar-gitignore
```

Prefixos habituais: `feat/`, `fix/`, `docs/`, `art/`, `audio/`, `design/`, `chore/`.

### 5.4 Mensagens de commit

Modo **imperativo**, em **português do Brasil ou inglês** (os dois são bem-vindos). Frase curta que complete “este commit…”.

Bom:

```text
Adiciona pontuação kármica da provocação no trânsito
Corrige fallback da fala do NPC quando a API falha
Documenta o bloqueio de assets da Epic no guia
```

Evite: `ajuste`, `wip`, `update files`, ` assinei o que o editor mandou`.

### 5.5 Issues e labels

Use issues para bugs, propostas de design, tarefas de arte e dúvidas. Quando as labels forem criadas no repositório, o uso previsto é:

- `bug`, `enhancement`, `docs`, `art`, `design`, `good first issue`
- `precisa-de-discussao` — contraria ou aprofunda uma regra; espera o autor ou a revisão de design
- `bloqueado` — depende de algo que ainda não está no Briefing (por exemplo, os tipos 2 e 3 de karma)

Não invente os tipos 2 e 3 de karma, nomes extras para as dimensões inferiores, ou mecânicas que contradigam uma regra imutável. Deixe em aberto o que o Briefing deixou em aberto.

### 5.6 Revisão de código e de conteúdo

- Código C++ e Blueprints: pelo menos uma revisão de quem conhece o trecho, quando houver time para isso.
- Arte e áudio: conferir licença e pasta correta **antes** do merge.
- Situações e diálogos: tom do 1brau, causa e efeito, e o cuidado ético das cenas escuras (educar, não glorificar).
- Quando houver CI (compilação automática, lint, checagem de LFS), o PR precisa passar nos checks.

---

## 6. Regras

1. **Respeite as regras imutáveis do [Briefing](../BRIEFING.md).** Uma contribuição que as enfraqueça não entra, por mais elegante que o código seja.
2. **Código de conduta (resumo).** Trate as pessoas com respeito. Não há espaço para ódio, assédio, discriminação ou ataque pessoal. O 1brau não é palco para proselitismo nem para impor religião — nem no jogo, nem no repositório, nem no futuro Discord. Discordância de design se discute no mérito, com calma.
3. **Marca do projeto.** A licença MIT vale para o código e para os documentos associados, nos termos do arquivo [LICENSE](../LICENSE). Isso **não** autoriza uso comercial da marca, do nome e da identidade do projeto oficial *1brau* como se fossem seus: não apresente um *fork* como “o” 1brau, não venda o nome, não use a comunicação do canal ou do jogo para parecer o projeto oficial. A autoria da obra é de Saulo Ramos Calderon.
4. **Licença das contribuições.** Ao contribuir, você concorda em licenciar sua contribuição sob a [MIT](../LICENSE) do repositório.
5. **Crédito.** Quem contribui mantém o crédito. Nomes entram nos créditos do jogo e na história do Git. Não apague autoria alheia. Não faça commit em nome de outra pessoa.

---

## 7. Cuidados

Estes pontos evitam prejuízo legal, técnico e ético. Leia com atenção.

### 7.1 Nunca commite assets da Epic nem conteúdo de terceiro sem licença compatível

**Não entre no Git** (nem via LFS) conteúdo obtido no **Fab**, **Megascans**, **MetaHuman**, marketplace da Epic ou qualquer pacote cuja licença **proíba redistribuição pública**. A licença desses conteúdos da Epic impede que eles sejam publicados num repositório aberto. Você pode usá-los **só na sua máquina**, no desenvolvimento local. Pastas como `Content/Megascans/`, `Content/Fab/` e `Content/MetaHumans/` já estão no `.gitignore`.

No repositório público, só entre:

- assets **originais** seus ou da comunidade, com a licença anotada;
- ou conteúdo **CC0** / **CC BY** (ou equivalente claramente redistribuível), com a atribuição exigida e um arquivo de licença ou um registro em `docs/` ou junto ao asset.

Em dúvida, não commite. Abra uma issue.

### 7.2 Binários só no Git LFS, e a cota do GitHub

`.uasset`, `.umap`, FBX, Blend, texturas, áudio e os demais tipos listados em `.gitattributes` já passam pelo **Git LFS**. Não force o Git a versionar esses arquivos como texto.

O GitHub inclui uma **cota limitada de armazenamento e de largura de banda mensal** para o LFS. Confira os números atuais em [About Git Large File Storage](https://docs.github.com/en/repositories/working-with-files/managing-large-files/about-git-large-file-storage). Estourar a cota impede clone e pull para o time inteiro. Por isso: não suba packs desnecessários, não duplique texturas 8K “só para testar”, e prefira formatos e resoluções adequados à fatia atual.

### 7.3 Nunca commite segredos

- Não commite `.env`, chaves, tokens, nem `XAI_API_KEY`.
- O repositório traz só o [`.env.example`](../.env.example), **sem valor secreto**.
- A chave da API do Grok (xAI) é fornecida pelo autor do projeto e vive só no ambiente local (e, no futuro, num servidor controlado pelo projeto). Em build de jogador, a chave **não** viaja dentro do cliente. Veja [IA dos NPCs](design/ia-dos-npcs.md).
- Se uma chave vazar num commit, ela deve ser **revogada** no painel do provedor; apagar o arquivo no commit seguinte não basta.

### 7.4 Merges de `.uasset` e `.umap`

Arquivos do Unreal são **binários**: o Git **não consegue fazer merge** de duas alterações no mesmo asset. Se duas pessoas editarem o mesmo `.uasset` em branches diferentes, alguém perde trabalho.

- Combine quem toca em qual asset (issue ou Discord).
- Use **`git lfs lock`** no arquivo antes de editar, e `git lfs unlock` depois do push, quando o *file locking* estiver habilitado no repositório.
- Prefira vários assets menores a um “super mapa” que todo mundo precisa alterar no mesmo dia.

### 7.5 Não versionar lixo do Unreal nem do IDE

Não commite `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/`, `Build/`, `.vs/`, `.sln`, `.xcworkspace`. Se o Git sugerir, é sinal de que o `.gitignore` não pegou o caminho — avise no PR, não force o add.

### 7.6 Uma única versão do Unreal no time

Todos usam a mesma versão do UE, a que o `.uproject` declarar. Não “atualize o motor no seu PC” e commite o projeto numa versão nova sem acordo.

### 7.7 Temas sensíveis e conteúdo do 1brau

O jogo trata de crime, morte, o Umbral (plano astral inferior denso), falanges e tarefas pesadas. Isso existe para **educar** sobre causa e efeito, não para **glorificar** o mal, a violência ou a humilhação.

- Cenas escuras precisam de propósito pedagógico e de revisão narrativa/ética.
- Sem conteúdo sexual gráfico.
- Sem uso da imagem ou da identidade de **pessoas reais** (não modele, grave ou nomeie alguém de verdade sem autorização formal — e, no geral, não faça isso neste projeto).
- NPCs são ficção, ainda quando o cenário seja a São Paulo real.

### 7.8 Privacidade de dados de jogadores

Quando houver contas, multiplayer ou telemetria: colete o mínimo, explique o que é guardado, não commite dumps de jogadores, e não exponha dados pessoais em issues, logs ou clips de debug. O jogo é online por desenho: as pessoas se conectam e compartilham o mesmo mundo. As primeiras builds de desenvolvimento começam em modo local e um jogador, antes de entrar a rede (servidores dedicados / Epic Online Services); a regra de privacidade já vale para não criar um hábito ruim.

O código de jogabilidade deve nascer pronto para replicação: autoridade no servidor e o sistema de replicação do Unreal, mesmo enquanto o protótipo ainda roda localmente.

### 7.9 Custo e qualidade da IA dos NPCs

A API do Grok (xAI) tem custo por token e limite. Não chame o modelo a cada frame, nem a cada pedestre. Use fila, cache, fallback e teto de chamadas, como está em [IA dos NPCs](design/ia-dos-npcs.md). Meça no protótipo. Uma cena viva com poucas chamadas boas é melhor do que um mundo “inteligente” e uma fatura inviável.

---

## 8. Estrutura de pastas e convenções

Proposta para quando o projeto Unreal entrar no repositório (os nomes podem ser ajustados no primeiro commit do motor, mas os prefixos abaixo devem nascer já consistentes):

```text
Umbral/
  README.md
  BRIEFING.md
  CONTRIBUTING.md
  LICENSE
  .gitignore
  .gitattributes
  .env.example
  docs/                    # briefing, guias, design, ideias da comunidade
  Config/                  # .ini do projeto (quando existir)
  Source/                  # C++ do jogo
    Umbral/
      Public/
      Private/
  Content/
    Characters/
    Maps/
    Blueprints/
    Meshes/
    Materials/
    Textures/
    Animations/
    Audio/
    UI/
    VFX/
    Cinematics/
    Data/                  # Data Assets, Data Tables
    AI/                    # Behavior Trees, StateTrees, Blackboards
  Plugins/                 # só plugins redistribuíveis, com licença clara
```

Documentação permanece em `docs/`. Situações da comunidade permanecem em `docs/ideias/`.

### Prefixos de nomenclatura (Unreal)

Use PascalCase depois do prefixo. Evite espaços e acentos no nome do asset.

| Prefixo | Tipo |
| --- | --- |
| `BP_` | Blueprint de ator / gameplay |
| `WBP_` | Widget Blueprint (UI) |
| `SM_` | Static Mesh |
| `SK_` | Skeletal Mesh |
| `SKEL_` / `PHYS_` | Skeleton / Physics Asset |
| `T_` | Textura |
| `M_` | Material |
| `MI_` | Material Instance |
| `A_` / `AS_` | Animation / Anim Sequence |
| `ABP_` | Anim Blueprint |
| `BT_` | Behavior Tree |
| `BB_` | Blackboard |
| `ST_` | StateTree |
| `DT_` | Data Table |
| `DA_` | Data Asset |
| `E_` | Enum (ou sufixo claro no C++) |
| `BPI_` | Blueprint Interface |
| `P_` / `NS_` | Niagara |
| `SFX_` / `MUS_` / `CUE_` | Som, música, Sound Cue |
| `LS_` | Level Sequence |
| `LVL_` ou nome do mapa | Nível / `.umap` (ex.: `LVL_Liberdade_01`) |

No C++, siga as convenções da Epic: prefixo `A` para Actors, `U` para UObjects, `F` para structs, `I` para interfaces, `E` para enums, macros `UCLASS` / `UPROPERTY` / `UFUNCTION` corretas. Código em inglês nos identificadores; comentários podem ser em português ou inglês.

---

## 9. FAQ e solução de problemas

### O clone veio “leve” e os assets não abrem / arquivos de poucos bytes

O Git LFS não puxou o conteúdo. Confira:

```powershell
git lfs install
git lfs pull
git lfs ls-files
```

Se `git lfs ls-files` listar os arquivos mas o tamanho no disco for de um ponteiro, o `pull` falhou (rede, autenticação ou **cota de banda do LFS**). Não commite esses ponteiros “corrigindo” o asset por cima.

### O Visual Studio ou o Unreal reclamam de componentes faltando

Abra o Visual Studio Installer → *Modify* e marque os workloads da [seção 3.3](#33-visual-studio-c), inclusive o Windows SDK. Ao abrir o `.sln` pela primeira vez, se aparecer aviso de componentes faltando, aceite *Install*. Instale também os [pré-requisitos do motor](https://dev.epicgames.com/documentation/en-us/unreal-engine/hardware-and-software-specifications-for-unreal-engine) se você não usou o launcher.

### A primeira abertura do editor está demorando muito (shaders)

É esperado. O Unreal compila shaders e popular o Derived Data Cache. Deixe a máquina ligada, evite suspender o Windows no meio, e não apague o DDC a cada sessão. Se estiver em HD, o tempo dispara: use SSD. Feche outros programas pesados e garanta RAM livre.

### Acabou o espaço em disco no meio da instalação ou do editor

O motor, o DDC e o Visual Studio enchem o disco depressa. Libere espaço, mova o DDC para um SSD com folga (configuração do Unreal: *Editor Preferences* → *Derived Data Cache*), e não instale o UE na partição do sistema se ela for pequena. Sem espaço livre, o editor corrompe caches e as compilações falham de forma confusa.

### “Engine version mismatch” ao abrir o `.uproject`

Você não está na mesma versão do Unreal que o projeto. Instale a versão combinada; não deixe o editor “converter” o projeto numa versão nova para depois commitar isso sem acordo do time.

### Posso desenvolver tudo no Mac?

Pode escrever documentação, ideias e modelos no Blender. Para compilar e validar o jogo deste repositório, use Windows (ou um Windows remoto). A primeira plataforma é o Windows.

### Onde coloco a chave da xAI?

Só no `.env` local (não versionado) ou em variável de ambiente da sua máquina. Nunca no Git, nunca num print colado numa issue.

### Posso mandar um PR que “completa” os tipos 2 e 3 de karma?

Não. O autor ainda não os detalhou. O Briefing pede que isso não seja inventado no meio do caminho.

---

Dúvida que este guia não cubra: abra uma issue. Se a dúvida for de regra do jogo, o documento que manda é o [Briefing](../BRIEFING.md).

*1brau — Guia do desenvolvedor · Comunidade do projeto · 6 de dezembro de 2026*
