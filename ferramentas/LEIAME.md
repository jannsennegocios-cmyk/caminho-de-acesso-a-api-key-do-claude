# Ferramentas de manutenção

Não fazem parte da produção de vídeos; servem para regenerar arquivos do próprio projeto.

| Script | Gera |
|---|---|
| `gerar_guia.py` | `guia-central-videos-claude.pdf` (o anexo lê o código atual do projeto). Precisa de `pip install reportlab` e das fontes DejaVu (`sudo apt install fonts-dejavu`). |
| `gerar_n8n.py` | Os dois fluxos de `n8n/` |

```bash
python3 ferramentas/gerar_guia.py
python3 ferramentas/gerar_n8n.py
```
