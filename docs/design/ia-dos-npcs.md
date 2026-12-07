🇧🇷 Português | 🇺🇸 [English](npc-ai.en.md)

# IA dos NPCs

Arquitetura para os personagens não-jogadores do **1brau** deixarem de ser só uma coisa mecânica. A inteligência artificial entra no controle dos NPCs e na análise das personalidades — diálogo, decisão e a forma como cada um reage ao magnetismo do jogador. Vamos usar a API do Grok, da xAI, com a chave que eu, **Saulo Ramos Calderon**, fornecer. Nenhuma chave entra no repositório.

- Autor: Saulo Ramos Calderon
- São Paulo, 6 de dezembro de 2026
- Versão: 1.0
- Ver também: [Briefing do 1brau](../../BRIEFING.md) e [Sistema kármico](sistema-karmico.md)

---

<p align="center"><img src="../marketing/img/arte-10-saida-do-predio.jpg" alt="Arte conceitual do 1brau: pessoas numa calçada da Avenida Paulista ao entardecer." width="100%"></p>

---

## 1. Propósito

O mundo do 1brau é a São Paulo real, e as pessoas nesse mundo precisam reagir como gente: lembrar do que o jogador fez, sentir o magnetismo que ele emite, mudar de opinião, ter virtudes e falhas. Se o NPC só repetir uma árvore de falas, a lição de causa e efeito esfria.

Ao mesmo tempo, o jogo não pode parar a cada frase esperando um servidor, nem gastar sem controle. Por isso a IA é **híbrida**: o Unreal resolve o instante a instante; o modelo resolve fala, decisão e análise de personalidade, em chamado assíncrono, com cache e limite de uso.

As situações, os diálogos e as reações escritas pela comunidade em [`docs/ideias/`](../ideias/MODELO.md) alimentam esse sistema. Não substituem o modelo: dão a ele o tom do 1brau e exemplos do que é uma boa reação neste jogo.

---

## 2. Perfil de personalidade do NPC

Cada NPC persistente (e, no recorte da primeira versão, pelo menos os que cruzam o jogador de forma relevante) carrega um perfil gravado no jogo — não só no texto enviado à API.

| Campo | O que representa |
| --- | --- |
| Identidade | Nome, idade aparente, papel no mundo (comerciante na Liberdade, office-boy na Paulista, morador, etc.) |
| Traços | Temperamento estável: paciência, desconfiança, orgulho, generosidade, medo, humor… |
| Virtudes | O que aquele espírito já conquistou ou ainda não tem — o mesmo tipo de qualidade que o jogador trabalha no paracérebro |
| Karma | Um recorte do estado kármico do NPC (`K`, `F`, e o que for necessário para a cena), para ele também ser alguém no ciclo, não um figurante oco |
| Indução e condição | De onde veio, condição material, eventuais limitações — alinhado ao [sistema kármico](sistema-karmico.md), em versão simplificada |
| Memória com o jogador | Resumo das interações: o que o jogador fez a ele ou na frente dele, se ajudou, se roubou, se agrediu, se pediu desculpas, a última impressão |
| Opinião / relação | Um valor simples (proposta inicial, a calibrar: −100 a +100) e um texto curto (“não confio”, “devo um favor”, “tenho medo”) |
| Sensibilidade ao magnetismo | Quão aberto aquele NPC está a ser induzido pelo `M` do jogador |

NPCs de fundo (pedestres de passagem) podem ter um perfil reduzido ou um arquétipo reutilizável, para não explodir custo e memória. Os de cena — quem provoca, quem emprega, quem sofre a ação do jogador — merecem perfil completo e memória.

A memória deve ser resumida, não um transcrito infinito: um compacto das últimas interações e dos fatos que mudaram a opinião. Isso cabe no contexto da API e permanece jogável offline no Unreal, mesmo quando o modelo não for chamado.

---

## 3. Reação ao magnetismo do jogador

Quem carrega karma negativo emite magnetismo pesado. O NPC sente essa indução e pode ter ações hostis **desbloqueadas**: hostilizar, recusar, agredir, roubar com mais facilidade (Regra 9 do [Briefing](../../BRIEFING.md)).

Isso não é só um modificador escondido no prompt. Proposta de camadas:

