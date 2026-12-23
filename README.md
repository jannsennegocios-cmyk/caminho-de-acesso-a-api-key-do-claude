# Central de produção de vídeos com Claude Code (versão 2)

A central é o **Claude Code**: você abre o terminal nesta pasta, digita `claude` e pede.
O guia completo, com instalação do zero, chaves e passo a passo, está em `guia-central-videos-claude.pdf`.

## Instalação passo a passo

Leva de 30 a 60 minutos na primeira vez. O guia em PDF tem os mesmos passos com mais detalhes (capítulos 3 a 6).

### Passo 1: instalar os programas básicos

Escolha o seu sistema.

<details open>
<summary><b>Windows 10 ou 11 (com WSL)</b></summary>

1. Clique com o botão direito no menu Iniciar, abra **Terminal (Admin)** ou **PowerShell (Admin)** e rode:
   ```powershell
   wsl --install
   ```
2. Reinicie o computador. O **Ubuntu** abre sozinho: crie um usuário e uma senha. A senha não aparece enquanto
   você digita; isso é normal.
3. No Ubuntu, instale as ferramentas:
   ```bash
   sudo apt update && sudo apt install -y python3 python3-venv python3-pip ffmpeg git unzip curl
   ```
4. Instale o Node.js 20:
   ```bash
   curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
   source ~/.bashrc
   nvm install 20
   ```
