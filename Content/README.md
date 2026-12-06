# Content/ — local only

The Unreal `Content/` folder of this project is **not** in Git. It holds assets from the official Unreal Engine **Third Person** template and from Epic’s shared packs (`Characters`, `Input`, `LevelPrototyping`). The Epic license does not allow those files in a public repository.

CC0 textures and HDRIs used while authoring live **outside** the repo, on the main machine, at `D:\UmbralAssets\CC0` (see the `CREDITS.md` file there). They are not required to open the C++ project.

`Plugins/CesiumForUnreal/` is also local-only (see the developer guide).

## How to regenerate Content/ (Unreal Engine 5.8)

You need **Unreal Engine 5.8** installed (this project pins **5.8.4**). The engine ships the Third Person C++ template and the shared packs under its install folder, for example `D:\Epic Games\UE_5.8` or your own path.

### 1. Copy the template content

From the engine install:

- `Templates/TP_ThirdPerson/Content/` → `Content/` in this repo (merge; do not overwrite a `Content/README.md` you already have).

That gives you `Content/ThirdPerson/` (including `Lvl_ThirdPerson`) and the variant maps (`Variant_Combat`, `Variant_Platforming`, `Variant_SideScrolling`).

### 2. Add the shared packs (High detail)

From `Templates/TemplateResources/High/` in the same engine install, copy each pack’s `Content` folder to the matching mount point:

| Pack | Copy from | Copy to |
| --- | --- | --- |
| Characters | `Templates/TemplateResources/High/Characters/Content/` | `Content/Characters/` |
| Input | `Templates/TemplateResources/High/Input/Content/` | `Content/Input/` |
| LevelPrototyping | `Templates/TemplateResources/High/LevelPrototyping/Content/` | `Content/LevelPrototyping/` |

Without these packs, the Third Person character Blueprint fails to load (missing mannequin, input actions, and prototyping meshes).

### 3. Open the project

Double-click `Umbral.uproject`, or launch Unreal Editor 5.8 and open it. The first launch compiles shaders and fills the Derived Data Cache; that can take several minutes.

The default map is `/Game/ThirdPerson/Lvl_ThirdPerson`.

---

# Content/ — apenas local

A pasta `Content/` deste projeto **não** entra no Git. Ela contém assets do modelo oficial **Third Person** do Unreal Engine e dos pacotes compartilhados da Epic (`Characters`, `Input`, `LevelPrototyping`). A licença da Epic não permite publicar esses arquivos num repositório público.

As texturas e os céus CC0 usados na autoria ficam **fora** do repositório, na máquina principal, em `D:\UmbralAssets\CC0` (veja o `CREDITS.md` de lá). Não são necessários para abrir o projeto C++.

`Plugins/CesiumForUnreal/` também fica só na máquina local (veja o guia do desenvolvedor).

## Como regenerar o Content/ (Unreal Engine 5.8)

É preciso ter o **Unreal Engine 5.8** instalado (este projeto está fixado na **5.8.4**). O motor traz o modelo Third Person em C++ e os pacotes compartilhados na pasta de instalação, por exemplo `D:\Epic Games\UE_5.8` ou o caminho que você usar.

### 1. Copie o conteúdo do modelo

Na instalação do motor:

- `Templates/TP_ThirdPerson/Content/` → `Content/` neste repositório (mescle; não sobrescreva um `Content/README.md` que você já tenha).

Isso traz `Content/ThirdPerson/` (incluindo `Lvl_ThirdPerson`) e os mapas das variantes (`Variant_Combat`, `Variant_Platforming`, `Variant_SideScrolling`).

### 2. Inclua os pacotes compartilhados (detalhe High)

Em `Templates/TemplateResources/High/` da mesma instalação, copie a pasta `Content` de cada pacote para o ponto de montagem correspondente:

| Pacote | Copiar de | Copiar para |
| --- | --- | --- |
| Characters | `Templates/TemplateResources/High/Characters/Content/` | `Content/Characters/` |
| Input | `Templates/TemplateResources/High/Input/Content/` | `Content/Input/` |
| LevelPrototyping | `Templates/TemplateResources/High/LevelPrototyping/Content/` | `Content/LevelPrototyping/` |

Sem esses pacotes, o Blueprint do personagem Third Person não carrega (faltam o manequim, as ações de input e as malhas de prototipagem).

### 3. Abra o projeto

Dê dois cliques em `Umbral.uproject`, ou abra pelo editor do Unreal 5.8. A primeira abertura compila shaders e preenche o Derived Data Cache; isso pode levar alguns minutos.

O mapa padrão é `/Game/ThirdPerson/Lvl_ThirdPerson`.