1. **Regra de jogo (determinística).** O valor `M` do jogador, comparado à sensibilidade do NPC e à opinião já formada, libera ou bloqueia categorias de ação (por exemplo: “pode recusar atendimento”, “pode xingar”, “pode iniciar briga”). Isso vale mesmo se a API falhar. As travas da Regra 3 continuam valendo: o magnetismo não autoriza abuso que o jogo tenha bloqueado de propósito.
2. **Interpretação pelo modelo.** Quando houver chamado à IA, o prompt inclui `M`, o que está desbloqueado e a memória. O modelo escolhe *como* o NPC reage dentro do que já está liberado — o tom da fala, se hesita, se exagera, se se contém por virtude própria.
3. **Compensação.** Um NPC com virtudes altas ou opinião muito positiva pode resistir em parte ao magnetismo. Um NPC com karma pesado e pouca personalidade cede mais. A indução do jogador não apaga a personalidade do outro; ela pesa mais quando o outro ainda não tem com o que se sobrepor.

O jogador, sobretudo nas primeiras vidas, pode não ver uma barra de magnetismo. Ele deve sentir o mundo mudar: portas que se fecham, olhares, provocações. A IA existe para esse sentimento não ser genérico.

---

## 4. Arquitetura híbrida

```mermaid
flowchart LR
    subgraph Unreal["Unreal Engine 5"]
        ST[StateTree / Behavior Tree]
        MOV[Movimento, locomoção, percepção]
        EV[Eventos: fala, provocação, crime, ajuda]
        CACHE[Cache local de respostas]
        PERF[Perfil e memória do NPC]
    end
    subgraph Servico["Serviço local / plugin"]
        FILA[Fila assíncrona e rate limit]
        MONT[Montagem do prompt e do JSON]
    end
    API["API Grok — xAI"]
    ST --> MOV
    EV --> FILA
    PERF --> MONT
    CACHE --> ST
    FILA --> MONT
    MONT --> API
    API --> CACHE
    CACHE --> ST
```

### 4.1 O que o Unreal faz sozinho

O instante a instante — andar, parar no semáforo, desviar, entrar em alerta, fugir, iniciar ou encerrar combate de curto prazo, animação — fica a cargo de **Behavior Tree** e/ou **StateTree**, com o ecossistema normal de IA do Unreal (percepção, navmesh, Smart Objects, se for o caso).

Essas árvores também definem **quando** vale a pena chamar o modelo: o jogador falou com o NPC, cometeu um ato visível, o magnetismo atravessou um limiar, uma situação da comunidade foi disparada. Não se chama a API a cada frame, nem a cada passo na calçada.

Se a API atrasar ou falhar, o StateTree usa uma fala ou ação reserva (do cache, do banco de situações, ou de um fallback curto). O NPC nunca fica congelado esperando rede.

### 4.2 O que o modelo faz

O Grok entra para:

- gerar a **fala** (tom, vocabulário, o que se diz e o que se cala)
- escolher a **emoção** visível
- escolher a **ação** de mais alto nível, dentro do que o jogo já liberou (“recusar”, “ajudar”, “chamar alguém”, “provocar”, “se afastar”)
- registrar **mudança de opinião** e um recorte novo da memória
- **analisar a personalidade** em momentos de calma (fora da conversa urgente): um resumo do que aquele NPC “entendeu” do jogador, para a próxima cena

Essas saídas voltam em JSON (ver seção 5) e o Unreal as aplica: monta a fala na UI ou em áudio, dispara o ramo correspondente da StateTree, atualiza o perfil.

### 4.3 Chamada assíncrona, cache e limites

- A chamada sai de uma **fila**, em thread ou processo fora do game thread.
- **Cache:** a mesma situação, com o mesmo recorte de perfil e o mesmo `M` em uma faixa, pode reutilizar uma resposta recente. Situações da comunidade com falas já escritas têm prioridade de cache: o modelo só é chamado quando a cena precisa de variação ou de memória específica com aquele jogador.
- **Rate limit:** um teto de chamadas por minuto, por sessão e, se possível, por NPC. NPCs de fundo quase não chamam; NPCs de cena têm orçamento maior.
- **Deduplicação:** vários NPCs testemunhando o mesmo evento não disparam N chamadas iguais; uma análise do evento pode ser compartilhada, e só a fala individual, se necessária, se ramifica.
- **Fallbacks:** timeout curto; se estourar, usa cache ou texto do banco de ideias; registra para telemetria de custo e falha.