5. Instale o [VS Code](https://code.visualstudio.com) no Windows e, dentro dele, a extensão **WSL**.
   No Ubuntu, `code .` abre a pasta atual no VS Code.

Guarde o projeto dentro do Ubuntu (por exemplo, `~/central-videos`), não em `/mnt/c/...`: no disco do Windows tudo
fica bem mais lento. No Explorador do Windows, os arquivos do Ubuntu ficam em `\\wsl$\Ubuntu\home\SEU_USUARIO`.
</details>

<details>
<summary><b>macOS</b></summary>

```bash
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python ffmpeg node git
```
</details>

<details>
<summary><b>Linux (Ubuntu ou Debian)</b></summary>

Use os comandos dos itens 3 e 4 do Windows (`apt` e `nvm`).
</details>

Confira se tudo instalou:
```bash
node -v && python3 --version && ffmpeg -version | head -1 && git --version
```
O Node precisa ser 20 ou mais novo, e o Python, 3.10 ou mais novo.

### Passo 2: baixar a central

```bash
cd ~
git clone https://github.com/jannsennegocios-cmyk/caminho-de-acesso-a-api-key-do-claude.git central-videos
cd central-videos
```

### Passo 3: rodar o instalador

```bash
./instalar.sh
```

Ele confere os programas, instala o Claude Code (se faltar), cria o ambiente Python `.venv` com o Whisper,
instala o Remotion, baixa as fontes e cria o arquivo `.env`. Leva de 3 a 10 minutos.

Se o Remotion reclamar de biblioteca faltando no Ubuntu/WSL:
```bash
sudo apt install -y libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \
  libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2
```

### Passo 4: criar as chaves e preencher o `.env`

Abra o arquivo com `code .env` (ou `nano .env`) e preencha:

| Variável | Onde conseguir | Custo |
|---|---|---|
| `GEMINI_API_KEY` | [aistudio.google.com/apikey](https://aistudio.google.com/apikey), com faturamento ativo no projeto do Google Cloud | Pago por uso |
| `YOUTUBE_API_KEY` | Google Cloud → APIs e serviços → ative a **YouTube Data API v3** → Credenciais → Chave de API | Grátis |
| `PEXELS_API_KEY` | [pexels.com/api](https://www.pexels.com/api/) | Grátis |
| `ELEVENLABS_API_KEY` | elevenlabs.io → Profile → API Keys (opcional) | Pago |

Os nomes dos modelos do Gemini já vêm preenchidos. Para ver quais modelos de imagem, voz e vídeo (Veo) a sua
chave pode usar, e se os do seu `.env` estão entre eles, rode:
```bash
.venv/bin/python scripts/listar_modelos.py
```
Se um nome não estiver liberado, troque só no `.env`. O Veo só aparece com o faturamento do projeto ativo.

> **Nunca** coloque chaves no GitHub, em chats ou em prints. O `.env` já está fora do Git pelo `.gitignore`.
> Crie um orçamento com alerta no Google Cloud (Faturamento → Orçamentos e alertas) antes de produzir em volume.

### Passo 5: autorizar a publicação no YouTube

1. Google Cloud → APIs e serviços → **Tela de consentimento OAuth** → Externo. Em **Usuários de teste**, adicione o
   e-mail do canal.
2. Credenciais → **Criar credenciais → ID do cliente OAuth → App para computador** → baixe o JSON.
3. Renomeie para `client_secret.json` e coloque na pasta `config/`.

Na primeira publicação, o navegador pede permissão. Se aparecer o aviso de app não verificado, clique em
**Avançado → Ir para o app**. Os vídeos sobem como **privados**: você publica ou agenda no YouTube Studio.

### Passo 6: os seus canais

- A central produz para vários canais. Cada um tem um arquivo em `canais/` com assunto, público, formatos,
  estilo, tom e cuidados. O primeiro já vem pronto: `canais/razoes-para-acreditar.md` (Razões para Acreditar).
- Canal novo: copie `canais/_modelo.md` para `canais/<nome>.md` e preencha, ou peça ao Claude
  "crie o canal X sobre Y". Diga o canal no pedido, por exemplo `/produzir-video Davi e Golias short curiosidades-do-mundo`.
- Baixe músicas da **Biblioteca de áudio** do YouTube Studio para `musicas/`, com nomes que digam o clima
  (ex.: `biblico-coral-01.mp3`).

### Passo 7: abrir a central e fazer o primeiro teste

```bash
claude
```
Na primeira vez, entre com a sua conta Claude e, quando ele perguntar se você confia nesta pasta, responda que sim.
Sem isso, o modo automático (`./pipeline.sh`) ignora as permissões do projeto. Depois, faça um Short curto e barato para testar tudo:
```
/produzir-video A criação do mundo em 30 segundos biblico short
```
O Claude mostra o roteiro e espera o seu ok antes de gastar com imagens e narração. Se algum passo der erro,
copie a mensagem e diga: "deu este erro, resolva".

Para conferir os conectores (como o vidIQ), digite `/mcp` dentro do Claude Code.

### Atualizar a central depois

```bash
cd ~/central-videos
git pull
./instalar.sh
```
O `.env`, o `config/` e os seus vídeos em `producao/` não são apagados. Se você editou arquivos do projeto
(como o `CLAUDE.md` ou os estilos) e o `git pull` reclamar, guarde suas mudanças antes e devolva depois:
```bash
git stash && git pull && git stash pop
```

## Comandos dentro do Claude Code
| Você digita | O que acontece |
|---|---|
| `/ideias-video histórias bíblicas` | Pesquisa demanda (vidIQ, YouTube, web) e sugere 10 ideias com prova |
| `/produzir-video Davi e Golias biblico` | Produção completa, com pausas para você aprovar roteiro, rascunho e publicação |
| `/produzir-video A arca de Noé infantil short` | O mesmo, em Short vertical 9:16 |
| `/usar-minhas-imagens` | Encaixa as suas fotos (pasta `entrada/`), corta e numera |
| `/dublar-video producao/<pasta> en-US` | Versão dublada reaproveitando as imagens |
| `/novo-estilo aquarela suave para histórias infantis` | Cria um estilo visual novo |
| Mensagens livres | "refaça a imagem da cena 12", "deixe o gancho mais forte", "pode publicar sexta às 18h" |

## Modo automático (sem pausas)
```bash
./pipeline.sh "A arca de Noé" biblico-amigavel 9:16 remotion razoes-para-acreditar
```
Para agendar ou pedir por e-mail: `n8n/LEIAME.md`. Para rodar na nuvem: `.github/workflows/video.yml`.

## Estrutura
| Pasta / arquivo | Conteúdo |
|---|---|
| `CLAUDE.md` | Regras e identidade do canal (preencha!) |
| `.claude/skills/` | Os comandos: produzir-video, ideias-video, roteiro, dublar-video, novo-estilo, usar-minhas-imagens |
| `.claude/settings.json` | Permissões: scripts rodam sem perguntar; Veo e publicação pedem confirmação; chaves bloqueadas |
| `canais/` | Um arquivo por canal: assunto, público, formatos, estilo e tom (A Bíblia Explica já vem pronto) |
| `estilos/` | realista, infantil, biblico, biblico-amigavel, animado, misterio, minimalista (e os que você criar) |
| `scripts/` | Produção: imagens, Pexels, corte/numeração, narração, sincronia, Veo, montagem, Remotion, thumbnail, pesquisa, upload, lista de modelos do Gemini |
| `remotion/` | Motor profissional de vídeo (React): transições, legendas animadas, efeitos por estilo |
| `fontes/` | Fontes baixadas por `scripts/baixar_fontes.py` |
| `musicas/` | Suas trilhas (Biblioteca de Áudio do YouTube, grátis) |
| `producao/` | Um vídeo por pasta: roteiro, imagens 001.png…, áudios 001.wav…, vídeo final, thumbnail, legendas |
| `pesquisa/` | Relatórios de vídeos em alta |
| `n8n/`, `docker-compose.yml` | Automação por e-mail/agenda (opcional) |

## Ordem dos scripts (o Claude Code roda para você)
`novo_video` → `gemini_imagem` / `pexels` / suas fotos → `preparar_imagens` → `gemini_tts` → `alinhar`
→ (`animar` → `alinhar`) → `montar` ou `render_remotion` → `thumbnail` → `youtube_upload`

Todos aceitam `--cenas 3,7` para refazer só algumas cenas. `montar.py` e `render_remotion.py` aceitam `--rascunho`.

## Segurança
`.env`, `config/client_secret.json` e `config/token.json` nunca vão para o GitHub (`.gitignore`) e o Claude
Code está proibido de lê-los (`.claude/settings.json`).
