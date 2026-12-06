🇧🇷 Português | 🇺🇸 [English](CONTRIBUTING.en.md)

# Como contribuir

Obrigado por querer ajudar a construir o Umbral. Este é um projeto comunitário, gratuito e sem fins lucrativos. Aceitamos contribuições em **português ou inglês**.

O guia completo — o que instalar, hardware, papéis, fluxo de pull request, regras e cuidados críticos — está no **[Guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md)**. Leia-o antes de um trabalho grande. Este arquivo é só o atalho.

## O que você pode fazer

- **Programação:** Unreal Engine 5 e C++, sempre no Windows como plataforma inicial.
- **Arte:** modelagem 3D, texturas, animação e som (de preferência no Blender, com licença redistribuível).
- **Narrativa e comportamento:** mesmo quem não programa pode contribuir com situações, diálogos e reações emocionais. Use o [modelo em `docs/ideias/`](docs/ideias/MODELO.md) e abra uma issue ou um pull request com o arquivo preenchido.
- **Testes e documentação:** jogar as fatias jogáveis, relatar bugs, traduzir, revisar o tom ético das cenas.

Um servidor no **Discord** será anunciado em breve, e haverá **sábados comunitários**. Enquanto isso, o ponto de encontro é este repositório.

## Boas práticas

1. Leia o [Briefing](BRIEFING.md). Toda contribuição precisa respeitar as **regras fundamentais (imutáveis)**.
2. Abra uma issue descrevendo a ideia ou o problema antes de um trabalho grande.
3. Faça as alterações em um branch próprio (`feat/…`, `fix/…`, `docs/…`) e envie um pull request para `main`, com uma descrição clara do que mudou. Mensagens de commit em modo imperativo, em português ou inglês.
4. Não inclua no Git assets da Epic obtidos no Fab, Megascans ou MetaHuman: a licença desses conteúdos proíbe a redistribuição pública.
5. Arquivos binários do projeto (`.uasset`, `.umap`, `.fbx`, `.blend`, texturas, áudio etc.) devem seguir o Git LFS já configurado neste repositório. Não commite `Binaries/`, `Intermediate/`, `Saved/`, `DerivedDataCache/` nem segredos (`.env`, `XAI_API_KEY`).
6. Mantenha o tom do jogo: liberdade de escolha, causa e efeito, nenhuma imposição religiosa, e cenas escuras que educam — não glorificam.

Mais detalhe, inclusive nomenclatura e FAQ, no [guia do desenvolvedor](docs/GUIA-DO-DESENVOLVEDOR.md).

## Licença

Ao contribuir, você concorda em licenciar sua contribuição sob a [licença MIT](LICENSE) do projeto. Quem contribui mantém o crédito. A marca e o nome oficiais do Umbral não são de uso comercial alheio; veja as regras no guia.
