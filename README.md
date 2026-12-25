# Ecos de Baía Cinzenta

> *Um thriller noir cyberpunk sobre memórias roubadas, chuva ácida e a busca pela verdade em uma cidade que nunca dorme.*

**[Ler agora, de graça, no navegador](https://juninmd.github.io/ecos-de-baia-cinzenta/)** · 256 capítulos em 4 livros · funciona no celular e offline

[![Página inicial do livro: Gabo Moretti examina uma vítima no beco, sob a chuva](docs/screenshots/home.jpg)](https://juninmd.github.io/ecos-de-baia-cinzenta/)

| Capítulo com cenas e narração | Elenco sem spoiler | Terminal Lázaro |
| --- | --- | --- |
| ![Capítulo 1 com carrossel de cenas, tempo de leitura e barra de leitura](docs/screenshots/capitulo.jpg) | ![Elenco: só aparecem os personagens que o leitor já conheceu](docs/screenshots/personagens.jpg) | ![Terminal com a lista de comandos](docs/screenshots/terminal.jpg) |

<details>
<summary>No celular</summary>

![Página inicial e leitura do capítulo 1 no celular](docs/screenshots/celular.jpg)

</details>

## 📖 Sobre o Projeto

**Ecos de Baía Cinzenta** é um livro interativo publicado como site estático com [VitePress](https://vitepress.dev/). A narrativa combina elementos clássicos de *Film Noir* com a estética e temáticas *Cyberpunk*.

A história acompanha **Gabriel "Gabo" Moretti**, um detetive da Divisão de Casos Esquecidos, em uma investigação que começa no noir policial e escala para uma guerra pela alma de Baía Cinzenta — entre megacorporações, colapso tecnológico, cultos biológicos e uma nova ordem autoritária.

Para um panorama completo dos arcos e eventos principais, consulte a [Cronologia da Ópera](docs/cronologia.md).

## 🤖 O Experimento

Este projeto é um laboratório vivo para medir a capacidade criativa de Inteligência Artificial.

*   **O Processo:** Diariamente, o agente **Jules** abre um Pull Request com um novo capítulo para a história.
*   **A Supervisão:** Todo o conteúdo é revisado e supervisionado por **Antonio Carlos**.
*   **O Objetivo:** Avaliar se uma IA consegue manter consistência de lore, progressão de personagens e tensão dramática em uma saga de longa duração, capítulo após capítulo.

## 🎧 Funcionalidades de Leitura Imersiva

Para melhorar a acessibilidade e a imersão, o projeto conta com um **Player de Áudio (TTS)** personalizado:

*   **Leitura Contínua:** Ao ativar o player, o sistema narra o capítulo atual e avança automaticamente para o próximo após uma breve pausa.
*   **Navegação por Parágrafo:** Cada parágrafo possui um marcador oculto (visível ao passar o mouse ou clicar) que permite iniciar a leitura a partir daquele ponto exato.
*   **Acompanhamento Visual:**
    *   **Barra de Progresso:** Indica quanto do capítulo já foi narrado.
    *   **Destaque de Leitura:** O parágrafo que está sendo lido é destacado visualmente para facilitar o acompanhamento.
*   **Controles:** Pausa, Play, Stop, ajuste de velocidade (0.8x a 1.5x) e seleção de vozes (pt-BR).

## 📱 App Android & PWA

O livro está disponível como **Progressive Web App (PWA)** e pode ser instalado em smartphones:

*   **Instalação rápida:** Acesse o site no Chrome/Edge mobile → Menu → "Adicionar à tela inicial"
*   **Funciona offline:** Service Worker mantém cache para leitura sem internet
*   **Atualizações automáticas:** Novo conteúdo aparece automaticamente quando publicado
*   **Retomada e preferências:** Salva a posição de leitura por capítulo, oferece "Continuar de onde parou" e ajusta tamanho, entrelinha, papel e fonte (serifa ou condensada)
*   **Modo foco e dossiê sem spoiler:** Oculta a moldura do site durante a leitura e libera personagens conforme o capítulo mais avançado já aberto
*   **App nativo:** Pode ser compilado como APK Android via Capacitor (`pnpm android:sync`, `pnpm android:build`)

📖 **[Ver guia completo de instalação](ANDROID.md)**

## 💻 Terminal do Sistema

Pressione **`Ctrl + K`**, a **tecla crase** ou clique no botão flutuante `>_` para acessar o **Terminal Lázaro**, uma interface CLI que busca capítulos, personagens e páginas e permite explorar segredos do universo, verificar status de personagens e acessar arquivos confidenciais. A mesma trava de spoiler do site limita o terminal e a busca ao capítulo mais avançado já lido (mais o próximo).

Comandos disponíveis:
- `help`: Lista os comandos.
- `status`: Exibe o status do sistema e o livro atual.
- `personagens`: Lista o dossiê dos envolvidos já apresentados.
- `ir <número>`: Abre um capítulo já lido ou o próximo.
- `genesis`: [ACESSO RESTRITO - a partir do cap. 106]
- `bercario`: [ACESSO RESTRITO - a partir do cap. 106]
- `dante`: [ACESSO RESTRITO - a partir do cap. 106]
- `mesa`: [ACESSO RESTRITO - a partir do cap. 245]
- `clear` / `exit`: Limpa a tela / fecha o terminal.

## 🏙️ O Universo

O cenário é **Baía Cinzenta**, uma metrópole costeira assolada por chuva perpétua e desigualdade extrema.
*   **Aeterna Corp:** A empresa que controla tudo, da energia à saúde.
*   **Droga Lázaro:** O escapismo definitivo que custa a alma do usuário.
*   **O Taxidermista:** Um serial killer que transforma vítimas em "arte".
*   **O Vazio (Parte XIV):** A nova realidade da cidade, onde o silêncio reina e a tecnologia falha.

Para mais detalhes sobre as regras do mundo, consulte a [Constituição do Universo (Lore)](docs/lore-do-livro.md).

## 🚀 Como Executar Localmente

Este projeto utiliza Node.js e VitePress.

### Pré-requisitos
*   Node.js 22+ (versão usada no deploy do GitHub Pages e exigida pelo Capacitor 8)
*   pnpm 10 (o projeto usa `pnpm-lock.yaml`; ative com `corepack enable`)
*   Python 3.11+ e [uv](https://docs.astral.sh/uv/) para os testes Python (a CI roda Python 3.12)

### Instalação

1.  Clone o repositório:
    ```bash
    git clone https://github.com/juninmd/ecos-de-baia-cinzenta.git
    cd ecos-de-baia-cinzenta
    ```

2.  Instale as dependências Node e Python:
    ```bash
    pnpm install --frozen-lockfile
    uv venv
    uv pip install -r requirements-dev.txt
    ```

3.  Inicie o servidor de desenvolvimento:
    ```bash
    pnpm docs:dev
    ```
    O site estará acessível em `http://localhost:5173`.

### Build para Produção

Para gerar os arquivos estáticos para deploy:

```bash
pnpm docs:build
```
Os arquivos serão gerados na pasta `docs/.vitepress/dist` (o build roda `tsc` no Service Worker antes do VitePress).

### Testes do site

```bash
pnpm test        # metadata de dependências + pytest via uv
pnpm test:docs   # testes Node do tema e do terminal
pnpm test:sw     # compila e testa o cache do Service Worker
```

Para rodar a suíte Node inteira: `node --test tests/*.test.mjs` (depois de `pnpm docs:build`, porque um dos testes confere o site gerado).

## 🎬 Video Generation

Este projeto inclui um pipeline de geração de vídeos cinematográficos sob demanda para cada capítulo usando ferramentas 100% open source.

### Stack Tecnológico
- **gTTS + pydub**: Narração em PT-BR
- **FFmpeg**: Composição e efeitos visuais
- **Wan2.2 (HF Inference)**: Geração text-to-video
- **Modo image2video local**: Vídeo curto com zoom cinematográfico a partir da capa do capítulo

### Geração de vídeos
Não há workflow automático a cada novo capítulo. Os vídeos são gerados sob demanda: manualmente pelo workflow `daily-telegram.yml` (dispatch, junto do envio ao Telegram), pela arte dos workflows `arte-cenas.yml`, ou localmente pelo pipeline abaixo (`scripts/video_gen/`). Os vídeos finalizados ficam em `docs/public/videos/`.

### Teste Local

#### Pré-requisitos
- Python 3.11+ (a CI roda Python 3.12)
- ffmpeg (para encoding de vídeo)

#### Setup
```bash
# Instalar uv (gerenciador de pacotes Python)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Criar o ambiente virtual e instalar dependências
uv venv
uv pip install -r requirements-dev.txt
uv pip install -r requirements-art.txt

# Configurar ambiente
uv run --no-sync python scripts/setup_assets.py
```

#### Gerar Vídeo
```bash
# Gerar vídeo para um capítulo específico
uv run --no-sync python -m scripts.video_gen.main --chapter 1 --mode auto

# Forçar text-to-video (Wan2.2)
uv run --no-sync python -m scripts.video_gen.main --chapter 1 --mode text2video

# Gerar vídeo curto da imagem de capa (image2video)
uv run --no-sync python -m scripts.video_gen.main --chapter 1 --mode image2video

# Processar todos os capítulos
uv run --no-sync python -m scripts.video_gen.main --all --mode auto

# Output: docs/public/videos/capitulo_*.mp4
```

#### Testes
```bash
# Executar a suíte Python completa no ambiente do uv
uv run --no-sync python -m pytest tests/ -q
```

### Consistência visual dos personagens
A Regra Zero (fisionomia e vestuário canônicos) é detalhada no `AGENTS.md`. Em resumo, o fluxo atual usa:
- **Retrato de referência como âncora obrigatória** (`docs/personagens.md` é a fonte da verdade; retratos ficam em `docs/public/personagens/`).
- **Qwen-Image-Edit-2511** (`scripts/gerar_cenas_qwen_edit.py` e `scripts/local_art_gen.py`): edita a cena a partir do retrato canônico, preservando rosto e vestuário; cenas de ambiente usam **ZavyChromaXL v8**.
- **Homologação antes de publicar** (`scripts/homologar_cenas.py`): mede qualidade, descarta cenas reprovadas em `regerar.txt` e documenta o resultado em `docs/qualidade_imagens.md`.

## 📂 Estrutura do Projeto

*   `docs/`: Capítulos (`capitulo-N.md`), lore e dossiês de personagens (`docs/personagens/`).
*   `docs/.vitepress/`: Configuração do site, navegação (`navigation/`), tema Sódio e componentes Vue (`theme/`), além dos módulos puros de busca, elenco, narração e preferências (`theme/lib/`).
*   `docs/public/`: Imagens, capas, cenas, vozes, ícones e o Service Worker gerado; `docs/public/capitulo-N.md` são symlinks relativos para os capítulos fonte.
*   `scripts/`: Tooling de geração de arte, vídeo e vozes (`art_gen/`, `video_gen/`, `daily_telegram/`), homologação de cenas e gate de qualidade de capítulos.
*   `tests/`: Testes Python (`pytest`) e Node (`node --test`).
*   `editorial/`: Dossiês editoriais e auditorias (fora do site publicado).
*   `docs/screenshots/`: Prints deste README, tirados do site real.
*   `docs/evidence/`: Capturas de validação versionadas nos PRs.
*   `pyproject.toml`, `uv.lock`, `requirements-*.txt`: Dependências Python (uv) e listas compatíveis com pip para a CI.
*   `.github/workflows/`: CI (`validate`, `github-pages`, `docker-pr`, `security`, `sast`, `comments-scan`) e automações de conteúdo/entrega (`daily-telegram`, `arte-cenas`, `send-full-story`, `deploy`, `release-drafter`). Os quatro guardrails de segurança/validação usam os reusable workflows de `juninmd/base-actions@main`; todos os jobs têm `permissions` explícito, `timeout-minutes` e actions de terceiros fixadas por SHA.
*   `.agents/`: Instruções/contexto para agentes de código.

## 🤝 Contribuindo

1. Crie uma branch a partir de `master`, rode `pnpm install --frozen-lockfile`, `pnpm test`, `pnpm test:docs` e `pnpm test:sw`.
2. Abra o PR com resumo, testes executados e confirmação de que nenhum segredo vai no diff.
3. Fluxo de agente (PR diário de capítulo) e revisão humana: ver `AGENTS.md`; política de segurança em `SECURITY.md`.

## 📄 Licença

Distribuído sob a licença ISC — consulte o arquivo `LICENSE`.

## ✍️ Autores

*   **Antonio Carlos (J.R.A.C.N)** - Autor Original e Supervisor do Projeto
*   **Jules** - Co-autor e Arquiteto de Software (AI Agent)
