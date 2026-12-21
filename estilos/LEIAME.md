# Estilos

Cada arquivo `.json` define um estilo de vídeo. O Claude Code e os scripts leem o estilo escolhido no `roteiro.json`.

| Campo | Para que serve |
|---|---|
| `prefixo_imagem` / `negativo` | Texto colocado antes/depois de cada prompt de imagem (o "visual" do estilo) |
| `voz` / `tom_narracao` | Voz do Gemini TTS e instrução de interpretação (emoção, ritmo). A instrução só é usada nos modelos 2.5: os modelos 3.x a leriam em voz alta, então neles vai só o texto e o tom vem da voz |
| `modelo_voz` | Opcional: modelo de voz deste estilo, no lugar do `GEMINI_TTS_MODEL` do `.env`. Ex.: a voz Enzo só existe no `gemini-3.8-flash-tts` |
| `ppm` | Palavras por minuto da narração nesse estilo; o roteiro usa para caber na duração. Bíblico: 90, medido com o Gemini TTS. Bíblico amigável (voz Enzo): 180, medido. Os outros: 150, estimado. Depois do primeiro vídeo de um estilo, corrija: palavras do roteiro ÷ minutos do `narracao.wav` |
| `musica` | Clima da trilha (para escolher em `musicas/`) |
| `movimento_padrao` | `zoom_in`, `zoom_out`, `pan_esq`, `pan_dir` ou `parado` |
| `pausa_entre_cenas` | Respiro, em segundos, entre as falas das cenas |
| `legenda` | Fonte, cores, posição, tamanho e quantas palavras aparecem por vez |
| `efeitos` | Vinheta, filtro de cor e barra de progresso (motor Remotion) |

**Criar um estilo novo:** peça ao Claude Code "crie um estilo novo chamado anime, inspirado em ..."
ou copie um arquivo, troque o `nome` e ajuste os campos.
Vozes do Gemini TTS: veja a lista atual em ai.google.dev/gemini-api/docs/speech-generation.
