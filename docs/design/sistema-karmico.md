🇧🇷 Português | 🇺🇸 [English](karma-system.en.md)

# Sistema kármico

Documento de design do sistema kármico do **1brau**. Reúne, em forma de especificação, o que eu, **Saulo Ramos Calderon**, expliquei sobre o karma, o nascimento, a personalidade, a frequência e os planos — e propõe variáveis e números iniciais para começarmos a implementar. Onde houver fórmula ou faixa numérica, está marcado como **proposta inicial, a calibrar**. O que eu ainda não defini não foi inventado.

- Autor: Saulo Ramos Calderon
- São Paulo, 6 de dezembro de 2026
- Versão: 1.0 (início do estudo)
- Ver também: [Briefing do 1brau](../../BRIEFING.md) (regras fundamentais) e [IA dos NPCs](ia-dos-npcs.md)

---

<p align="center"><img src="../marketing/img/arte-11-espirito-na-chuva.jpg" alt="Arte conceitual do 1brau: numa rua chuvosa à noite, um espírito de luz se aproxima de um homem sentado no chão." width="100%"></p>

---

## 1. Conceitos e definições

### 1.1 Os três tipos de karma

Existem **três tipos de karma**. Até aqui, descrevi apenas o primeiro: o **karma normal**. Os tipos 2 e 3 existem, mas ainda não foram detalhados por mim. Este documento **não inventa** os outros dois. Eles entram aqui quando eu os explicar. Ver a seção [Questões em aberto](#8-questões-em-aberto).

### 1.2 Karma normal

O **karma normal** é tudo com que você nasce no lugar em que nasceu:

- o gênero
- nascer pobre ou rico
- vírus e bactérias
- as reações físicas
- o DNA do pai e da mãe — a indução com que a criança chega ao mundo

É a condição de partida daquela vida, o contexto em que o espírito é colocado.

### 1.3 Nascimento, DNA e indução

Para uma pessoa nascer, duas pessoas têm de se aproximar. Elas se aproximam e o filho nasce — o mesmo processo. Só que ele nasce com uma **indução** do DNA dos dois.

O que é o DNA do pai e da mãe? É o que eles são, a mistura da **massa** de onde eles vieram: o que cada um fez nas vidas passadas. Misturando o meu com o seu, a gente cria um **contexto**. A criança não copia um dos dois: ela chega induzida por essa mistura.

Essa indução **não muda** no decorrer daquela vida. Ela é o dado de partida. Mas ela **não é mais forte do que a personalidade** — só é, se a pessoa ainda não tem personalidade.

### 1.4 Personalidade e paracérebro

A personalidade se adquire **vivendo muito e começando a acertar**. Não vem pronta no nascimento.

No jogo, o que a pessoa desenvolve de verdade — virtudes, autocontrole, compreensão — fica no **paracérebro** e acompanha o espírito na vida seguinte, mesmo quando as condições materiais mudam por completo. O paracérebro é o progresso interior que não se perde.

Independentemente da condição social, todo personagem nasce com limitações: começa sem certas habilidades sociais e emocionais (por exemplo, a paciência e a gentileza automática). Essas qualidades precisam ser conquistadas. Se o paracérebro já guarda virtudes de vidas anteriores, elas podem facilitar o acerto — mas, na primeira vida, o jogador não tem acesso consciente a isso (Regra 6 do [Briefing](../../BRIEFING.md)).

### 1.5 Ações, reações e questões energéticas kármicas

Tudo o que a pessoa faz na vida reage de forma negativa ou positiva. São as questões energéticas kármicas. Isso induz:

- para onde ela vai (o plano no desencarne, o lugar do próximo nascimento)
- como vai
- como está a mente dela depois
- as coisas que ela vai conseguir fazer

O caminho ético é mais difícil do que o crime. A maldade, por um lado, dá facilidades (riqueza, dinheiro, atalho); por outro, é compensatória: o custo kármico vem na outra ponta. Ver a Regra 5 do Briefing.

### 1.6 Magnetismo

Karma negativo emite um **magnetismo** pesado, de agressividade. NPCs e outros jogadores sentem essa indução e têm ações hostis desbloqueadas contra o personagem (hostilizar, agredir, roubar com mais facilidade). A violência praticada retorna como um ambiente mais hostil.

### 1.7 Frequência vibratória

A frequência é o nível vibratório em que a pessoa se coloca pelas ações. Qualquer reação negativa baixa a frequência. É a frequência, no desencarne, que encaminha o espírito para um dos oito planos.

### 1.8 Os oito planos

- A **dimensão física** (a vida na Terra).
- As **três dimensões astrais inferiores**, que formam o **Umbral**. Lugar de baixa frequência. As pessoas nesse lugar estão numa **cidade de iluminação e de poder de controle**. Você não tem muitas ações. A permanência é proporcional ao karma, em **dias reais**. Pode haver **falanges** (facções) e tarefas pesadas até se libertar. No extremo, **exílio planetário**: perde-se o direito de reencarnar na Terra, e o espírito é enviado a um planeta mais primitivo e difícil.
- As **quatro dimensões astrais superiores**: a **quarta**, a **quinta**, a **sexta** e a **sétima**. Mais liberdade quanto mais alto. Para chegar na sétima, é preciso quase zero karma — quase nenhum, não ter feito nada de errado.

### 1.9 Tempo de vida no plano físico

Cada vida tem um tempo, proporcional ao lugar em que se mora, a doenças, a falhas, a ataques e a essas condições (Regra 4 do Briefing). O desencarne chega; não se vive para sempre naquela encarnação.

### 1.10 Acesso progressivo ao processo

Na primeira vida, o jogador nasce e não lembra de nada. Não tem acesso ao processo (karma visível, memória de outras vidas, compreensão do paracérebro). Quanto mais vidas viver, mais acesso vai tendo. O sistema pode registrar tudo desde a primeira vida; o que muda é o que o jogador percebe e pode usar.

---

## 2. Variáveis propostas

Tudo nesta seção é **proposta inicial, a calibrar**. Os nomes e as faixas servem para o time ter um ponto de partida comum. Nenhum número abaixo é regra imutável; as regras imutáveis estão no Briefing.

### 2.1 Saldo kármico — `K`

Representa o peso que o espírito carrega, resultado das ações desta vida e do que veio das anteriores.

- Faixa proposta: `K` é um número real, tipicamente entre **-100** e **+100** numa vida comum, podendo ultrapassar em casos extremos.
- `K < 0` pesa para baixo (magnetismo, Umbral, pior nascimento).
- `K` próximo de **0** (e sem histórico grave) é a condição para a sétima dimensão.
- `K` abaixo de um limiar extremo `K_exilio` (proposta: **-80**, a calibrar) inicia a avaliação de exílio planetário, sobretudo se o mal se repetir vida após vida.

O saldo pode ser guardado também em dois acumuladores, `K_pos` e `K_neg`, para análise e para os tipos de karma que eu ainda for detalhar. Para encaminhamento e magnetismo, usa-se o saldo `K = K_pos - K_neg` (proposta inicial, a calibrar).

### 2.2 Frequência vibratória — `F`

- Faixa proposta: **0 a 100**.
- Valores baixos atraem o Umbral; valores altos, os planos superiores.
- Proposta de atualização a cada ação relevante:

```text
F ← clamp(F + ΔF, 0, 100)
```

em que `ΔF` é positivo em acertos éticos consistentes e negativo em reações negativas. **Qualquer reação negativa baixa a frequência.** A magnitude de `ΔF` é proposta inicial, a calibrar (ver seção 4).

### 2.3 Indução de nascimento — `I`

A indução é o contexto com que a pessoa nasce, gerado a partir do DNA (a “massa”) dos dois genitores e do karma anterior do espírito que encarna.

- `I` é um perfil, não um único número. Proposta inicial, a calibrar, de componentes:
  - `I.genero` — condição de gênero do nascimento
  - `I.condicao_material` — pobre ou rico, e o grau
  - `I.lugar` — bairro, contexto familiar, ambiente
  - `I.saude` — predisposições (vírus, bactérias, reações físicas, falhas)
  - `I.traco` — tendências herdadas da mistura das massas dos pais
- **`I` não muda** durante aquela vida.
- `I` influencia o ponto de partida (recursos, saúde, tempo de vida base, facilidades e dificuldades), mas **não manda mais do que a personalidade** quando a personalidade existe.

### 2.4 Personalidade / nível do paracérebro — `P`

- Faixa proposta: **0 a 100**.
- `P` baixo: a indução pesa mais nas reações automáticas; a pessoa ainda não “tem personalidade” no sentido que eu descrevi.
- `P` alto: o que foi conquistado vivendo e acertando consegue se sobrepor à indução.
- `P` é alimentado pelo paracérebro (virtudes, autocontrole, compreensão) e cresce ao longo de muitas vidas, não de um único acerto.
- Proposta de comparação (proposta inicial, a calibrar): se `P` for menor que um limiar `P_min` (por exemplo **20**), a indução `I` conduz as reações padrão; acima disso, `P` passa a poder contradizer `I`.

### 2.5 Magnetismo — `M`

- Faixa proposta: **0 a 100**, em que 0 é neutro e 100 é o magnetismo mais pesado.
- Proposta inicial, a calibrar:

```text
M ← clamp(-min(K, 0) * α_M, 0, 100)
```

com `α_M = 1` como ponto de partida (ou seja, `M` acompanha o módulo do karma negativo, limitado a 100). `M` alto destrava ações hostis em NPCs e em outros jogadores contra o personagem. Ver [IA dos NPCs](ia-dos-npcs.md).

### 2.6 Tempo de vida — `T`

Tempo restante da encarnação no plano físico, em tempo de jogo (e, se fizer sentido na calibração, com âncora em duração real da sessão).

Proposta inicial, a calibrar:

```text
T_base  ← f_lugar(I.lugar, I.condicao_material)
T       ← T_base
          - penalidade por doenças e falhas (I.saude e eventos)
          - penalidade por ataques sofridos
          - outras condições da vida
T       ← max(T, T_min)
```

`T_base`, as penalidades e `T_min` ficam para calibração. O princípio é o da Regra 4: o tempo é proporcional ao lugar, à doença, à falha, ao ataque e a essas condições.

### 2.7 Permanência no Umbral — `U`

Se o desencarne encaminha ao Umbral, a permanência é proporcional ao karma, em **dias reais**.

Proposta inicial, a calibrar:

```text
U_dias ← clamp(round(|min(K, 0)| * β_U), U_min, U_max)
```

Exemplo de partida, a calibrar: `β_U = 0,1` (um `K` de −50 ≈ 5 dias), `U_min = 1` dia, `U_max = 30` dias. Os “cinco ou seis dias” que citei no conceito cabem nessa faixa; não são ainda o valor fechado.

---

## 3. Geração do nascimento

O nascimento une três coisas: o espírito que vai encarnar, os dois genitores que se aproximam, e o sorteio do mundo — sempre aleatório, nunca escolhido pelo jogador (Regra 1).

### 3.1 O espírito

Traz de antes, quando não é a primeira encarnação:

- o saldo kármico `K` (e o histórico que importa para exílio)
- o paracérebro / personalidade `P`
- o acesso já conquistado ao processo (memória e compreensão)

Na **primeira vida**, `K` parte de um valor neutro (proposta: **0**, a calibrar), `P` parte baixo (proposta: **0 a 10**, a calibrar), e o jogador **não lembra de nada** e **não tem acesso** ao processo.

### 3.2 Os genitores

Duas pessoas se aproximam (NPCs ou, no futuro, jogadores). Cada uma tem o próprio DNA: o que ela é, a mistura da massa de onde veio, o que fez nas vidas passadas. O jogo registra, para cada genitor, um perfil de “massa” (traços, karma vivido, condição).

### 3.3 A indução

Proposta inicial, a calibrar:

1. Sorteia-se o encontro dos genitores no mundo (ou se usa um encontro que de fato aconteceu).
2. Misturam-se as massas dos dois para formar o **contexto** `I.traco`.
3. O karma anterior do espírito **enviesa** o sorteio da condição material, do lugar e da saúde: karma negativo dificulta; karma trabalhado pode aliviar, sem transformar o nascimento numa recompensa automática e sem tirar a aleatoriedade.
4. Gênero, predisposições físicas, vírus e bactérias entram no sorteio, enviesados por `I` e por `K`, nunca escolhidos em um menu.
5. `I` é gravado e **fica fixo** até o próximo desencarne e reencarnação.
6. Aplicam-se as limitações iniciais (virtudes ainda não disponíveis, salvo o que o paracérebro já tiver desbloqueado e o acesso daquela vida permitir usar).

A condição social (pobre ou rico) é parte do karma normal, não um prêmio de interface. Nascer rico pode ser facilidade material e, ao mesmo tempo, outra espécie de prova; nascer pobre, outra. O enviesamento pelo karma anterior precisa ser sentido, não anunciado como punição de placar — sobretudo nas primeiras vidas, quando o jogador ainda não vê o processo.

---

## 4. Como as ações são pontuadas

Toda ação relevante gera uma reação energética kármica: movimento em `K`, em `F`, às vezes em `P`, e atualização de `M`.

### 4.1 Princípios da pontuação

- O crime e a maldade **facilitam** de um lado (dinheiro, riqueza, atalho) e **cobram** do outro (`K` cai, `F` cai, `M` sobe).
- O caminho ético é mais difícil e mais lento na facilidade material, e é recompensado em `K`, `F` e no paracérebro.
- Controlar-se diante de uma provocação aproxima de uma virtude; explodir ou desonestar afasta.
- Qualquer reação negativa baixa `F`.
- A pontuação deve ser sentida no mundo (oportunidade, hostilidade, mente, o que se consegue fazer), não só em uma barra — principalmente enquanto o jogador ainda tem pouco acesso ao processo.

### 4.2 Tabela de exemplo (proposta inicial, a calibrar)

| Tipo de ação | Exemplo | `ΔK` | `ΔF` | Efeito colateral |
| --- | --- | ---: | ---: | --- |
| Crime grave | matar | −15 a −25 | −12 a −20 | `M` sobe; facilidade imediata possível |
| Crime | roubar, agredir com maldade | −6 a −12 | −6 a −10 | ganho material possível; `M` sobe |
| Desonestidade, crueldade menor | trapacear, humilhar | −2 a −5 | −3 a −6 | — |
| Explosão diante de provocação | agressão no trânsito, resposta violenta | −1 a −3 | −2 a −5 | afasta virtude |
| Omissão grave quando podia ajudar | — | −1 a −4 | −1 a −3 | — |
| Trabalho honesto, estudo, constância | sustento lícito, dedicação | +1 a +3 | +1 a +2 | pouco ganho material imediato |
| Autocontrole diante de provocação | não revidar, manter o equilíbrio | +2 a +4 | +2 a +4 | aproxima virtude; alimenta `P` |
| Ato ético custoso | devolver, ajudar com prejuízo próprio | +4 a +8 | +3 a +6 | o bem é mais difícil e é recompensado |
| Prática espiritual honesta | meditação, convivência respeitosa numa tradição | +1 a +3 | +1 a +3 | não elege religião; equilibra o pensamento |

Os intervalos são **proposta inicial, a calibrar**. A primeira versão deve começar com um conjunto pequeno de ações (provocação, trabalho, crime, um gesto ético) e medir se o jogador sente a compensação da Regra 5.

### 4.3 Virtudes e `P`

Proposta inicial, a calibrar: cada acerto consistente soma progresso numa virtude; a virtude desbloqueia quando o acumulado atravessa um limiar e, em geral, depois de mais de uma vida. O desbloqueio fica no paracérebro. `P` sobe devagar, com a soma desses acertos ao longo do tempo — “vivendo muito e começando a acertar”.

---

## 5. Frequência, desencarne e o que cada plano oferece

No desencarne, o espírito é encaminhado segundo `F` (e o peso de `K`, sobretudo para o exílio e para a sétima). O jogador não escolhe o destino numa lista.

### 5.1 Mapeamento proposto (proposta inicial, a calibrar)

| Faixa de `F` | Plano | Condição extra |
| --- | --- | --- |
| 0–15 | Umbral, dimensão astral inferior 1 (a mais densa) | — |
| 16–30 | Umbral, dimensão astral inferior 2 | — |
| 31–45 | Umbral, dimensão astral inferior 3 | — |
| — | Exílio planetário | `K ≤ K_exilio` (proposta: −80) e reiteração do mal, a calibrar — pode sobrepor a faixa de `F` |
| 46–60 | Dimensão astral superior: 4ª | — |
| 61–75 | Dimensão astral superior: 5ª | — |
| 76–90 | Dimensão astral superior: 6ª | — |
| 91–100 | Dimensão astral superior: 7ª | além da faixa de `F`, **quase zero karma**: proposta `K ≥ K_setima` (por exemplo **−2**, a calibrar) e não ter um histórico recente de dano grave. Se `F` for alta mas `K` não atender, encaminha-se à 6ª |

A dimensão física é o plano da encarnação, não um destino pós-morte. As três faixas inferiores não têm nomes próprios neste documento: eu as tratei como as três dimensões astrais inferiores do Umbral. Nomes e diferenças finas entre elas ficam em aberto.

### 5.2 Jogabilidade por plano

**Dimensão física.** São Paulo. Viver: trabalho, estudo, relações, tentações, doença, ataque, o relógio de `T`. Ações plenas, dentro das travas da Regra 3. Aqui se forma o essencial de `K`, `F`, `M` e do paracérebro.

**Umbral (três dimensões astrais inferiores).** Cidade de iluminação e de poder de controle. Poucas ações: o jogo trava e controla mais. Permanência `U` em dias reais; o jogador não volta à Terra enquanto cumpre esse tempo. Falanges e tarefas pesadas podem ser o caminho de purgação, representadas com responsabilidade, sem glorificar o mal. Quanto mais densa a dimensão, mais controle e menos margem de ação (proposta inicial, a calibrar).

**Dimensões astrais superiores (4ª a 6ª).** Mais liberdade do que no Umbral, crescente à medida que se sobe. O que exatamente se faz em cada uma ainda será estudado; o princípio já está fixo: desencarnar melhor é ter mais campo de ação, não a mesma cidade de controle.

**7ª dimensão.** Quase zero karma. É o topo do que descrevi até aqui: quem chegou ali quase não carregou o que baixa a frequência. Qualquer reação negativa baixa `F` e pode tirar o espírito dessa condição. A jogabilidade específica permanece em estudo; não se inventa um “paraíso de recompensas” que quebre a Regra 5 nem a exigência de quase nenhum karma.

**Exílio planetário.** Fora da Terra. Recomeço em condições muito mais duras, para quem insiste no mal e atravessa o limite extremo. Detalhe do planeta fica em aberto.

Depois da permanência (ou da etapa no plano superior), vem a reencarnação: novo nascimento, com nova indução, enviesada pelo karma, e o paracérebro intacto. O acesso ao processo é o que aquela quantidade de vidas já tiver liberado.

---

## 6. Ciclo de vida e morte

```mermaid
flowchart TD
    A[Espírito com K, P e acesso ao processo] --> B[Duas pessoas se aproximam]
    B --> C[Nascimento aleatório: indução I fixa nesta vida]
    C --> D{Primeira vida?}
    D -->|Sim| E[Sem memória e sem acesso ao processo]
    D -->|Não| F[Acesso crescente: memória, karma, paracérebro]
    E --> G[Viver no plano físico: ações e reações]
    F --> G
    G --> H[Tempo de vida T: lugar, doença, falha, ataques]
    H --> I[Desencarne]
    I --> J{Frequência F e saldo K}
    J -->|F baixa| K1[Umbral: 3 dimensões astrais inferiores]
    J -->|F alta| L[Dimensões astrais superiores: 4ª a 7ª]
    J -->|K extremo reiterado| M[Exílio planetário]
    K1 --> N[Poucas ações, cidade de controle, permanência em dias reais, falanges]
    L --> O[Mais liberdade; 7ª exige quase zero karma]
    N --> P[Reencarnar]
    O --> P
    P --> A
```

Na vida física, em paralelo: facilidades materiais do atalho versus custo kármico; caminho ético mais difícil e recompensado; magnetismo `M` alterando o mundo e as pessoas à volta.

---

## 7. O que entra na primeira versão

Para a fatia inicial (Liberdade, trecho da Paulista, uma vida, passagem pelo Umbral), basta um recorte fiel às regras:

- nascimento aleatório com indução simplificada (condição material, lugar, limitações)
- pontuação das ações do recorte (provocação, trabalho, crime, gesto ético)
- magnetismo incipiente nos NPCs
- desencarne e encaminhamento ao Umbral ou a um plano superior simplificado
- permanência no Umbral em dias reais, com poucas ações
- ainda **sem** exigir os tipos 2 e 3 de karma, o ciclo longo de reencarnações, o exílio e a 7ª dimensão jogável — embora as regras que apontam para eles já estejam valendo no design

---

## 8. Questões em aberto

- **Quais são os tipos 2 e 3 de karma?** Eu disse que existem três tipos e, neste documento e no Briefing, só está descrito o primeiro: o karma normal, o de nascimento. Os outros dois não devem ser preenchidos por suposição. Quando eu os explicar, esta seção e as variáveis serão atualizadas.
- Como o tipo 2 e o tipo 3 se relacionam com `K`, `F`, a indução e o paracérebro.
- Calibração fechada das faixas de `F`, de `K_exilio`, de `U_dias` e de `T`.
- Nomes e diferenças de jogabilidade entre as três dimensões astrais inferiores, além do princípio já fixo (poucas ações, controle, permanência proporcional).
- Jogabilidade detalhada da 4ª, 5ª, 6ª e 7ª.
- Como as falanges e suas tarefas aparecem de forma educativa e responsável.
- Como o exílio planetário é jogado, e qual é o planeta.
- Virtudes além da paciência e da gentileza, e o ritmo de desbloqueio no paracérebro.
- A curva exata do acesso ao processo: o que se revela em cada vida seguinte.
- Multiplayer: como o magnetismo destrava ações entre jogadores, e o que o jogador faz no Umbral enquanto outros ainda estão encarnados.

---

*1brau — Sistema kármico · Saulo Ramos Calderon · v1.0 · 6 de dezembro de 2026*
