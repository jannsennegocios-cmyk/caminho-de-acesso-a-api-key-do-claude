---
name: roteiro
description: Escreve o roteiro de um vídeo do canal no formato roteiro.json (cenas, narração, emoção, prompts de imagem, fonte de cada imagem). Use ao criar ou reescrever um roteiro.
---
Escreva em `<pasta>/roteiro.json`, seguindo o CLAUDE.md, o arquivo do canal em `canais/<canal>.md` (tom, público,
gancho, chamada final, cuidados) e o estilo escolhido em `estilos/<estilo>.json`.

## Regras de escrita
- Gancho nos primeiros 5 segundos (cena 1): pergunta, promessa ou fato surpreendente. Nada de "olá, pessoal".
- Uma ideia por cena. Narração de cada cena com 12 a 35 palavras (Shorts: 8 a 20). Isso dá 4 a 12 s por imagem,
  o ritmo que segura a atenção. Vídeo de 8 min tem cerca de 60 a 90 cenas; Short de 45 s, 8 a 12 cenas.
- Conte as palavras: o campo `ppm` do estilo diz quantas palavras por minuto a voz fala (bíblico, calmo: 90;
  os outros, cerca de 150). Total de palavras = segundos desejados × ppm ÷ 60, menos `pausa_entre_cenas` × cenas.
  Ex.: Short de 45 s no bíblico, 8 cenas: (45 − 5) × 90 ÷ 60 = 60 palavras. No 16:9, use a duração pedida.
  Nunca prometa duração ("em menos de um minuto") no título ou na descrição: ela só é conhecida depois da narração.
- Frases curtas, faladas, no tom do estilo. Números por extenso quando soarem melhor falados.
- Fatos: só o que está em `fontes.md`. Para temas bíblicos, cite livro e capítulo em `fontes.md` e não invente diálogos.
- Final: conclusão + chamada para inscrição ou para o próximo vídeo.

## Imagens
- `imagem_prompt` em inglês, descrevendo só a cena (o estilo é acrescentado automaticamente pelo script).
  Mantenha personagens consistentes: descreva o mesmo personagem sempre com as mesmas características
  (ex.: "young shepherd David, curly brown hair, simple beige tunic").
- `fonte_imagem`: "gerar" (Gemini), "minha" (fotos do usuário em entrada/) ou "pexels" (vídeo/foto real grátis;
  preencha `pexels_busca` com 2 a 4 palavras em inglês). Estilo realista combina bem com "pexels".
- `animar: true` em no máximo 10% das cenas (as mais importantes): custa caro (Veo).
- `movimento`: "zoom_in", "zoom_out", "pan_esq", "pan_dir", "parado" ou "auto" (alterna). Omita para usar o do estilo.
- `imagem_de` (opcional): número de outra cena cuja imagem esta cena reaproveita (economiza imagens;
  use em falas seguidas sobre a mesma ideia, com movimento diferente). `texto_tela` (opcional): frase curta para
  estilos com a frase no alto da tela (ex.: rabisco-biblico); sem ela, aparece a narração inteira.
- `emocao`: uma ou duas palavras (suspense, alegria, reverência, urgência...). Vai para a voz.

## Formato
```json
{
  "canal": "biblia-explica",
  "titulo": "até 60 caracteres, com curiosidade",
  "titulos_alternativos": ["...", "..."],
  "descricao": "2 parágrafos + hashtags (os capítulos com tempos entram só depois do alinhar.py, a partir de timeline.json)",
  "tags": ["..."],
  "estilo": "biblico",
  "formato": "16:9",
  "idioma": "pt-BR",
  "para_criancas": false,
  "categoria": 27,
  "musica": "nome-do-arquivo.mp3 em musicas/ (ou vazio)",
  "musica_volume": 0.12,
  "thumbnail": {"prompt": "cena da thumbnail em inglês, um rosto ou objeto forte", "texto": "3 A 5 PALAVRAS"},
  "cenas": [
    {"n": 1, "narracao": "...", "emocao": "suspense", "imagem_prompt": "...",
     "fonte_imagem": "gerar", "pexels_busca": "", "animar": false, "movimento": "auto"}
  ]
}
```
`para_criancas: true` só para conteúdo feito para crianças (regra do YouTube; desativa comentários e alguns anúncios).
Categorias comuns: 27 Educação, 22 Pessoas e blogs, 24 Entretenimento, 1 Filmes e animação.