O objetivo é o jogo ter vida sem ficar refém da rede, e o custo permanecer consciente (seção 7).

---

## 5. Protótipo

O primeiro passo não é plugar a API no meio do mundo aberto inteiro. É um serviço local (ou um plugin do Unreal) que recebe **o estado do NPC + o evento** e devolve JSON com `fala`, `emocao`, `acao` e `mudanca_de_opiniao`.

### 5.1 Escopo do protótipo

1. Um endpoint local (por exemplo, um pequeno serviço HTTP na máquina de desenvolvimento) que lê `XAI_API_KEY` do ambiente, nunca de um arquivo commitado.
2. Um contrato fixo de entrada e saída (abaixo).
3. Uma cena mínima no Unreal: um NPC, o jogador, duas ou três situações (uma provocação, uma ajuda, um magnetismo alto).
4. StateTree com ramos “esperando resposta”, “aplicando JSON”, “fallback”.
5. Um cache em memória e um limite tosco de chamadas por minuto.
6. Duas ou três situações tiradas do modelo em `docs/ideias/`, usadas como exemplo no prompt e como fallback.

Se o serviço responder bem, aí se integra como plugin ou subsistema (por exemplo, um componente no NPC que publica o evento e escuta o resultado).

### 5.2 Chave e configuração

A chave é minha, e entra só no ambiente local (e, no futuro, no servidor que a gente controlar). Variável obrigatória:

```text
XAI_API_KEY
```

O repositório traz um [`.env.example`](../../.env.example) com os nomes das variáveis, **sem valor secreto**. Arquivos `.env` estão no `.gitignore` e **não devem ser commitados**.

### 5.3 Endpoint e modelos da xAI

Documentação oficial consultada em 6 de dezembro de 2026:

