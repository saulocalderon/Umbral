🇧🇷 Português | 🇺🇸 [English](ABOUT.en.md)

# Sobre o 1brau

Quem criou o jogo, para que ele existe, quais são as ideias que não podem se perder, e como a comunidade pode deixá-lo muito bem feito.

<p align="center"><img src="marketing/img/arte-01-poster-o-jogo-da-sua-jornada.jpg" alt="Cartaz do 1brau: um jovem na avenida, o nascimento e o plano espiritual. Você não escolhe onde nasce. Mas escolhe quem se torna." width="80%"></p>

---

## Quem criou

**Saulo Ramos Calderon** é o autor do 1brau e criador do canal no YouTube [Espiritualidade com Simplicidade e Pé no Chão](https://www.youtube.com/@saulocalderon) (@saulocalderon). Em dezembro de 2026, o canal tem cerca de **325 mil inscritos**. Nele, Saulo fala de espiritualidade de um jeito simples e com o pé no chão.

Nasceu em Santos (SP) e vive em São Paulo.

Saulo já pensava neste jogo há bastante tempo. A ideia **ganhou corpo** durante uma live no canal — deixou de ser só um pensamento longo e passou a ser um projeto que a comunidade pode construir junto. A autoria da obra é dele; a construção é de quem quiser contribuir. Ser código aberto não tira essa autoria.

Canal: [https://www.youtube.com/@saulocalderon](https://www.youtube.com/@saulocalderon)

---

## Objetivos

O 1brau foi concebido como uma **ferramenta de educação espiritual para o mundo**, não como um produto para vender:

- Ser **100% gratuito**, de **código aberto** e **sem fins lucrativos**.
- Mostrar, na prática, a **lei de causa e efeito**: cada escolha gera uma consequência que não termina com a morte.
- Fazer isso **sem converter ninguém e sem impor uma religião**. O jogador conhece práticas e tradições por dentro, se quiser; o jogo não elege uma delas como superior.
- Preferir **sentir** as consequências a ouvir uma palestra. Um jogo em que a pessoa vive o dilema ensina mais do que um discurso em que ela só escuta.
- Ser construído em **comunidade**, com programadores, artistas, escritores e testers, no Brasil e no mundo. Aceitamos contribuições em português ou inglês.

---

## Ideias do game

O documento que manda é o **[Briefing](../BRIEFING.md)**, com as **11 regras fundamentais (imutáveis)**. Abaixo vai só um retrato, para quem chega por esta página.

O jogador vive **sucessivas encarnações**. Cada vida começa com um **nascimento aleatório**: gênero, condição material, lugar, família, saúde, a indução do DNA do pai e da mãe. Não há menu para escolher onde nascer. Na **primeira vida**, a pessoa não lembra de nada e ainda não vê o processo kármico; quanto mais vidas viver, mais acesso vai tendo.

O game é **ações e reações**. Tudo o que se faz reage de forma negativa ou positiva e induz para onde a pessoa vai, como vai, como fica a mente, e o que ela consegue fazer. A **maldade facilita de um lado** (dinheiro, atalho) e **cobra do outro** (karma, magnetismo, Umbral, pior nascimento). O caminho ético é mais difícil e é recompensado. O crime não é proibido: é registrado e devolvido.

Cada vida tem um **tempo**, proporcional ao lugar, à doença, à falha, a ataques e a essas condições. **Morrer não encerra o jogo**: o espírito segue para o plano compatível com a **frequência** em que vibrou. São oito planos: a dimensão física; as três dimensões astrais inferiores, que formam o **Umbral** (um plano astral inferior denso — cidade de iluminação e de poder de controle, com poucas ações, permanência em dias reais, falanges e, no extremo, exílio planetário); e as quatro dimensões astrais superiores (quarta a sétima). A sétima pede quase zero karma. Qualquer reação negativa baixa a frequência.

O que a pessoa desenvolve de verdade — virtudes, autocontrole, compreensão — fica no ***paracérebro*** (para-brain) e acompanha o espírito na vida seguinte, mesmo quando as condições materiais mudam por completo. A indução com que se nasce não muda naquela vida, mas não é mais forte do que a personalidade, quando a personalidade existe. Personalidade se adquire vivendo muito e começando a acertar.

Quem carrega karma negativo emite **magnetismo**. NPCs e outros jogadores sentem isso, e o mundo fica mais hostil. Os NPCs não devem ser só uma árvore mecânica de falas: a [IA dos NPCs](design/ia-dos-npcs.md), com a API do Grok (xAI), entra para diálogo, decisão e análise de personalidade, com cache e limite de custo.

O cenário do plano físico é a **São Paulo real**, com destaque para a **Liberdade** e um trecho da **Avenida Paulista** na primeira versão: uma vida completa, a escolha entre o ético e o crime, a morte e a passagem pelo Umbral. O ciclo longo de reencarnações e o exílio ficam para versões seguintes, mas as regras acima já valem desde o início.

Existem **três tipos de karma**. Até aqui está descrito o primeiro, o **karma normal** (o de nascimento). Os tipos 2 e 3 o autor ainda vai detalhar; não devem ser inventados no meio do caminho.

---

## Como deixar o 1brau muito bem feito

Um jogo com este alcance só fica bom se a qualidade for um hábito, não um retoque no fim. O plano abaixo é o jeito inteligente de construir: fatia pequena e completa, padrão alto, e crescimento em fases.

### 1. Fatia vertical primeiro

Não começamos pela cidade inteira. A primeira versão é uma fatia jogável e fechada: **Liberdade + um trecho da Paulista**, **uma vida** (nascimento sorteado, provocações, trabalho, tentação), **morte** e **passagem pelo Umbral**. Essa fatia tem de demonstrar a tese do jogo: as escolhas continuam depois da morte. Só então o mapa, o ciclo de reencarnações e os planos superiores ganham largura.

### 2. Marcos jogáveis, não só tarefas técnicas

Cada ciclo de trabalho termina em algo que se **joga**: nascer e andar na Liberdade; uma provocação com duas saídas reais; um crime que facilita e depois cobra; um desencarne que encaminha. Marcos assim deixam a audiência testar cedo e o time ver se a Regra 5 está sentida, não só descrita.

### 3. Bíblia de arte e quadro de referências

Antes de encher o `Content/` de assets soltos, o projeto precisa de uma **bíblia de direção de arte** e de um **quadro de referências**: paleta, escala das ruas, materiais da Liberdade e da Paulista, o tom visual do Umbral (denso, controlado, sem virar um espetáculo de horror). Arte nova segue essa bússola. Referências de São Paulo real ajudam; cópia de pessoa real não entra.

### 4. Uma versão do Unreal e um padrão de código

Todos usam a **mesma versão do Unreal Engine 5**, assim que ela for fixada. Convenções de nome (`BP_`, `SM_`, `T_`, `M_`…), estrutura de pastas e o [guia do desenvolvedor](GUIA-DO-DESENVOLVEDOR.md) valem para o time inteiro. Código C++ segue as convenções da Epic. Mixed versions e nomes soltos custam mais caro do que o tempo de combinar no começo.

### 5. Revisão e, quando possível, build automatizado

Pull requests passam por **revisão** (código, arte, licença, tom ético). Quando for viável, entra **CI**: compilação automática no Windows, checagens de LFS, testes que pudermos automatizar. Ninguém faz merge de uma alteração grande só porque ela “abre na minha máquina”.

### 6. Playtest com a audiência

A comunidade do canal e quem chegar pelo GitHub são **testers de verdade**, não só espectadores. Ciclos curtos: soltar uma fatia, colher o que foi sentido (não só o que quebrou), ajustar, soltar de novo. O teste que importa é: a pessoa entendeu a consequência da escolha sem uma palestra no meio da tela?

### 7. Orçamento de performance

A meta de desempenho da fatia jogável são notebooks no patamar de **RTX 3060 / RTX 3070**: taxa de frames estável, stutter sob controle, distância de visão e qualidade de Lumen/Nanite combinadas com esse alvo. Orçamentos de polígonos, texturas, luzes e NPCs visíveis se escrevem e se respeitam. Beleza que só roda numa workstations da Epic não serve a este projeto.

### 8. Acessibilidade e dois idiomas desde o primeiro dia

Interface, legendas e documentação nascem em **português do Brasil e inglês**. Acessibilidade entra cedo: tamanho de texto, contraste, legendas, remapeamento de controles, opções para quem se incomoda com efeitos intensos. Traduzir tudo no fim é mais caro e fica pior.

### 9. Revisão narrativa e ética

Cenas do Umbral, falanges e crime existem para **educar, não para glorificar**. Antes de uma cena escura ir para o jogo, alguém revisa propósito, tom e limite: sem conteúdo sexual gráfico, sem pessoas reais, sem transformar o mal em recompensa estética. O Briefing já pede isso; a produção precisa de um rito, não de um aviso esquecido.

### 10. IA dos NPCs com qualidade e custo sob controle

A IA existe para o NPC parecer gente, não para gastar a API a cada passo na calçada. Fila, cache, fallback e teto de chamadas, como no [documento de IA](design/ia-dos-npcs.md). Medimos tokens, latência e taxa de fallback no protótipo. Uma fala verdadeira e barata vale mais do que um mundo “inteligente” inviável.

### 11. Cultura de documentação

O que o time decide, o time escreve. Briefing, sistema kármico, este texto, o guia do desenvolvedor e as situações em `docs/ideias/` são parte do produto. Uma regra calibrada só no chat se perde. Documentação em português e inglês, puxando o que mudou no PR.

### 12. Crédito a quem constrói

Quem contribui aparece: história do Git, lista de créditos no jogo, menção nas versões. O projeto é de Saulo; o crédito de cada peça é de quem a fez. Isso não é um extra de marketing, é respeito.

### 13. Fases do caminho (roteiro inicial)

1. **Fundação** — documentação, regras, repositório, ferramentas, versão do Unreal combinada, primeiro `.uproject`.
2. **Fatia vertical** — Liberdade + trecho da Paulista, uma vida, morte, Umbral; arte guiada pela bíblia; NPCs com magnetismo incipiente.
3. **Prova da tese** — playtests com a audiência, calibração da compensação do mal, protótipo da IA com custo medido, acessibilidade e os dois idiomas na UI.
4. **Ampliação** — mais quarteirões, ciclo de reencarnações, planos superiores e, só quando o autor detalhar, os tipos 2 e 3 de karma; multiplayer com regra de magnetismo.
5. **Endurecer a qualidade** — CI estável, orçamentos de performance no alvo, créditos completos, polimento e ética revisados de ponta a ponta.

Nenhuma fase acima autoriza furar uma regra imutável para “ir mais rápido”.

---

Quer construir isso junto? Comece pelo [guia do desenvolvedor](GUIA-DO-DESENVOLVEDOR.md) e pelo [Briefing](../BRIEFING.md).

*1brau — Sobre o projeto · Saulo Ramos Calderon e comunidade · 6 de dezembro de 2026*
