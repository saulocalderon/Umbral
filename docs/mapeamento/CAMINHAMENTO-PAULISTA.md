🇧🇷 Português · [Mapeamento](README.md) · [Roadmap](../../ROADMAP.md)

# Caminhamento geral: Paulista inteira, descidas e corredor até Heliópolis

Referência de level design para o 1 Umbral.  
Data: 6 de dezembro de 2026 (America/Sao_Paulo).  
Fontes: OpenStreetMap (ODbL, extraído neste mesmo dia), Wikivoyage, roteiros culturais públicos, GeoSampa, páginas oficiais dos equipamentos.  
Este texto descreve o que existe e o caráter de cada trecho. Não é um convite a estereotipar ninguém, sobretudo nas comunidades.

Este caminhamento é o desenho do mundo que vamos imitar. Os arquivos citados (`paulista/buildings.geojson` etc.) são gerados com [`Tools/city/osm_baixar.py`](../../Tools/city/README.md) e não ficam no Git.

---

## 1. Alguém já fez São Paulo em 3D ou em jogo?

Sim, várias vezes — quase sempre como referência, quase nunca como coisa que a gente possa jogar no 1 Umbral.

### Dados e visualizações oficiais / abertas

- **GeoSampa** (Prefeitura de São Paulo): mapa oficial, camada 3D, ortofoto e um tour virtual da Paulista (lançado nos 130 anos da avenida, em 2021). Dá para baixar camadas (edificações, cultura, transporte). Uso: base e conferência. Crédito: PMSP / GeoSampa. Página do tour e do portal: [geosampa.prefeitura.sp.gov.br](https://geosampa.prefeitura.sp.gov.br/). Licença: dado público com atribuição; confirmar o texto vigente antes de republicar o recorte.
- **LiDAR oficial da cidade (M3DC), 2017**, no [AWS Open Data](https://registry.opendata.aws/pmsp-lidar/): nuvem de pontos excelente para relevo e volumes. Licença anunciada: **GPL-3.0**. Isso pode brigar com o código MIT e com a EULA do Unreal se a gente derivar malhas e embarcar no jogo. Por enquanto: **só consulta**, não importar para o projeto sem revisão jurídica.
- **Modelo “Avenida Paulista” de Philipp Urech / Topostudio no Sketchfab** ([link](https://sketchfab.com/3d-models/avenida-paulista-4aa34e22718b48b79530dcb96fd8af56)): 3,3 milhões de vértices, feito a partir desse LiDAR, mostra muito bem que a avenida está no espigão (entre ~785 e 810 m). Qualidade de relevo boa; não é um cenário andável de jogo. Como deriva do LiDAR GPL, tratar como referência.
- **GeoToon** ([github.com/marcelomiyake/geotoon](https://github.com/marcelomiyake/geotoon)): mapa 3D estilo ilustrado/cel-shading a partir de OSM / Overture, e abre em torno do MASP (Av. Paulista, 1578). Útil como ideia de “São Paulo desenhada”. Verificar a licença do repositório antes de reutilizar código ou arte.

### Modelos 3D avulsos

- **Sampa3D / @guiasampa no Sketchfab**, “Avenida Paulista SP” (~167 mil triângulos) e também Liberdade e 25 de Março. Há um Roblox ligado ao perfil (Metaverso Av. Paulista). Qualidade de guia turístico, não de jogo AAA. **Licença não está clara — só referência**, a menos que o autor liberte o arquivo.
- Vários modelos do **MASP** no Sketchfab (alguns “grátis para baixar”, um pago “royalty-free”). A licença de cada um precisa ser lida na página; a maioria **não** é CC0. Melhor o time modelar o MASP, que é o cartão-postal do jogo.
- **CGTrader / TurboSquid**: há um “São Paulo Downtown” genérico (GIS 2022, low-poly, pago, royalty-free no anúncio). Serve no máximo como massa de fundo; não substitui a Paulista feita com planta real. Conferir se a origem é OSM (aí vale ODbL).
- **Fab**: existe pelo menos um prédio avulso da “Grande Avenida” / Paulista. Licença Fab: pode entrar no jogo empacotado, **não** no GitHub público.

### Jogos, mods e mapas ilustrados

- **Microsoft Flight Simulator** — “São Paulo – Av. Paulista + Bairros próximos” (rodukao, ~1,2 GB, fotogrametria). Qualidade aérea boa, vista de cima. **Não pode** ser copiado para o Unreal (licença do addon +, em geral, origem em fotogrametria comercial).
- **Cities: Skylines** — asset “Avenida Paulista” (Ubira) e mapas de São Paulo no Workshop; há também recriações 1:1 de fãs (ex.: relatos no Reddit). Úteis para olhar o traçado. Mods da Paradox não se reutilizam no 1 Umbral.
- **GTA San Andreas / MTA** — projetos “GTA São Paulo” (Vice Modding e outros). Recriam a cidade em estilo GTA, mas usam propriedade da Rockstar e mods de terceiros. **Proibido** importar. Só inspiração de “como a cidade vira jogo”.
- **Roblox** — experiências “São Paulo, Avenida Paulista” e o Metaverso Av. Paulista. Referência informal, assets presos à plataforma.
- **Tiny SP** ([tinysp.vercel.app](https://tinysp.vercel.app/)): São Paulo em pixel art, inclusive a Paulista. Boa referência de síntese visual (o que é “ícone” o suficiente para caber num desenho). Conferir licença antes de copiar arte.
- Mapas ilustrados e roteiros de turismo (Wikivoyage “São Paulo/Paulista”, São Paulo Secreto, guias da FIESP etc.): ótimos para listar os pontos, não são modelos 3D.

**Conclusão:** ninguém entregou uma Paulista andável, aberta e licenciada no nível que o 1 Umbral precisa. O que existe de mais aproveitável é o **próprio mapa oficial + OSM com alturas**. Os fotorealismos prontos (Google, MSFS, Sketchfab pago) ficam como recorte de estudo.

---

## 2. Como está organizada a avenida

A Avenida Paulista tem cerca de **2,8 km**, no **Espigão da Paulista**, uma crista alta da cidade. Foi aberta em 1891 e virou o cartão-postal em que escritório, museu, protesto, culto, shopping e domingo a pé se misturam. A numeração é baixa na **Praça Oswaldo Cruz** (Paraíso, sudeste) e alta na **Consolação** (noroeste). De um lado, descendo para os Jardins, corre a **Alameda Santos**, mais residencial e arborizada. Do outro, a **Bela Vista / Bixiga** cai em ruas íngremes, lotes curtos, sobrados e teatro.

A Linha 2–Verde do metrô acompanha a avenida: **Consolação** (com ligação à estação Paulista da Linha 4–Amarela), **Trianon-Masp** e **Brigadeiro**. Logo depois da ponta do Paraíso estão **Paraíso** (Linhas 1 e 2) e, mais adiante no corredor, **Vergueiro**, **Ana Rosa** e **Vila Mariana**.

No OSM do recorte da Paulista (11.695 prédios): a maior parte das laterais tem 1 ou 2 pavimentos (mediana de altura 7,5 m), e no eixo da avenida se concentram as torres (932 volumes com 50 m ou mais). É exatamente esse contraste que o jogo precisa acertar: cânion de vidro no meio, cidade baixa e irregular nas descidas.

---

## 3. Caminhamento da Paulista: da Praça Oswaldo Cruz à Consolação

Sentido sudeste → noroeste, como quem chega do Paraíso e atravessa a avenida inteira. Distância a pé, sem parar: cerca de uma hora. No jogo, esse é o eixão do tutorial de mundo.

### 3.1 Ponta do Paraíso — Praça Oswaldo Cruz, Casa das Rosas, Japan House, SESC, Itaú Cultural

A praça é a “porta” da avenida: um largo triangular, árvores, boca de metrô perto, hospital na vizinhança (**Hospital Alemão Oswaldo Cruz**, Rua João Julião) e o **Shopping Pátio Paulista** (Rua 13 de Maio, 1947), logo abaixo, com o relógio na entrada. O caráter é de chegada: táxi, ponto de ônibus, gente descendo do metrô Paraíso, comércio de borda.

Aqui sobrevivem os restos da Paulista das mansões:

- **Casa das Rosas** (Av. Paulista, 37) — palacete de 1935, jardim de roseiras, espaço de poesia Haroldo de Campos. Baixo, telhado, grade, contraste total com as torres. No OSM a altura está com ~9 m. De dia é silêncio de jardim; de noite o jardim pode permanecer aberto mais que o museu. É um dos poucos “pulmões de século XX” no chão da avenida e merece modelo próprio.
- **Japan House São Paulo** (Av. Paulista, 52; há roteiros com o número 452, que parece erro) — casa de cultura contemporânea japonesa, arquitetura limpa (Kengo Kuma). Três andares, vitrine, café. Volume recente, boa iluminação noturna.
- **Itaú Cultural** (Av. Paulista, 149) — centro cultural grande, exposições, ~59 m no OSM. Fachada institucional, fluxo de estudantes e filas de exposição.
- **SESC Avenida Paulista** (Av. Paulista, 119) — 17 andares, ~59 m, teatro, biblioteca, comedoria, mirante no alto. Inaugurado em 2018, é um dos volumes novos mais vivos da ponta. De dia, família e curso; no fim da tarde, gente subindo para a vista.
- Ao lado, a **Escola Estadual Rodrigues Alves** (nº 227, 1909, amarela, neoclássica) e o **Hospital Santa Catarina** (nº 200, 1906, relevos na fachada) — dois “respiros” baixos e antigos no começo da avenida.

Mobiliário típico já neste trecho (e em toda a Paulista): calçada larga, canaleta de ônibus, banca de jornal, bicicletário, entrada de estacionamento, segurança privada na porta, ciclovia/ciclofaixa (ainda mais no domingo). Chão: placa de concreto, trechos de pedra, árvores irregulares.

### 3.2 Do Top Center à Gazeta e ao Shopping Cidade São Paulo

Subindo a numeração:

- **Top Center** (nº 854) — shopping e escritórios, presença japonesa histórica (consulado e Fundação Japão já usaram o prédio). Food court de almoço.
- **Edifício Gazeta / Fundação Cásper Líbero** (nº 900) — rádio, TV, faculdade, **Reserva Cultural** (cinema de repertório, livraria, café, “quase escondido” na base). A **Torre Cásper Líbero** (Torre da Gazeta) tem ~103 m no OSM e, à noite, é um dos sinais luminosos da avenida. Ano-novo e transmissões puxam multidão para esta altura da pista.
- **Shopping Cidade São Paulo** (nº 1230) — shopping mais novo do eixo, ~160 lojas, acesso também pela Pamplona. Fluxo de escritório + turismo.

Prédios: torres comerciais dos anos 1970–2000, térreo de banco, farmácia e loja de shopping, pouco residencial na frente do quarteirão. De dia o passeio é apertado de terno e uniforme; à noite este meio da avenida esvazia mais que as pontas culturais, exceto cinema e a luz da torre.

### 3.3 FIESP, Brigadeiro, Sírio-Libanês

- **Centro Cultural FIESP / SESI** (Av. Paulista, 1313), o edifício de fachada triangular com **tela de LED** — a “marquise digital”, galeria a céu aberto, teatro. De noite este é um dos pontos mais fotogênicos da cidade. Cuidado: no OSM a altura do volume principal veio baixa (~12 m); no jogo a fachada precisa ser modelada de propósito.
- Cruza a **Avenida Brigadeiro Luís Antônio**. Estação **Brigadeiro**. Para um lado, a Brigadeiro desce para o **Bixiga** (ver § 4). Para o outro, segue rumo ao Paraíso / 9 de Julho. O cruzamento é largo, barulhento, com canal de ônibus e pedestre apressado.
- Nas internas, o **Hospital Sírio-Libanês** (Rua Dona Adma Jafet / Peixoto Gomide) — complexo hospitalar grande, fluxo de táxi 24 h, arquitetura de saúde, é um “bairro dentro do bairro”.

### 3.4 O coração: MASP e Parque Trianon

Este é o centro simbólico do mapa.

- **MASP – Museu de Arte de São Paulo** (endereço usual Av. Paulista, 1578; no OSM o edifício aparece como “Edifício Pietro Maria Bardi”, nº 1500, ~70 m, 12 andares). Projeto de Lina Bo Bardi: o vão livre vermelho, a caixa de vidro suspensa, o belvedere. Embaixo: feira de antiguidades aos domingos (desde 1979), encontro, manifesto, foto. Nenhuma outra peça do jogo comunica “você está em São Paulo” com tanta força. Tem de ser feita à mão, com o vão atravessável.
- Do outro lado, o **Parque Tenente Siqueira Campos (Parque Trianon)** (Av. Paulista, ~1500/1515) — mata atlântica remanescente, jardim inglês, Burle Marx, esculturas (Brecheret e outras). Aberto de manhã cedo ao fim da tarde. É o único grande verde colado na pista: sombra, umidade, canto de passarinho no meio do barulho. Estação **Trianon-Masp**.
- Junto ao vão e ao parque há praças menores com nomes de artistas (no OSM: Antônio Benetazzo, Flávio de Resende Carvalho, etc.) — bom lugar para banca, estátua e NPC de rua.

Dia útil: turismo + escritório. Terça (entrada gratuita típica do museu) e domingo (Paulista Aberta + feira): este quarteirão vira praça pública. Noite: o vão fica como palco, o parque fecha, a calçada continua com gente no ponto do metrô.

### 3.5 Méqui 1000, Parque Mário Covas, Conjunto Nacional, IMS

- **Parque Prefeito Mário Covas** (Av. Paulista, 1853) — parque pequeno, wi-fi, posto de informação de turismo. Respiro antes da ponta da Consolação.
- **Casa das Uvaias / Méqui 1000** (Av. Paulista, 1811) — mansão antiga de família síria, depois banco, hoje McDonald’s chamativo. Um dos trocadilhos visuais da avenida (o casarão virando marca). Vale um modelo reconhecível.
- **Residência do Coronel Joaquim Franco de Mello** (Av. Paulista, 1919) — uma das últimas casas da “Paulista dos barões”, ainda na família. Baixa, recuada, muro. Outro contraste obrigatório.
- **Shopping Center 3** (Av. Paulista, 2064 / esquina com Augusta) — o maior food court da avenida no horário de almoço; no domingo, feira de artesanato (“Como Assim?”).
- **Conjunto Nacional** (Av. Paulista, 2073) — 1953, David Libeskind, marco da virada da avenida para o comércio e o escritório. Relógio digital famoso, lojas, cinema (Cine Marquise), 25 andares no OSM. Ponto de encontro clássico (“te vejo no Conjunto Nacional”).
- **Instituto Moreira Salles – IMS Paulista** (Av. Paulista, 2424) — volume contemporâneo (2017), ~45 m, fotografia, biblioteca, terraço com vista, entrada franca. Junto com o SESC, é o “Paulista recente”.
- Perto da ponta, a **Paróquia São Luís Gonzaga** (Av. Paulista, 2378, 1932, jeito greco-romano) — outra peça baixa e antiga no meio das torres.

### 3.6 Ponta da Consolação — Praça do Ciclista, metrô, Passagem Literária

A avenida encontra a **Rua da Consolação** e a **Praça Marechal Cordeiro de Farias**. Aqui está a **Praça do Ciclista**, ponto da Bicicletada (última sexta do mês). A **Passagem Literária da Consolação** (sebos da Via Libris) é um corredor de livros colado no cruzamento. Estações **Consolação** (Linha 2) e, a uns dois minutos, **Paulista** (Linha 4), ligadas por túnel. O **Cine Belas Artes** (Rua da Consolação, 2423) ancora a vida de cinema de repertório.

Caráter: boca de metro lotada o dia inteiro, sebo, igreja e prédio comercial, gente descendo a Consolação para o Centro ou subindo para o Mackenzie / Higienópolis. No Natal, roteiros descrevem um portão decorado nesta entrada da avenida. É um bom “hub” de missão e de spawn de classe mista.

### 3.7 Dia, noite, domingo e datas

- **Dia útil:** eixo de trabalho. Calçada cheia, ônibus, banco, almoço rápido, segurança na porta. Barulho de avenida de quatro pistas.
- **Fim de tarde / noite:** escritório vai embora; ficam SESC, IMS, MASP, FIESP (LED), Gazeta, cinemas, bares da Augusta. Trechos “só de torre” ficam mais vazios e mais duros.
- **Domingo e feriado, 10h–18h:** **Paulista Aberta** — sem carro, bicicleta, patins, barraquinha, música, evangelho, política, família. A pista vira parque linear. A feira embaixo do MASP é obrigatória no jogo, nem que seja numa cena.
- **Ano inteiro:** manifestações (a avenida é palco político nacional), Parada LGBT (das maiores do mundo, junho, faixa e faixa de pedestre coloridas), Réveillon, São Silvestre na virada, Bicicletada. O mundo precisa aguentar rua fechada e multidão.

---

## 4. As descidas imediatas (“os bairros para baixo”)

A Paulista é o alto. O jogo fica rico quando o jogador escolhe uma transversal e a cidade muda em três quarteirões.

### 4.1 Rua Augusta, para o Centro

Da Paulista para baixo, a Augusta desce rumo à Praça Roosevelt / República: bares, boate, hotel simples, calçada irregular, grafite, movimento até tarde, fama antiga de noite e de “perigo menor que o Centro, maior que os Jardins”. Hoje é mista e gentrificada em trechos, mas ainda é a descida da noite. Bom eixo de NPCs, música e comércio popular.

### 4.2 Rua Augusta / Haddock Lobo, para os Jardins

Para o outro lado, a Augusta e o Haddock Lobo sobem (na fala da cidade, “Augusta para cima”) rumo a Oscar Freire: loja, restaurante, prédio residencial bem cuidado, padaria 24 h (a Bella Paulista está na Haddock Lobo, 354, e é um marco cotidiano). Mais árvore, mais carro, menos festa de rua. Classe mais alta, mas ainda urbana e andável.

### 4.3 Alameda Santos e o lado Jardins / Cerqueira César

Paralela à Paulista, do lado “nobre”. Hotéis, consultório, apartamento antigo e torre nova, ritmo menos monumental. O Parque Trianon “pertence” visualmente a este lado. Spawn de classe alta e média-alta (não só mansão: há muito apartamento). A **Alameda Jaú**, Casa Branca, Ministro Rocha Azevedo completam a malha. Aos domingos, há feira gastronômica na Rocha Azevedo, entre o Parque Mário Covas e o Méqui 1000.

### 4.4 Brigadeiro e Bixiga / Bela Vista

Descendo a Brigadeiro e a **Rua 13 de Maio** entra-se no Bixiga: bairro italiano histórico, teatro (Sérgio Cardoso, Oficina mais abaixo), sobrado, cortiço, ladeira, comida de rua, densidade alta, prédios baixos no OSM (é isso que puxa a mediana de altura para 7,5 m). Caráter popular e cultural, não “cenário de cartão-postal”. As travessas e vielas da Bela Vista no OSM ainda são poucas (só duas vielas nomeadas no recorte da Paulista: Viela Marta e Viela Jardim Alameda Campinas) — no chão há mais passagens e escadarias (`steps` já aparecem 35 vezes). Vale complementar no mapeamento fino.

### 4.5 Consolação, descendo para o Centro

Rua da Consolação abaixo: cemitério da Consolação mais adiante, Mackenzie, bares, ocupações e lojas, até o vale do Anhangabaú. É uma das descidas mais “cidade grande” — mistura de estudante, igreja, comércio e moradia precária em prédio antigo (no OSM há inclusive ocupação nomeada na Consolação). Ligação natural com a Fase 4 (Centro), se o mapa crescer para esse lado.

### 4.6 Liberdade, a partir do Paraíso

Não é colada na pista, mas é o bairro “logo ali para baixo” no sentido sudeste, a partir da Rua do Paraíso / Galvão Bueno. Lanternas, comércio nipo-brasileiro, rua apertada, fim de semana de feira. Bom anel da Fase 2, depois da ponta da Praça Oswaldo Cruz.

---

## 5. O corredor que continua: da Paulista até Heliópolis

### 5.1 Por que Heliópolis, e não Paraísopolis (por enquanto)

O pedido foi: pegar a Paulista inteira e, um pouco mais à frente, **ir descendo a cidade grande** até uma comunidade com **vielas**, onde as pessoas also vão morar e nascer.

**Heliópolis** (distrito do Sacomã) é a escolha deste primeiro corredor, por três motivos:

1. **Continuidade geográfica.** Na ponta do Paraíso a gente não “pula” a cidade: segue na **Rua Vergueiro**, atravessa Vila Mariana, Ipiranga e Sacomã e chega em Heliópolis. É uma linha só, de uns 10–12 km a partir da Consolação, sempre para o sudeste, descendo do espigão para um território mais baixo, mais popular e mais industrial nas bordas.
2. **Gradiente social completo num único caminho** — do apartamento e da torre da Paulista / Jardins, passando pela classe média da Vila Mariana, pelo Ipiranga histórico e pelo Sacomã, até a maior favela da cidade. Isso serve diretamente à regra do nascimento aleatório.
3. **Documentação e vielas de verdade.** Heliópolis é amplamente descrita (UNAS – União de Núcleos, Associações e Sociedades de Heliópolis; Observatório “De Olho na Quebrada”; Hospital Heliópolis; núcleos e glebas). No OSM já existem ruas com nomes da comunidade e pelo menos dez **vielas** nomeadas, embora a cobertura ainda seja incompleta.

**Paraísopolis** (junto ao Morumbi) continua sendo o melhor exemplo de “mansão encostada na favela” e deve ficar como **segundo corredor**, mais tarde. O caminho até lá, porém, atravessa um longo trecho de cidade rica (Jardins, Itaim, Morumbi) e não é a descida mais natural “um pouco à frente” da ponta da Paulista.

O mapeamento de Heliópolis no jogo deve ser feito com respeito: é bairro, com escola, comércio, associação, igreja, posto de saúde e arena, não um “cenário de miséria”. Há casas de alvenaria consolidadas, conjuntos de urbanização (Cingapura e outros) e, sim, vielas estreitas e trechos ainda precários. Os dois precisam existir.

### 5.2 Trecho Paraíso – Vila Mariana

Saindo da Praça Oswaldo Cruz: **metrô Paraíso**, Viaduto Santa Generosa, **Rua Vergueiro**, **Centro Cultural São Paulo** (Rua Vergueiro, 1000 — teatro, biblioteca, parque interno, um equipamento público importantíssimo que já fica “um pouco à frente” da Paulista). Depois **Vergueiro** (estação), **Ana Rosa** (cruzamento movimentado, SESC Vila Mariana, Teatro Dias Gomes) e **Vila Mariana** (estação e terminal).

Caráter: bairro de classe média, rua de comércio, predinho e predão, hospital (HCor, outros), menos “cartão-postal” e mais cidade habitada. No OSM deste recorte: 18.755 prédios, 97% com altura, mediana ainda baixa (6,2 m), 226 volumes ≥ 50 m. Já se sente a cidade espalhando, não só o cânion da Paulista. O **Parque da Aclimação** encosta na borda norte deste recorte e é um verde de bairro, diferente do Trianon.

### 5.3 Trecho Ipiranga

A Vergueiro e a **Avenida Nazaré** / **Rua Bom Pastor** / **Avenida Ricardo Jafet** levam ao Ipiranga. Marco maior: o **Museu do Ipiranga (Museu Paulista)** no **Parque da Independência**, com o conjunto do monumento (“Independência ou Morte”) e o bosque. É o segundo “cartão-postal” do corredor, depois do MASP — o Brasil-escola, o jardim, a ladeira, o prédio amarelo. Há ainda o campus da **PUC no Ipiranga**, o rio/riacho do Ipiranga, a estação **Alto do Ipiranga** e, na borda, a estação **Sacomã**.

Caráter: bairro antigo, lote residual, casa térrea e sobrado (mediana de altura no OSM: **4,6 m**), comércio de rua, algumas torres (194 volumes ≥ 50 m, máxima ~91 m). É a “cidade grande” ordinária, posterior ao eixo de poder da Paulista. Bom trecho para NPC de cotidiano, escola, mercearia, igreja.

### 5.4 Sacomã e Heliópolis — ruas, vielas, arredores

Chegada pelas **Estrada das Lágrimas**, **Rua Cônego Xavier**, **Avenida Almirante Delamare** e ruas internas da comunidade (muitas com nomes próprios: Rua da Alegria, Independência de Heliópolis, Realidade dos Nordestinos, Unificação de Heliópolis, ruas de frutas — Amora, Graviola, Jambo, Ingá — típicas de Cidade Nova Heliópolis).

Pontos no OSM e em fontes públicas:

- **Hospital Heliópolis** (Rua Cônego Xavier, 276) — grande equipamento, porta da comunidade para o resto da cidade.
- **UNAS** (aparece como escola/equipamento no OSM) — organização histórica dos moradores, referência para qualquer retrato honesto do lugar.
- **Arena Heliópolis**, UBS Sacomã e UBS Heliópolis, igrejas, praças (Barão de Belém e outras).
- **Vielas nomeadas no OSM:** Viela 25 de Maio, Viela 27 de Setembro, Viela da Alegria, Viela Independência, Viela São Francisco, Viela São Pedro, Viela Riga, Viela Quata, Viela Congonhal, Viela Vicente Gaspar, além de dezenas de travessas (Evangélicos, Zé da Mamona, 2 de Fevereiro, etc.).

**Limite dos dados:** no mesmo tamanho de mapa em que a Vila Mariana tem 18 mil prédios, Heliópolis+Sacomã aparece com **4.137** plantas (84% com altura, mediana 4,1 m, poucas torres: só 50 volumes ≥ 30 m — em geral na volta formal, não no miolo). Sobram 507 nomes de rua, o que é bastante, mas **faltam casas e faltam vielas**. O labirinto real é mais denso do que o arquivo. Fase 3: cruzar com Google Open Buildings / Microsoft footprints / GeoSampa e, se possível, os shapefiles da UNAS (núcleos, glebas, quebradas). Sem isso, o jogo “achata” a favela em quadra comum, e perde o que foi pedido: **vielas**.

Ao redor: o tecido formal do Sacomã, avenidas largas, subestação, borda de município (São Caetano não está longe), parques menores. A comunidade não é uma ilha: o jogador deve chegar andando, de ônibus ou pelo metrô Sacomã, e ir afinando a rua até a viela.

---

## 6. Zonas de nascimento (spawn) — regra do nascimento aleatório (rascunho)

A regra do 1 Umbral é nascer sem memória da primeira vida, em condições sorteadas (lugar, família, classe). O “karma normal” que o Saulo descreveu — condições de nascimento e indução dos pais — **não é mais forte que a personalidade**, mas muda o começo: casa, risco, escola, visto da janela, tempo de deslocamento.

A proposta é **não sortear por metro quadrado** (isso faria todo mundo nascer no Ipiranga, que é grande e cheio de lote). Sortear **aproximando a população real**: quem mora em área densa e popular nasce mais vezes. Os pesos abaixo são um ponto de partida, para calibrar depois com setores censitários / camadas de densidade do GeoSampa.

| Zona de nascimento | O que o jogador vê ao “acordar” | Classe / tecla de gameplay | Peso inicial (soma 100) |
|---|---|---|---:|
| Jardins / Cerqueira César (Al. Santos, casas remanescentes, aptos altos) | Rua arborizada, portaria, silêncio relativo | Alta | 3 |
| Torres residenciais do eixo Paulista / Consolação alta | Vista da avenida, elevador, ruído | Média-alta | 7 |
| Vila Mariana / Paraíso (predinho, comércio, metrô perto) | Classe média “de bairro”, padaria, escola | Média | 15 |
| Bela Vista / Bixiga (sobrado, cortiço, ladeira, teatro) | Densidade, vizinhança colada, cultura popular | Média-popular | 15 |
| Ipiranga tradicional (casa, comércio, entorno do museu) | Cidade antiga, rua de bairro, menos glamour | Média-popular | 18 |
| Sacomã formal (entorno da comunidade, conjunto, avenida) | Cidade periférica consolidada | Popular | 12 |
| Heliópolis — ruas consolidadas / núcleos urbanizados | Alvenaria, comércio local, associação, rua nomeada | Popular | 18 |
| Heliópolis — vielas e trechos mais precários | Viela estreita, casa encostada, acesso a pé | Popular / precário | 12 |

Notas de desenho:

- O peso maior no “miolo popular” (Ipiranga + Sacomã + Heliópolis + Bixiga = 63%) faz a primeira vida, na média, nascer longe do vão do MASP. Chegar à Paulista vira caminho, não ponto de partida garantido.
- Os 3% dos Jardins existem para o contraste ser real, não caricato: raro, não impossível.
- Cada zona precisa de **casas interiores** mesmo que simples (um cômodo jogável), porque o nascimento é uma cena, não só um pin no mapa.
- Na comunidade, evitar spawn que exponha o jogador a um “tour da pobreza”. Nascer numa viela é cotidiano: vizinho, rádio, cheiro de comida, beco que dá na rua maior.
- Quando o mapa crescer (Liberdade, Centro, outras favelas, periferias), os pesos se reabrem com o mesmo princípio: população, não área.

---

## 7. Como usar este documento no Unreal

1. Extrudar primeiro o eixão da Paulista com as plantas e alturas de `paulista/buildings.geojson` e as vias de `paulista/roads.geojson`.
2. Trocar por modelo único os marcos da § 3 (MASP, Trianon, FIESP, Gazeta, Conjunto Nacional, Casa das Rosas, SESC, IMS, Itaú Cultural, Japan House, Méqui 1000).
3. Ligar as transversais da § 4, ainda que com material genérico.
4. Só então esticar o corredor da § 5, deixando Heliópolis para quando houver plantas complementares das vielas.
5. Implementar o sorteio da § 6 como dado, não como decoração: o lugar de nascimento trava (e depois abre) pedaços da vida, como já está no briefing.

Créditos dos mapas: ver [FONTES-E-ATRIBUICAO.md](FONTES-E-ATRIBUICAO.md). Os pesos de nascimento da § 6 estão em discussão em [NASCIMENTO-RASCUNHO.md](NASCIMENTO-RASCUNHO.md).
