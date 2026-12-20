# Central de produção de vídeos com Claude Code (versão 2)

A central é o **Claude Code**: você abre o terminal nesta pasta, digita `claude` e pede.
O guia completo, com instalação do zero, chaves e passo a passo, está em `guia-central-videos-claude.pdf`.

## Começo rápido
```bash
./instalar.sh          # instala dependências, Remotion e fontes (Linux, macOS ou Windows com WSL)
nano .env              # preencha as chaves (ou abra no VS Code)
claude                 # abre a central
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
./pipeline.sh "A arca de Noé" biblico 9:16 remotion
```
Para agendar ou pedir por e-mail: `n8n/LEIAME.md`. Para rodar na nuvem: `.github/workflows/video.yml`.

## Estrutura
| Pasta / arquivo | Conteúdo |
|---|---|
| `CLAUDE.md` | Regras e identidade do canal (preencha!) |
| `.claude/skills/` | Os comandos: produzir-video, ideias-video, roteiro, dublar-video, novo-estilo, usar-minhas-imagens |
| `.claude/settings.json` | Permissões: scripts rodam sem perguntar; Veo e publicação pedem confirmação; chaves bloqueadas |
| `estilos/` | realista, infantil, biblico, animado, misterio, minimalista (e os que você criar) |
| `scripts/` | Produção: imagens, Pexels, corte/numeração, narração, sincronia, Veo, montagem, Remotion, thumbnail, pesquisa, upload |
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
