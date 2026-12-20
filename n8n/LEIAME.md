# Fluxos do n8n da central (opcional)

O jeito principal de usar a central é pelo Claude Code (`/produzir-video tema`). Estes fluxos são só para quem quer produção agendada ou em lote, sem abrir o Claude Code.

| Arquivo | O que faz |
|---|---|
| `1-pedido-e-producao.json` | E-mail `VIDEO: tema` → roda `pipeline.sh` → envia o vídeo ao Google Drive → manda o e-mail `REVISAR: tema` com link, título e revisão. Se a produção falhar, manda `FALHOU: tema`. |
| `2-aprovacao-e-publicacao.json` | Você responde ao `REVISAR:`. Se a primeira linha for `APROVADO`, sobe o vídeo no YouTube (privado) e responde com o link. Se for outra coisa, o Claude Code aplica os ajustes pedidos, remonta o vídeo e manda uma nova revisão. |

## Como instalar
1. Rode o n8n **no mesmo computador da central** (o nó Execute Command precisa enxergar a pasta e os programas):
   ```bash
   NODES_EXCLUDE="[]" npx n8n
   ```
   Abra http://localhost:5678. O `NODES_EXCLUDE="[]"` libera o nó Execute Command, que as versões novas do n8n
   vêm desativado. Ele roda comandos no seu computador: não exponha esse n8n na internet.
2. No n8n: **Workflows → Import from File** → importe os dois arquivos.
3. Em cada fluxo, abra o nó **Dados do pedido** / **Ler resposta** e troque
   `/home/SEU_USUARIO/central-videos` pelo caminho real da pasta (no terminal: `cd central-videos && pwd`).
4. Abra os nós de Gmail e de Google Drive e crie/escolha as credenciais (login Google guiado pelo n8n).
5. Ative os dois fluxos (botão **Active**).

## Como usar
- Mande para você mesmo um e-mail com assunto `VIDEO: tema | estilo | formato | motor`, por exemplo
  `VIDEO: A arca de Noé | biblico | 9:16 | remotion`. Só o tema é obrigatório (padrão: realista, 16:9, ffmpeg).
- Em alguns minutos chega `REVISAR: ...` com o link do vídeo no Drive.
- Responda `APROVADO` na primeira linha para publicar, ou descreva os ajustes.

## Observações
- O Gmail é verificado a cada 5 minutos. Produzir um vídeo leva de alguns minutos a mais de meia hora (o Veo é o mais lento).
- O vídeo sobe como **privado**. Publique ou agende no YouTube Studio depois de conferir.
- Estes fluxos foram gerados para o n8n 1.x/2.x, mas não foram testados num n8n real.
  Se algum nó aparecer com aviso ao importar, abra-o e confira os campos. A lógica está descrita no capítulo 7 do guia.
