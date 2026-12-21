---
name: novo-estilo
description: Cria ou ajusta um estilo visual de vídeo em estilos/ (prompts de imagem, voz, legendas, movimento, efeitos). Use quando o usuário quiser um estilo novo (anime, terror, aquarela, notícias...) ou mudar um existente.
argument-hint: "[nome e descrição do estilo]"
---
Pedido: $ARGUMENTS

1. Leia um estilo parecido em `estilos/` como modelo e o `estilos/LEIAME.md`.
2. Crie `estilos/<nome>.json` com todos os campos. `prefixo_imagem` em inglês, específico (técnica, luz, paleta,
   época); `negativo` com o que evitar; `voz` e `tom_narracao` coerentes; `ppm` (150 para narração normal, cerca de 90 para calma e solene); legenda legível (contraste alto).
3. Se usar uma fonte nova, acrescente-a em `PESOS` de `scripts/baixar_fontes.py` e rode o script.
4. Teste com um roteiro curto de 3 cenas (só se o usuário autorizar o custo): gere as imagens e mostre-as.