- Visão geral e início rápido: [https://docs.x.ai/docs/overview](https://docs.x.ai/docs/overview)
- Modelos e preços oficiais: [https://docs.x.ai/docs/models](https://docs.x.ai/docs/models)
- Saídas estruturadas (JSON Schema): [https://docs.x.ai/developers/model-capabilities/text/structured-outputs](https://docs.x.ai/developers/model-capabilities/text/structured-outputs)
- Chat Completions, compatível com OpenAI, hoje marcada como legado: [https://docs.x.ai/developers/model-capabilities/legacy/chat-completions](https://docs.x.ai/developers/model-capabilities/legacy/chat-completions)

**Base URL compatível com a API da OpenAI:** `https://api.x.ai/v1`

Autenticação: cabeçalho `Authorization: Bearer $XAI_API_KEY`.

A documentação oficial indica que integrações novas devem preferir a **Responses API**:

```text
POST https://api.x.ai/v1/responses
```

A **Chat Completions** continua existindo no mesmo host (`POST https://api.x.ai/v1/chat/completions`) e é o caminho “drop-in” para clientes OpenAI apontando `base_url="https://api.x.ai/v1"`. A própria documentação a trata como predecessora e recomenda migrar para Responses. No protótipo, o caminho preferido é Responses com saída estruturada (`text.format` em JSON Schema), que é o modo pelo qual a API garante um objeto no formato que o Unreal espera. Se, na integração, um cliente ou plugin só falar Chat Completions, usa-se esse endpoint legado de forma explícita, com o mesmo esquema no `response_format`, cientes de que não é o caminho recomendado pela xAI para coisa nova.

**Modelos atuais** citados na documentação de modelos (conferir sempre a página oficial, porque a lista muda):

- `grok-4.7` — modelo principal indicado pela xAI para texto e raciocínio no momento desta escrita
- também documentados: `grok-4.6`, `grok-4.5`, `grok-4.3`, entre outros

Proposta inicial, a calibrar na prática: usar `grok-4.7` na análise de personalidade e em cenas-chave; medir no protótipo se um modelo mais barato da mesma família (quando a documentação oficial mostrar preço menor para a mesma tarefa) serve para falas curtas e frequentes. O nome do modelo fica em variável de ambiente (ver `.env.example`), não hardcoded espalhado no código.

Exemplo mínimo no espírito da documentação oficial (Responses API):

```python
import os
from openai import OpenAI

client = OpenAI(
    api_key=os.environ["XAI_API_KEY"],
    base_url="https://api.x.ai/v1",
)

# O schema completo vai em text.format; ver seção 5.5.
response = client.responses.create(
    model=os.getenv("XAI_MODEL", "grok-4.7"),
    input=[{"role": "system", "content": "..."},
           {"role": "user", "content": "..."}],
)
```

### 5.4 Esquema de entrada (estado + evento)

```json
{
  "npc": {
    "id": "npc_liberdade_01",
    "nome": "Dona Aparecida",
    "papel": "comerciante na Liberdade",
    "tracos": ["desconfiada", "trabalhadora", "protetora da família"],
    "virtudes": ["constância"],
    "karma": { "K": -4, "F": 52 },
    "opiniao_do_jogador": -10,
    "resumo_da_relacao": "Já viu o jogador passar apressado; ainda não trocaram mais que um bom-dia.",
    "memoria_recente": [
      "O jogador parou na banca ontem e pagou certo."
    ],
    "sensibilidade_magnetismo": 60
  },
  "jogador": {
    "magnetismo_M": 35,
    "acoes_hostis_desbloqueadas": ["recusar_atendimento", "destratar_verbalmente"],
    "acesso_ao_processo": "primeira_vida",
    "ultimo_ato_visivel": "levantou a voz com um pedestre no mesmo quarteirão"
  },
  "evento": {
    "tipo": "conversa",
    "local": "Liberdade",
    "resumo": "O jogador se aproxima e pede um desconto agressivamente.",
    "fala_do_jogador": "Me dá um preço melhor, vai. Você pode.",
    "situacao_comunidade_id": null
  }
}
```

### 5.5 Esquema de saída

O serviço devolve exatamente estes campos, para o Unreal aplicar sem adivinhar texto livre:

```json
{
  "fala": "Desconto eu não dou assim no grito. Se quiser, espera a promoção, ou leva do jeito que está.",
  "emocao": "firmeza_desconfiada",
  "acao": "recusar_atendimento_especial",
  "mudanca_de_opiniao": {
    "houve": true,
    "resumo": "Ficou mais fechada: sentiu o tom agressivo e o magnetismo pesado.",
    "ajuste_de_relacionamento": -8
  }
}
```

JSON Schema correspondente, para `text.format` na Responses API (e para validar a resposta antes de o Unreal aplicar):

```json
{
  "type": "object",
  "additionalProperties": false,
  "required": ["fala", "emocao", "acao", "mudanca_de_opiniao"],
  "properties": {
    "fala": {
      "type": "string",
      "description": "Fala do NPC, em português do Brasil, natural, curta o bastante para o jogo (no máximo duas ou três frases)."
    },
    "emocao": {
      "type": "string",
      "description": "Emoção visível, em identificador curto em português ou snake_case, ex.: medo, raiva, firmeza_desconfiada, compaixao."
    },
    "acao": {
      "type": "string",
      "description": "Ação de alto nível que o Unreal sabe executar, dentro do que o evento liberou."
    },
    "mudanca_de_opiniao": {
      "type": "object",
      "additionalProperties": false,
      "required": ["houve", "resumo", "ajuste_de_relacionamento"],
      "properties": {
        "houve": { "type": "boolean" },
        "resumo": {
          "type": "string",
          "description": "Uma frase para gravar na memória do NPC."
        },
        "ajuste_de_relacionamento": {
          "type": "integer",
          "description": "Delta da opinião sobre o jogador; negativo piora a relação.",
          "minimum": -100,
          "maximum": 100
        }
      }
    }
  }
}
```

O Unreal só aceita `acao` que esteja numa lista permitida daquela cena. Se o modelo devolver algo fora da lista, o serviço descarta e usa o fallback. A `fala` passa por um filtro básico (tamanho, ausência de conteúdo que as travas do jogo proíbem) antes de aparecer na tela.

### 5.6 Exemplo de prompt

Sistema (resumo do tom; o texto final pode viver em arquivo de configuração, não precisa estar hardcoded):

```text
Você é a inteligência que interpreta um NPC do jogo 1brau, de Saulo Ramos Calderon.
O 1brau é uma ferramenta de educação espiritual: ações e reações, causa e efeito.
Responda somente com o JSON pedido, em português do Brasil.

Regras:
- Fale como aquela pessoa, no lugar e na condição dela, sem jargão de sistema.
- Não mencione barras de karma, “pontos”, “missão” ou o nome da API.
- Respeite as ações já desbloqueadas ou bloqueadas pelo jogo. Não invente violência ou abuso além do que o evento permite.
- O magnetismo do jogador pesa nas atitudes, mas a personalidade e as virtudes do NPC também pesam.
- Se houver uma situação da comunidade no contexto, use-a como referência de tom e de escolha, sem copiar palavra por palavra quando a memória com o jogador pedir outra reação.
- A fala é curta. A mudança de opinião só ocorre se o evento de fato mudou alguma coisa.
```

Usuário: o JSON de entrada da seção 5.4, mais, quando houver, um bloco “Situações de referência” com um ou dois textos vindos de `docs/ideias/`.

---

## 6. Como a comunidade alimenta o sistema

Quem não programa escreve situações, diálogos e reações no [modelo em `docs/ideias/`](../ideias/MODELO.md): o conflito, o local, as escolhas, as consequências kármicas, as falas.

Esse material entra em três camadas:

1. **Banco de cenas.** Uma situação revisada pode ser disparada no mundo (um evento do Unreal) com as escolhas e os efeitos de karma já descritos. Isso independe da API e já deixa o jogo jogável.
2. **Poucos exemplos no prompt (few-shot).** Quando o modelo for chamado numa cena parecida, o serviço anexa uma situação da pasta `docs/ideias/` como referência de tom — não como roteiro rígido.
3. **Fallback.** Se a API não responder, a fala e a ação previstas no modelo da comunidade são o que o NPC faz.

O fluxo de contribuição continua sendo issue ou pull request, como no guia do repositório. Situações ainda não revisadas não vão para o prompt de produção. A análise de personalidade que o modelo fizer depois de uma cena pode, no futuro, ser exportada de volta como rascunho para a comunidade comentar — isso é desejo, não compromisso da primeira versão.

---

## 7. Custo, latência e cuidado prático

Não invento aqui um orçamento mensal nem um tempo de resposta “garantido”. Preços e modelos mudam; a fonte é a página oficial [https://docs.x.ai/docs/models](https://docs.x.ai/docs/models).

Nessa página, em 6 de dezembro de 2026, a xAI publicava, entre outros, os seguintes preços por milhão de tokens (há faixa mais cara quando o prompt passa de 200k tokens; há também preço de entrada em cache). Exemplos da tabela oficial naquele dia: `grok-4.7` a US$ 2,00 de entrada e US$ 6,00 de saída na faixa abaixo de 200k, com entrada em cache a US$ 0,50; `grok-4.3` a US$ 1,25 de entrada e US$ 2,50 de saída na mesma faixa, com cache a US$ 0,20. Esses números servem só de referência do dia em que este documento foi escrito. Antes de qualquer decisão de custo, conferir a página.

Consequências de design, independentes do preço exato:

- Prompt curto e estável na parte de sistema favorece cache de entrada, quando a API o oferecer.
- JSON pequeno na saída reduz token de completion, que a tabela oficial cobra mais caro do que o de entrada.
- Poucas chamadas, bem escolhidas, valem mais do que um NPC “inteligente” a cada segundo.
- Medir no protótipo: tokens médios por chamada, chamadas por sessão de jogo, taxa de acerto do cache, taxa de fallback, e a latência real na máquina de desenvolvimento.
- A latência de uma chamada de rede a um modelo de linguagem varia com o modelo, a carga e a rede. Por isso a chamada é assíncrona e o NPC age com fallback se a resposta não chegar a tempo. Não se promete um número de milissegundos neste documento.
- Em build de jogador, a chave não viaja dentro do cliente aberto. O caminho seguro é um serviço nosso, com a chave no servidor, quando o jogo sair da máquina de desenvolvimento.

---

## 8. Questões em aberto

- Qual modelo oficial, depois da medição do protótipo, fica como padrão das falas frequentes e qual fica para a análise de personalidade.
- O orçamento aceitável de chamadas por sessão, quando tivermos números reais.
- Quantos NPCs com memória completa a primeira versão sustenta na Liberdade e no trecho da Paulista.
- Se a fala será só texto, ou se no futuro entra voz (a xAI documenta API de voz; isso é posterior, não entra no protótipo).
- Como o multiplayer compartilha a opinião de um NPC quando vários jogadores o cruzam — e como o magnetismo de um não reescreve a cena do outro sem regra.
- O rito de revisão das situações em `docs/ideias/` antes de elas entrarem no prompt.

---

*1brau — IA dos NPCs · Saulo Ramos Calderon · v1.0 · 6 de dezembro de 2026*
