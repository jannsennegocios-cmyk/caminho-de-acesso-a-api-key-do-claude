# Estilos

Cada arquivo `.json` define um estilo de vídeo. O Claude Code e os scripts leem o estilo escolhido no `roteiro.json`.

| Campo | Para que serve |
|---|---|
| `prefixo_imagem` / `negativo` | Texto colocado antes/depois de cada prompt de imagem (o "visual" do estilo) |
| `voz` / `tom_narracao` | Voz do Gemini TTS e instrução de interpretação (emoção, ritmo). A instrução só é usada nos modelos 2.5: os modelos 3.x a leriam em voz alta, então neles vai só o texto e o tom vem da voz |
| `ciclo_movimento` | Opcional: sequência de movimentos das cenas com `"movimento": "auto"`. Movimentos: `zoom_in`, `zoom_out`, `pan_dir`, `pan_esq`, `parado` (cena estática, quase sem movimento) e `rabisco` (as linhas do desenho "fervem" como animação feita à mão; grátis) |
| `modelo_voz` | Opcional: modelo de voz deste estilo, no lugar do `GEMINI_TTS_MODEL` do `.env`. Ex.: a voz Enzo só existe no `gemini-3.8-flash-tts` |
| `ppm` | Palavras por minuto da narração nesse estilo; o roteiro usa para caber na duração. Bíblico: 90, medido com o Gemini TTS. Bíblico amigável (voz Enzo): 180, medido. Os outros: 150, estimado. Depois do primeiro vídeo de um estilo, corrija: palavras do roteiro ÷ minutos do `narracao.wav` |
| `musica` | Clima da trilha (para escolher em `musicas/`) |
| `movimento_padrao` | `zoom_in`, `zoom_out`, `pan_esq`, `pan_dir` ou `parado` |
| `pausa_entre_cenas` | Respiro, em segundos, entre as falas das cenas |
| `enquadrar` | `true`: acha o desenho no papel, centraliza e amplia até preencher o quadro (sem vão entre o texto e o desenho) |
| `cor_parcial` | `true`: colore de leve desenhos a lápis (tinta azul-marinho, papel creme, aquarela suave), sem gerar imagens novas. `"alternar"`: 1ª cena colorida, 2ª monocromática e assim por diante, com a mesma intensidade de cor no vídeo todo. Por cena: `"cor": "cor"|"mono"` força o nível; `"enquadre": {"zoom": 1.25, "y": 0.07}` ajusta o corte à mão |
| `layout` | Opcional: `texto_area` (fração da altura, ex.: 0.19) reserva a faixa de cima só para o texto e põe o desenho abaixo, com as bordas esfumadas; `fundo` é a cor do papel. Assim o texto nunca cobre o personagem |
| `legenda` | Fonte, cores, posição (`baixo`, `centro` ou `topo`), tamanho e quantas palavras aparecem por vez. Com `"modo": "frase"` (só no Remotion), a narração inteira da cena fica escrita no alto, em páginas de até `palavras_por_pagina` palavras que entram junto com a fala; `papel` é a cor do fundo atrás do texto. Em `efeitos`, `holofote: true` clareia o centro como luz sobre o papel |
| `efeitos` | Vinheta, filtro de cor e barra de progresso (motor Remotion) |

**Criar um estilo novo:** peça ao Claude Code "crie um estilo novo chamado anime, inspirado em ..."
ou copie um arquivo, troque o `nome` e ajuste os campos.
Vozes do Gemini TTS: veja a lista atual em ai.google.dev/gemini-api/docs/speech-generation.
