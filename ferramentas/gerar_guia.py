from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.platypus import (SimpleDocTemplate, Paragraph, Spacer, PageBreak, Preformatted, Table,
                                TableStyle, ListFlowable, ListItem)
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib import colors
from reportlab.lib.units import cm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.fonts import addMapping

RAIZ = Path(__file__).resolve().parent.parent
F = "/usr/share/fonts/truetype/dejavu/"
pdfmetrics.registerFont(TTFont("DV", F + "DejaVuSans.ttf"))
pdfmetrics.registerFont(TTFont("DVB", F + "DejaVuSans-Bold.ttf"))
pdfmetrics.registerFont(TTFont("DVM", F + "DejaVuSansMono.ttf"))
addMapping("DV", 0, 0, "DV"); addMapping("DV", 1, 0, "DVB"); addMapping("DV", 0, 1, "DV"); addMapping("DV", 1, 1, "DVB")

ACC = colors.HexColor("#C2410C"); INK = colors.HexColor("#1F2937")
S = {
    "title": ParagraphStyle("t", fontName="DVB", fontSize=25, leading=31, textColor=INK, spaceAfter=10),
    "sub": ParagraphStyle("s", fontName="DV", fontSize=12.5, leading=17, textColor=colors.HexColor("#4B5563"), spaceAfter=6),
    "h1": ParagraphStyle("h1", fontName="DVB", fontSize=17, leading=22, textColor=ACC, spaceAfter=8),
    "h2": ParagraphStyle("h2", fontName="DVB", fontSize=12.5, leading=17, textColor=INK, spaceBefore=10, spaceAfter=4),
    "h3": ParagraphStyle("h3", fontName="DVB", fontSize=10.5, leading=14, textColor=INK, spaceBefore=6, spaceAfter=2),
    "p": ParagraphStyle("p", fontName="DV", fontSize=9.8, leading=14, textColor=INK, spaceAfter=5),
    "note": ParagraphStyle("n", fontName="DV", fontSize=9.3, leading=13.2, textColor=colors.HexColor("#7C2D12"),
                           backColor=colors.HexColor("#FFF7ED"), borderColor=colors.HexColor("#FDBA74"),
                           borderWidth=0.6, borderPadding=6, spaceBefore=4, spaceAfter=10),
    "ok": ParagraphStyle("o", fontName="DV", fontSize=9.3, leading=13.2, textColor=colors.HexColor("#14532D"),
                         backColor=colors.HexColor("#F0FDF4"), borderColor=colors.HexColor("#86EFAC"),
                         borderWidth=0.6, borderPadding=6, spaceBefore=4, spaceAfter=10),
    "code": ParagraphStyle("c", fontName="DVM", fontSize=7.6, leading=9.9, backColor=colors.HexColor("#F3F4F6"),
                           borderPadding=5, spaceBefore=3, spaceAfter=8),
    "codep": ParagraphStyle("cp", fontName="DVM", fontSize=6.5, leading=8.3, backColor=colors.HexColor("#F9FAFB"),
                            borderPadding=4, spaceBefore=2, spaceAfter=6),
    "cell": ParagraphStyle("cell", fontName="DV", fontSize=8.5, leading=11, textColor=INK),
    "cellb": ParagraphStyle("cellb", fontName="DVB", fontSize=8.5, leading=11, textColor=colors.white),
    "toc": ParagraphStyle("toc", fontName="DV", fontSize=10, leading=15, textColor=INK),
}
story = []
M = lambda t: f"<font face='DVM'>{t}</font>"


def h1(t, quebra=True):
    if quebra: story.append(PageBreak())
    story.append(Paragraph(t, S["h1"]))
def h2(t): story.append(Paragraph(t, S["h2"]))
def h3(t): story.append(Paragraph(t, S["h3"]))
def p(t): story.append(Paragraph(t, S["p"]))
def note(t): story.append(Paragraph(t, S["note"]))
def ok(t): story.append(Paragraph(t, S["ok"]))


def wrap(texto, n):
    out = []
    for linha in texto.split("\n"):
        while len(linha) > n:
            out.append(linha[:n]); linha = "    ↪ " + linha[n:]
        out.append(linha)
    return "\n".join(out)


def comentario_acima(texto, n):
    # Comando longo com comentário no fim: o comentário vai para a linha de cima, para o comando copiar inteiro.
    out = []
    for linha in texto.split("\n"):
        i = linha.find("  # ")
        if len(linha) > n and i > 0:
            out.append("# " + linha[i:].strip()[2:]); linha = linha[:i].rstrip()
        out.append(linha)
    return "\n".join(out)


def code(t): story.append(Preformatted(wrap(comentario_acima(t.strip("\n"), 100), 100), S["code"]))
def bul(items, num=False):
    story.append(ListFlowable([ListItem(Paragraph(i, S["p"]), leftIndent=12) for i in items],
                              bulletType="1" if num else "bullet", bulletFontName="DV", bulletFontSize=9, leftIndent=14))
def tbl(rows, widths):
    data = [[Paragraph(c, S["cellb"] if i == 0 else S["cell"]) for c in r] for i, r in enumerate(rows)]
    t = Table(data, colWidths=[w * cm for w in widths], repeatRows=1)
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, 0), INK),
                           ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#F9FAFB")]),
                           ("GRID", (0, 0), (-1, -1), 0.4, colors.HexColor("#D1D5DB")), ("VALIGN", (0, 0), (-1, -1), "TOP"),
                           ("TOPPADDING", (0, 0), (-1, -1), 3.5), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.5)]))
    story.append(t); story.append(Spacer(1, 7))


# ============================ CAPA ============================
story.append(Spacer(1, 3 * cm))
story.append(Paragraph("Central de produção de vídeos com Claude Code", S["title"]))
story.append(Paragraph("Guia completo, do zero: instalação, contas, chaves, estilos, imagens, narração, sincronia, "
                       "animação, Remotion, dublagem, thumbnail, pesquisa de demanda e publicação no YouTube", S["sub"]))
story.append(Spacer(1, 0.6 * cm))
p("Versão 2.1. Feito para quem vai montar tudo sozinho: cada passo diz <b>o que instalar</b>, <b>onde clicar</b>, "
  "<b>o que digitar</b> e <b>como saber se deu certo</b>. O projeto pronto (scripts, comandos, estilos e o motor Remotion) "
  "fica no GitHub, em " + M("github.com/jannsennegocios-cmyk/caminho-de-acesso-a-api-key-do-claude") + " (o capítulo 5 mostra como baixar), e o código completo está no Anexo deste guia.")
ok("<b>Já testado de ponta a ponta:</b> o " + M("pipeline.sh") + " com o Claude pesquisando e escrevendo o roteiro, "
   "imagens e narração reais do Gemini, corte e numeração das imagens (inclusive fotos suas), sincronia palavra por palavra "
   "com o Whisper, montagem com FFmpeg e com Remotion, legendas no estilo, Shorts 9:16, thumbnail e a revisão do Claude. "
   "<b>Ainda não testado:</b> o Veo (exige faturamento ativo no projeto), o Pexels, a publicação no YouTube, os fluxos do n8n "
   "e o GitHub Actions.")
h2("Sumário")
for linha in ["1. Como funciona a central (e como os profissionais trabalham)",
              "2. O que você precisa: grátis, pago e o que você já tem",
              "3. Instalação do zero: Windows, macOS e Linux",
              "4. Contas e chaves, uma por uma",
              "5. Instalar a central e personalizar o seu canal",
              "6. Primeiro vídeo de teste, passo a passo",
              "7. Uso no dia a dia: comandos e mensagens",
              "8. Pesquisa de demanda, títulos e ideias",
              "9. Estilos de vídeo (realista, infantil, bíblico, animado...)",
              "10. Imagens: gerar, usar as suas, banco grátis, cortar e numerar",
              "11. Narração, emoção e sincronia com as imagens",
              "12. Animação: movimento, Veo e Remotion",
              "13. Montagem final, música e Shorts",
              "14. Dublagem em outros idiomas",
              "15. Thumbnail, SEO e publicação",
              "16. Edição manual (DaVinci Resolve ou CapCut), quando quiser",
              "17. Automação total: pipeline, n8n, Docker, GitHub e celular",
              "18. Rotina profissional semanal e análise de resultados",
              "19. Regras do YouTube, custos e segurança",
              "20. Problemas comuns e soluções",
              "Anexo: código completo do projeto"]:
    story.append(Paragraph(linha, S["toc"]))

# ============================ 1 ============================
h1("1. Como funciona a central")
p("A central é o <b>Claude Code</b> aberto na pasta do projeto. Você conversa com ele (ou usa comandos curtos como "
  + M("/produzir-video") + ") e ele coordena o trabalho dos especialistas:")
tbl([["Etapa", "Quem faz", "Resultado na pasta do vídeo"],
     ["Pesquisa de demanda", "Claude + vidIQ + YouTube Data API + web", "ideias com prova de demanda, fontes.md"],
     ["Roteiro", "Claude Code (skill roteiro)", "roteiro.json com cenas, narração, emoção e prompts"],
     ["Imagens", "Gemini (gerar), suas fotos, Pexels (real e grátis)", "brutas/ → imagens/001.png, 002.png..."],
     ["Narração", "Gemini TTS (voz e emoção do estilo)", "audio/001.wav, 002.wav..."],
     ["Sincronia", "Whisper (grátis, no seu PC)", "narracao.wav, timeline.json, legendas.srt"],
     ["Animação", "Movimento automático; Veo para cenas especiais", "clipes/NNN.mp4"],
     ["Montagem", "FFmpeg (rápido) ou Remotion (profissional)", "video_final.mp4"],
     ["Embalagem", "Gemini + Pillow; Claude para SEO", "thumb.jpg, revisao.md (títulos, descrição, capítulos)"],
     ["Publicação", "YouTube Data API, só com sua aprovação", "vídeo privado ou agendado"]],
    [3.2, 6.3, 7])
h2("Semi-automático ou 100% automático")
bul(["<b>Semi-automático (recomendado):</b> o Claude para em 3 pontos para você decidir: depois do roteiro (antes de gastar "
     "com mídia), depois do rascunho e antes de publicar. É o que os canais profissionais fazem: automação na produção, "
     "decisão humana na história e na embalagem (título e thumbnail).",
     "<b>100% automático:</b> " + M("./pipeline.sh \"tema\" estilo formato motor") + " faz tudo sem pausas e entrega o "
     "vídeo pronto para revisão. Serve para Shorts em lote e produção agendada (capítulo 17). A publicação continua com você."])
h2("O que os canais profissionais fazem (e esta central copia)")
bul(["<b>Embalagem primeiro:</b> título e thumbnail são pensados antes do roteiro. Se a ideia não rende um título forte, troca-se a ideia.",
     "<b>Gancho nos 5 primeiros segundos</b> e uma ideia por cena, com troca de imagem a cada 4 a 12 segundos.",
     "<b>Imagem sincronizada com a fala:</b> cada imagem aparece exatamente quando a frase dela é dita.",
     "<b>Legendas dinâmicas</b> com a palavra falada em destaque (muito usadas em Shorts).",
     "<b>Movimento constante</b> (zoom e pan lentos) para imagens estáticas não parecerem paradas.",
     "<b>Produção em lote:</b> um dia para pesquisa e roteiros, outro para produzir, publicação agendada.",
     "<b>Análise:</b> depois de 48 horas, olhar retenção e taxa de cliques e ajustar o próximo vídeo."])

# ============================ 2 ============================
h1("2. O que você precisa: grátis, pago e o que você já tem")
note("Pelo que você já usa: <b>Claude</b> (assinatura), <b>conta Google</b> (Gmail, YouTube, Drive) e <b>vidIQ</b> "
     "conectado ao Claude. Todo o resto abaixo é grátis, menos o uso da Gemini API para mídia (paga por uso) e os opcionais pagos.")
h2("2.1 Programas (todos grátis)")
tbl([["Programa", "Para quê", "Precisa?"],
     ["Claude Code", "A central: conversa, roteiro, orquestração", "Sim"],
     ["Node.js 20 ou mais novo", "Roda o Claude Code e o Remotion", "Sim"],
     ["Python 3.10 ou mais novo", "Scripts de produção", "Sim"],
     ["FFmpeg", "Áudio e vídeo (montagem, cortes, conversões)", "Sim"],
     ["Git", "Versionar o projeto e usar o GitHub", "Sim"],
     ["Remotion (instalado pelo instalar.sh)", "Motor de vídeo profissional", "Recomendado"],
     ["Whisper (faster-whisper, instalado pelo instalar.sh)", "Sincronia palavra por palavra", "Recomendado"],
     ["VS Code", "Editar .env, CLAUDE.md e ver arquivos", "Recomendado"],
     ["WSL2 + Ubuntu (só Windows)", "Ambiente Linux dentro do Windows", "Sim, no Windows"],
     ["DaVinci Resolve ou CapCut", "Retoques manuais, quando quiser", "Opcional"],
     ["n8n", "Pedidos por e-mail e agendamento", "Opcional"],
     ["Docker Desktop", "Rodar o n8n isolado", "Opcional"],
     ["GitHub CLI (gh)", "Criar o repositório pelo terminal", "Opcional"]], [5.5, 7.5, 3.5])
h2("2.2 Serviços e chaves")
tbl([["Serviço", "Custo", "Para quê", "Precisa?"],
     ["Claude (Pro ou Max)", "Você já tem", "Claude Code. Pro dá para começar; se bater limite com frequência, Max", "Sim"],
     ["Google AI Studio / Gemini API", "Pago por uso (faturamento no Google Cloud)", "Imagens, narração, Veo", "Sim"],
     ["YouTube Data API", "Grátis (cota diária)", "Pesquisa de vídeos em alta e upload", "Sim"],
     ["vidIQ", "Você já tem", "Palavras-chave, outliers, títulos, análise", "Recomendado"],
     ["Pexels API", "Grátis", "Fotos e vídeos reais para o estilo realista", "Recomendado"],
     ["Biblioteca de Áudio do YouTube", "Grátis", "Músicas sem problema de direitos", "Recomendado"],
     ["GitHub", "Grátis", "Guardar o projeto e rodar na nuvem", "Recomendado"],
     ["ElevenLabs", "Pago", "Vozes premium e dublagem com voz clonada", "Opcional"]], [4, 3.6, 6.4, 2.5])
note("<b>Sobre preços:</b> mudam com frequência. Antes de produzir em volume, confira ai.google.dev/pricing e crie um "
     "<b>orçamento com alerta</b> no Google Cloud (Faturamento → Orçamentos e alertas). O Veo é de longe o item mais caro: "
     "use em poucas cenas. A central sempre mostra a estimativa e pede o seu ok antes de gastar.")
h2("2.3 Gmail x Gemini")
p("O <b>Gmail</b> é só e-mail: não gera mídia. Quem gera imagem, voz e vídeo é o <b>Gemini</b>, a IA do Google. "
  "Os dois usam a mesma conta Google. Nesta central, o Gmail é opcional (pedidos e avisos pelo n8n, capítulo 17).")

# ============================ 3 ============================
h1("3. Instalação do zero")
p("Siga só a parte do seu sistema. Ao final, todos os comandos das próximas seções são iguais.")
h2("3.1 Windows 10 ou 11 (usando WSL2)")
p("Os scripts rodam num Linux dentro do Windows (WSL). É o jeito mais estável e o mesmo dos tutoriais profissionais.")
bul(["Clique com o botão direito no menu Iniciar → <b>Terminal (Admin)</b> ou <b>PowerShell (Admin)</b> e rode " + M("wsl --install") + ".",
     "Reinicie o computador. O Ubuntu abre sozinho: crie um usuário e uma senha (a senha não aparece enquanto você digita; é normal).",
     "No Ubuntu, instale as ferramentas básicas (comando abaixo).",
     "Instale o Node.js 20 pelo nvm (comandos abaixo).",
     "Instale o VS Code no Windows (code.visualstudio.com) e a extensão <b>WSL</b>. Dentro do Ubuntu, " + M("code .") + " abre a pasta atual no VS Code.",
     "Seus arquivos do Ubuntu aparecem no Explorador do Windows em " + M("\\\\wsl$\\Ubuntu\\home\\SEU_USUARIO") + "."], num=True)
code("""
sudo apt update && sudo apt install -y python3 python3-venv python3-pip ffmpeg git unzip curl
curl -o- https://raw.githubusercontent.com/nvm-sh/nvm/v0.40.1/install.sh | bash
source ~/.bashrc
nvm install 20
node -v && python3 --version && ffmpeg -version | head -1      # conferir
""")
p("Bibliotecas do navegador interno do Remotion (só se o render reclamar de biblioteca faltando):")
code("""
sudo apt install -y libnss3 libatk1.0-0 libatk-bridge2.0-0 libcups2 libdrm2 libxkbcommon0 \\
  libxcomposite1 libxdamage1 libxfixes3 libxrandr2 libgbm1 libpango-1.0-0 libcairo2
# Ubuntu 24.04 também: sudo apt install -y libasound2t64   (versões antigas: libasound2)
""")
note("Guarde o projeto dentro do Ubuntu (ex.: " + M("~/central-videos") + "), não em " + M("/mnt/c/...") +
     ": no disco do Windows tudo fica bem mais lento.")
h2("3.2 macOS")
code("""
/bin/bash -c "$(curl -fsSL https://raw.githubusercontent.com/Homebrew/install/HEAD/install.sh)"
brew install python ffmpeg node git
node -v && python3 --version && ffmpeg -version | head -1      # conferir
""")
h2("3.3 Linux (Ubuntu/Debian)")
p("Use os mesmos comandos do Ubuntu no item 3.1 (apt e nvm).")
h2("Conferir se o básico ficou instalado")
p("Rode o comando abaixo. Cada programa deve mostrar um número de versão. O Node precisa ser 18 ou mais novo (o recomendado é 20) "
  "e o Python, 3.10 ou mais novo. Se algum disser \"command not found\", repita a instalação daquele programa.")
code("""
python3 --version && node -v && npm -v && git --version && ffmpeg -version | head -1
""")
h2("3.4 Claude Code")
code("""
npm install -g @anthropic-ai/claude-code
# (ou o instalador oficial: curl -fsSL https://claude.ai/install.sh | bash)
claude          # na primeira vez, escolha entrar com a sua conta Claude
""")
p("Dentro do Claude Code: " + M("/help") + " lista os comandos, " + M("/mcp") + " mostra os conectores (como o vidIQ) "
  "e " + M("/exit") + " sai. Para colar texto, use o atalho normal do seu terminal.")
h2("3.5 Opcionais")
tbl([["Programa", "Como instalar"],
     ["GitHub CLI", "Ubuntu: " + M("sudo apt install -y gh") + " · macOS: " + M("brew install gh") + " · depois " + M("gh auth login")],
     ["Docker Desktop", "docs.docker.com/get-docker (no Windows, ative a integração com o WSL nas configurações)"],
     ["DaVinci Resolve", "blackmagicdesign.com/products/davinciresolve (versão grátis)"],
     ["CapCut", "capcut.com (desktop)"],
     ["Gemini CLI", M("npm install -g @google/gemini-cli") + " (não é necessário para a central)"]], [3.5, 13])

# ============================ 4 ============================
h1("4. Contas e chaves, uma por uma")
note("<b>Regra de ouro:</b> cada chave vai <b>só</b> no arquivo " + M(".env") + " da central (ou nos Secrets do GitHub). "
     "Nunca em chats, e-mails, prints ou no GitHub. Se vazar, apague a chave no site do serviço e crie outra.")
h2("4.1 Projeto no Google Cloud (base para Gemini e YouTube)")
bul(["Acesse console.cloud.google.com com a conta do canal.",
     "No topo, <b>Selecionar projeto → Novo projeto</b>, nome " + M("central-videos") + " → Criar.",
     "<b>Faturamento:</b> menu → Faturamento → vincule um cartão ao projeto (necessário para Gemini pago e Veo).",
     "<b>Orçamento:</b> Faturamento → Orçamentos e alertas → crie, por exemplo, R$ 100/mês com alertas em 50%, 90% e 100%."], num=True)
h2("4.2 Chave do Gemini (GEMINI_API_KEY)")
bul(["aistudio.google.com/apikey → <b>Create API key</b> → escolha o projeto " + M("central-videos") + ".",
     "Copie a chave e cole no " + M(".env") + " em " + M("GEMINI_API_KEY=") + ".",
     "Se aparecer o erro <b>API_KEY_SERVICE_BLOCKED</b>: Google Cloud → APIs e serviços → Credenciais → edite a chave → "
     "em Restrições de API permita a <b>Generative Language API</b> (ou crie uma chave nova no AI Studio)."], num=True)
h2("4.3 YouTube: chave de pesquisa (YOUTUBE_API_KEY)")
bul(["Google Cloud → APIs e serviços → Biblioteca → <b>YouTube Data API v3</b> → Ativar.",
     "Credenciais → <b>Criar credenciais → Chave de API</b>. Em Restrições, limite a chave à YouTube Data API v3.",
     "Cole no " + M(".env") + " em " + M("YOUTUBE_API_KEY=") + "."], num=True)
h2("4.4 YouTube: autorização para publicar (client_secret.json)")
bul(["APIs e serviços → <b>Tela de consentimento OAuth</b> → Externo → nome do app (" + M("Central de Videos") + ") e seu e-mail.",
     "Em <b>Público/Usuários de teste</b>, adicione o e-mail da conta do canal.",
     "Credenciais → <b>Criar credenciais → ID do cliente OAuth → App para computador</b> → Criar → <b>Baixar JSON</b>.",
     "Renomeie para " + M("client_secret.json") + " e coloque em " + M("central-videos/config/") + ".",
     "Na primeira publicação, o navegador abre pedindo permissão. Como o app está em teste, aparece um aviso: clique em "
     "<b>Avançado → Ir para Central de Videos</b> e permita. O token fica salvo em " + M("config/token.json") + "."], num=True)
note("Vídeos enviados pela API por projetos que não passaram pela auditoria do Google podem ficar travados como <b>privados</b>. "
     "Para você isso basta: a central envia como privado e você publica ou agenda no YouTube Studio. Para publicar direto como "
     "público pela API, peça a auditoria (formulário \"YouTube API Services - Audit and Quota Extension\"). "
     "Thumbnail personalizada exige o canal verificado em youtube.com/verify.")
h2("4.5 Pexels (PEXELS_API_KEY), grátis")
p("pexels.com → crie a conta → pexels.com/api → <b>Your API Key</b> → copie para o " + M(".env") + ". "
  "Imagens e vídeos do Pexels podem ser usados de graça; a central anota os créditos em " + M("creditos.txt") + " e coloca na descrição.")
h2("4.6 Claude")
p("Rode " + M("claude") + " e entre com a sua conta. Para automação sem você logado (GitHub Actions), gere um token com "
  + M("claude setup-token") + " e guarde-o como Secret " + M("CLAUDE_CODE_OAUTH_TOKEN") + " (capítulo 17).")
h2("4.7 vidIQ dentro do Claude Code")
p("Conectores ativados em claude.ai (Configurações → Conectores) ficam disponíveis no Claude Code quando você entra com a "
  "mesma conta. Dentro do Claude Code, " + M("/mcp") + " deve listar o vidIQ. Se não aparecer, siga as instruções do "
  "vidIQ para conectar o servidor MCP dele ao Claude Code (" + M("claude mcp add ...") + ").")
h2("4.8 GitHub (opcional)")
p("Para só baixar e atualizar a central, você não precisa de conta: o " + M("git clone") + " do capítulo 5 basta. A conta serve "
  "para guardar as <b>suas</b> mudanças (o seu " + M("CLAUDE.md") + ", estilos novos) e para a automação pelo GitHub Actions. "
  "Nesse caso, crie um repositório <b>privado</b> seu e envie a central para ele:")
code("""
gh auth login                 # escolha GitHub.com, HTTPS, login pelo navegador
cd ~/central-videos
gh repo create minha-central-videos --private --source=. --remote=meu --push
""")
p("O " + M(".env") + ", a pasta " + M("config/") + " e os vídeos em " + M("producao/") + " nunca vão para o GitHub: o "
  + M(".gitignore") + " já bloqueia.")
h2("4.9 ElevenLabs (opcional, pago)")
p("elevenlabs.io → Profile → API Keys → cole em " + M("ELEVENLABS_API_KEY") + ". Use para vozes premium ou dublagem "
  "com a sua voz clonada (capítulo 14).")

# ============================ 5 ============================
h1("5. Instalar a central e personalizar o seu canal")
h2("5.1 Baixar a central")
p("O projeto fica no GitHub. O jeito recomendado é baixar com o " + M("git") + ", porque depois você atualiza com um comando só "
  "(item 5.7). Abra o terminal (no Windows, o Ubuntu) e rode:")
code("""
cd ~
git clone \\
  https://github.com/jannsennegocios-cmyk/caminho-de-acesso-a-api-key-do-claude.git \\
  central-videos
cd central-videos
""")
p("Sem o git: na página do projeto no GitHub, clique em <b>Code → Download ZIP</b>, copie o arquivo para a sua pasta pessoal "
  "(no Windows, pelo Explorador em " + M("\\\\wsl$\\Ubuntu\\home\\SEU_USUARIO") + "), rode " + M("unzip") + " no arquivo e renomeie a "
  "pasta para " + M("central-videos") + ". Assim você perde a atualização fácil do item 5.7.")
note("O repositório é público: qualquer pessoa vê o código, mas nenhuma chave. As suas chaves ficam só no " + M(".env") +
     " do seu computador, que o " + M(".gitignore") + " impede de ir para o GitHub.")
h2("5.2 Rodar o instalador")
code("""
./instalar.sh
""")
p("O " + M("instalar.sh") + " confere os programas, instala o Claude Code (se faltar), cria o ambiente Python " + M(".venv")
  + ", instala o Whisper, o Remotion e baixa as fontes. No fim ele cria o " + M(".env") + ". Leva de 3 a 10 minutos. "
  "Se aparecer " + M("Permission denied") + ", rode " + M("chmod +x instalar.sh pipeline.sh") + " e tente de novo.")
h2("5.3 Preencher o .env")
code("""
code .env        # abre no VS Code (ou: nano .env, salve com Ctrl+O, Enter, Ctrl+X)
""")
p("Preencha as chaves do capítulo 4. Os nomes de modelo do Gemini já vêm preenchidos. Para ver quais modelos de imagem, "
  "voz e vídeo (Veo) a sua chave pode usar, e se os do seu " + M(".env") + " estão entre eles, rode o comando abaixo. "
  "Se um nome não estiver liberado, troque só no " + M(".env") + ". O Veo só aparece com o faturamento do projeto ativo.")
code("""
.venv/bin/python scripts/listar_modelos.py
""")
h2("5.4 Os seus canais")
p("A central produz para vários canais. Cada canal tem um arquivo em " + M("canais/") + " com assunto, público, formatos, "
  "estilo e motor padrão, tom, gancho e cuidados. O primeiro já vem pronto: " + M("canais/razoes-para-acreditar.md") + " "
  "(A Bíblia Explica). Para um canal novo, copie " + M("canais/_modelo.md") + " para " + M("canais/<nome>.md") + " e preencha, "
  "ou peça ao Claude \"crie o canal X sobre Y\". No pedido, diga o canal; sem isso, ele usa o padrão do " + M("CLAUDE.md") + ".")
p("O " + M("CLAUDE.md") + " guarda as regras que valem para todos os canais e o Claude lê esse arquivo toda vez. A seção <b>Aprendizados</b> cresce com o tempo: quando você corrigir algo "
  "(\"nunca use a palavra X\", \"ganchos mais curtos\"), peça \"anote isso nos aprendizados do CLAUDE.md\".")
h2("5.5 Músicas")
p("YouTube Studio → <b>Biblioteca de áudio</b> → filtre por clima → baixe as faixas para " + M("musicas/") + ". "
  "Dê nomes que digam o clima, por exemplo " + M("biblico-coral-01.mp3") + ", " + M("infantil-alegre-02.mp3") +
  ". O Claude escolhe a trilha pelo nome e o volume baixa sozinho quando a voz fala.")
h2("5.6 Conferir a instalação")
code("""
.venv/bin/python -c "import faster_whisper, PIL; print('python ok')"
ls fontes                      # deve listar Anton, Cinzel, Montserrat...
claude                         # abre a central; digite /  e veja os comandos produzir-video, ideias-video...
""")
note("Na primeira vez que abrir o " + M("claude") + " nesta pasta, ele pergunta se você confia nela: responda que sim. "
     "Sem isso, o modo automático (" + M("./pipeline.sh") + ") ignora as permissões do projeto.")
h2("5.7 Atualizar a central depois")
p("Quando houver versão nova no GitHub, rode dentro da pasta da central:")
code("""
cd ~/central-videos
git pull
./instalar.sh                  # instala o que for novo; não apaga o seu .env
""")
p("Se o " + M("git pull") + " reclamar que você alterou arquivos (por exemplo, o " + M("CLAUDE.md") + "), guarde as suas mudanças, "
  "atualize e devolva:")
code("""
git stash && git pull && git stash pop
""")
p("O " + M(".env") + ", o " + M("config/") + " e os seus vídeos em " + M("producao/") + " não são afetados pela atualização.")

# ============================ 6 ============================
h1("6. Primeiro vídeo de teste, passo a passo")
p("Faça um Short curto primeiro: é barato e mostra o fluxo inteiro.")
bul(["Abra a central: " + M("cd ~/central-videos && claude") + ".",
     "Digite: " + M("/produzir-video A criação do mundo em 30 segundos biblico short") + ".",
     "O Claude cria a pasta, pesquisa e mostra o roteiro (título, gancho, número de cenas e custo estimado). Responda "
     "\"pode seguir\" ou peça mudanças.",
     "Ele gera as imagens, corta e numera, gera a narração, sincroniza e monta um <b>rascunho</b>. Abra o arquivo indicado "
     "(no Windows, pelo Explorador em " + M("\\\\wsl$") + ") e assista.",
     "Peça ajustes (\"a imagem 4 ficou estranha, refaça\") ou diga \"pode fazer o final\".",
     "Ele monta o vídeo final, a thumbnail e o " + M("revisao.md") + ". Confira tudo.",
     "Para publicar: \"publique como privado\". O Claude Code pede sua confirmação (regra de segurança) e mostra o link.",
     "No YouTube Studio, revise, marque <b>conteúdo alterado ou sintético</b> se houver cenas realistas de IA, e publique ou agende."], num=True)
h2("Como fica a pasta do vídeo")
code("""
producao/2026-12-20-a-criacao-do-mundo-em-30-segundos/
  roteiro.json      fontes.md       revisao.md      creditos.txt
  entrada/          (suas fotos, se usar)
  brutas/           001.png 002.png ...   (imagens originais)
  imagens/          001.png 002.png ... indice.csv   (cortadas e numeradas)
  audio/            001.wav 002.wav ...   (narração por cena)
  clipes/           004.mp4 ...           (Veo ou Pexels)
  narracao.wav      timeline.json         legendas.srt
  rascunho.mp4      video_final.mp4       thumb_base.png   thumb.jpg
""")

# ============================ 7 ============================
h1("7. Uso no dia a dia: comandos e mensagens")
tbl([["Você digita no Claude Code", "O que acontece"],
     [M("/ideias-video") + " ou " + M("/ideias-video milagres de Jesus"), "Pesquisa demanda e sugere 10 ideias com prova (capítulo 8)"],
     [M("/produzir-video tema estilo [short]"), "Produção completa com pausas para aprovar"],
     [M("/usar-minhas-imagens"), "Encaixa, corta e numera as suas fotos"],
     [M("/dublar-video producao/pasta en-US"), "Versão dublada reaproveitando as imagens"],
     [M("/novo-estilo descrição"), "Cria um estilo visual novo"],
     ["\"faça um vídeo sobre X no estilo Y\"", "Mesmo que /produzir-video"],
     ["\"refaça as imagens das cenas 3 e 8 mais escuras\"", "Refaz só essas cenas e remonta"],
     ["\"o ritmo está lento, corte as pausas\"", "Ajusta a pausa do estilo ou o roteiro e remonta"],
     ["\"monte no Remotion\" / \"monte rápido no FFmpeg\"", "Troca o motor de montagem"],
     ["\"faça um Short com o melhor trecho deste vídeo\"", "Novo roteiro 9:16 reaproveitando imagens"],
     ["\"agende para sexta às 18h\"", "Upload privado com publicação agendada"],
     ["\"o que aprendemos com este vídeo? anote no CLAUDE.md\"", "Registra aprendizados para os próximos"]], [7.5, 9])
p("Dica: o Claude Code mostra o que vai fazer antes de cada comando. Os scripts de produção estão liberados; "
  "<b>Veo (caro) e publicação sempre pedem a sua confirmação</b>, e o Claude não consegue ler as suas chaves.")

# ============================ 8 ============================
h1("8. Pesquisa de demanda, títulos e ideias")
p("Três fontes, combinadas pelo comando " + M("/ideias-video") + ":")
bul(["<b>vidIQ</b> (conectado ao Claude): volume de busca, concorrência, vídeos outliers e tendências.",
     "<b>Script de pesquisa</b> (grátis, YouTube Data API): vídeos dos últimos dias ordenados pelo <b>fator outlier</b> "
     "(visualizações ÷ inscritos). Um vídeo com 10x significa que o tema e o título funcionaram muito além do tamanho do canal.",
     "<b>Web:</b> notícias, datas comemorativas e perguntas frequentes."])
code("""
.venv/bin/python scripts/pesquisar_youtube.py "histórias bíblicas" --dias 30
.venv/bin/python scripts/pesquisar_youtube.py "curiosidades da bíblia" --dias 14 --shorts
# relatório salvo em pesquisa/AAAA-MM-DD-termo.md
""")
h2("Como transformar pesquisa em vídeo")
bul(["Escolha temas com outliers recentes em canais do seu tamanho.",
     "Escreva 5 títulos e imagine a thumbnail antes do roteiro. Se nenhum título empolga, troque o tema.",
     "Nunca copie título ou roteiro: a referência só prova que existe demanda. Seu ângulo precisa ser próprio.",
     "Peça: \"compare meus 5 títulos com os vídeos em alta e dê nota\". Com o vidIQ, o Claude também pontua títulos."])

# ============================ 9 ============================
h1("9. Estilos de vídeo")
p("Cada estilo é um arquivo em " + M("estilos/") + " que define o visual das imagens, a voz, o ritmo, as legendas, o movimento e os efeitos.")
tbl([["Estilo", "Visual", "Voz / ritmo", "Legenda"],
     ["realista", "Foto cinematográfica; combina com Pexels", "Documentarista, pausas dramáticas", "Montserrat, destaque amarelo"],
     ["infantil", "Desenho 3D fofo, cores vivas", "Alegre, devagar", "Baloo 2, 3 palavras por vez, rosa"],
     ["biblico", "Pintura clássica, luz dourada", "Reverente, grave", "Cinzel, dourado, vinheta"],
     ["animado", "Cartoon 2D, traço grosso", "Energético, rápido", "Bangers, centro, maiúsculas"],
     ["misterio", "Sombrio, névoa, contraste", "Suspense, voz baixa", "Oswald, vermelho"],
     ["minimalista", "Ilustração limpa, pastel", "Didático", "Inter, fundo claro"]], [2.4, 5, 4.4, 4.7])
h2("Criar ou ajustar um estilo")
p("Peça: " + M("/novo-estilo aquarela suave para histórias de ninar") + ". O Claude cria " + M("estilos/aquarela.json") +
  " (prompts, voz, legenda, efeitos), baixa a fonte se precisar e, com sua autorização, gera 3 imagens de teste. "
  "Os campos estão explicados em " + M("estilos/LEIAME.md") + ".")
h2("Consistência de personagens")
p("Para o mesmo personagem aparecer igual em várias cenas, o roteiro sempre o descreve com as mesmas palavras "
  "(ex.: \"young shepherd David, curly brown hair, beige tunic\"). Para consistência máxima, gere uma imagem de referência do "
  "personagem e use-a como foto sua (capítulo 10) ou anime a partir dela com o Veo.")

# ============================ 10 ============================
h1("10. Imagens: gerar, usar as suas, banco grátis, cortar e numerar")
p("Cada cena do roteiro diz de onde vem a imagem (" + M("fonte_imagem") + "):")
tbl([["Fonte", "Como funciona", "Comando"],
     ["gerar", "Gemini cria a imagem no estilo do vídeo", M(".venv/bin/python scripts/gemini_imagem.py PASTA")],
     ["minha", "Suas fotos/artes em PASTA/entrada/", M("/usar-minhas-imagens")],
     ["pexels", "Vídeo (ou foto com --fotos) real e grátis", M(".venv/bin/python scripts/pexels.py PASTA")]], [2, 6.5, 8])
h2("Cortar, redimensionar e numerar")
code("""
.venv/bin/python scripts/preparar_imagens.py producao/PASTA              # corte centralizado
.venv/bin/python scripts/preparar_imagens.py producao/PASTA --foco topo  # retratos: preserva o rosto
""")
bul(["Suas fotos em " + M("entrada/") + " são ordenadas pelo nome (\"foto 2\" vem antes de \"foto 10\") e encaixadas nas cenas marcadas como \"minha\".",
     "Toda imagem é cortada no formato do vídeo (1920x1080 ou 1080x1920) sem distorcer, e salva como " + M("imagens/001.png") + ", " + M("002.png") + "...",
     M("imagens/indice.csv") + " lista número, origem e o trecho da narração de cada imagem: ótimo para conferir e para editar à mão.",
     "Refazer só algumas: " + M("gemini_imagem.py PASTA --cenas 3,8") + " e depois " + M("preparar_imagens.py PASTA") + "."])

# ============================ 11 ============================
h1("11. Narração, emoção e sincronia")
h2("11.1 Narração com emoção")
p("O " + M("gemini_tts.py") + " narra cena por cena com a voz do estilo e a instrução de interpretação (ex.: \"reverente, grave\"). "
  "A emoção de cada cena (" + M("\"emocao\": \"suspense\"") + ") muda a interpretação. Trocar a voz de um vídeo: "
  "acrescente " + M("\"voz\": \"Charon\"") + " no roteiro. Vozes disponíveis: ai.google.dev/gemini-api/docs/speech-generation.")
h2("11.2 Sincronia: imagem no ritmo da fala")
code("""
.venv/bin/python scripts/alinhar.py producao/PASTA
""")
bul(["Junta as falas com a pausa do estilo em " + M("narracao.wav") + ".",
     "Cada imagem fica na tela <b>exatamente</b> enquanto a sua frase é dita (o tempo vem da duração real do áudio, não de estimativa).",
     "O <b>Whisper</b> (grátis, roda no seu computador) descobre o tempo de cada palavra. A legenda usa a grafia do roteiro, "
     "sem erros de transcrição.",
     "Gera " + M("timeline.json") + " (usado na montagem) e " + M("legendas.srt") + " em blocos curtos, no ritmo da fala."])
note("Na primeira vez o Whisper baixa o modelo (cerca de 500 MB para \"small\"). Em computador fraco, use " +
     M("WHISPER_MODEL=base") + " no .env. Sem Whisper, o script estima os tempos e continua funcionando.")

# ============================ 12 ============================
h1("12. Animação")
tbl([["Nível", "Como", "Custo", "Quando usar"],
     ["Movimento automático", "Zoom e pan lentos em toda imagem (zoom_in, zoom_out, pan_esq, pan_dir, auto)", "Grátis", "Sempre"],
     ["Remotion", "Transições suaves, legenda palavra por palavra animada, vinheta, filtros, barra de progresso", "Grátis*", "Vídeo final caprichado"],
     ["Veo (imagem → vídeo)", "Anima a própria imagem da cena (personagem andando, água correndo)", "Caro", "Gancho e momentos-chave"],
     ["Pexels vídeo", "Clipes reais prontos", "Grátis", "Estilo realista"]], [3, 7.4, 1.8, 4.3])
p("* Remotion: grátis para pessoas físicas e empresas pequenas (até 3 pessoas); empresas maiores precisam de licença (remotion.dev/license).")
code("""
.venv/bin/python scripts/animar.py producao/PASTA       # cenas com "animar": true (pede confirmação)
.venv/bin/python scripts/alinhar.py producao/PASTA      # inclui os clipes novos na linha do tempo
""")
h2("Ver e ajustar o visual no Remotion Studio")
code("""
cd remotion && npm run studio       # abre o editor no navegador (http://localhost:3000)
""")
p("O visual fica em " + M("remotion/src/Video.tsx") + ". Peça ao Claude: \"no Remotion, faça a legenda pular mais\" ou "
  "\"acrescente um título animado nos 3 primeiros segundos\": ele edita o código e você confere no Studio.")

# ============================ 13 ============================
h1("13. Montagem final, música e Shorts")
tbl([["Motor", "Comando", "Velocidade", "Resultado"],
     ["FFmpeg", M("scripts/montar.py PASTA"), "Rápido (cerca de 1x a duração)", "Movimento, legendas do estilo, música; cortes secos"],
     ["Remotion", M("scripts/render_remotion.py PASTA"), "2 a 4x a duração", "Tudo do FFmpeg + transições, legendas animadas, efeitos"]], [2.2, 5.6, 3.6, 5.1])
code("""
.venv/bin/python scripts/montar.py producao/PASTA --rascunho        # 720p rápido, para conferir ritmo
.venv/bin/python scripts/render_remotion.py producao/PASTA --rascunho
.venv/bin/python scripts/montar.py producao/PASTA --sem-legenda     # sem legenda gravada (envie o .srt)
""")
bul(["<b>Música:</b> no roteiro, " + M("\"musica\": \"biblico-coral-01.mp3\"") + " e " + M("\"musica_volume\": 0.12") +
     ". A música baixa sozinha enquanto a voz fala (ducking).",
     "<b>Shorts:</b> " + M("\"formato\": \"9:16\"") + ". Imagens, legendas (maiores e mais altas) e Remotion se ajustam. Até 60 s "
     "vira Short automaticamente no YouTube (até 3 min é aceito, mas Shorts curtos performam melhor).",
     "<b>Vídeo longo:</b> 60 a 90 cenas para 8 a 10 minutos. Monte rascunho primeiro: é muito mais barato corrigir antes do final."])

# ============================ 14 ============================
h1("14. Dublagem em outros idiomas")
code("""
/dublar-video producao/2026-12-20-davi-e-golias en-US
""")
bul(["Cria " + M("producao/...-en") + " com as mesmas imagens, traduz narração, título, descrição e thumbnail.",
     "Gera a narração no idioma novo, sincroniza, monta e cria a thumbnail.",
     "<b>Publicar:</b> como vídeo separado (ou canal separado por idioma), ou como <b>faixa de áudio extra</b> no mesmo vídeo "
     "(YouTube Studio → Idiomas, disponível para parte dos canais).",
     "<b>Com a sua voz:</b> ElevenLabs (pago) clona a voz e dubla vídeos prontos. Peça ao Claude para integrar a API "
     "do ElevenLabs usando a sua chave do .env."])

# ============================ 15 ============================
h1("15. Thumbnail, SEO e publicação")
h2("Thumbnail")
code("""
.venv/bin/python scripts/thumbnail.py producao/PASTA                  # texto à esquerda
.venv/bin/python scripts/thumbnail.py producao/PASTA --lado direita
""")
p("A base vem do Gemini (" + M("thumbnail.prompt") + " do roteiro) e o texto (" + M("thumbnail.texto") +
  ", 3 a 5 palavras) entra em fonte Anton com contorno e a última linha na cor do estilo. Peça variações: "
  "\"faça 3 thumbnails diferentes e compare\". Com o vidIQ, o Claude também pontua thumbnails.")
h2("SEO")
p("O " + M("revisao.md") + " traz títulos alternativos, descrição com <b>capítulos</b> (tempos reais do " + M("timeline.json") +
  "), tags e um comentário para fixar. Use o vidIQ para confirmar palavras-chave.")
h2("Publicação")
code("""
.venv/bin/python scripts/youtube_upload.py producao/PASTA                                   # privado
.venv/bin/python scripts/youtube_upload.py producao/PASTA --agendar 2026-12-26T18:00:00-03:00
.venv/bin/python scripts/youtube_upload.py producao/PASTA --legendas                        # envia o .srt
""")
p("No Claude Code basta dizer \"publique\" ou \"agende para sexta às 18h\". Ele pede confirmação antes.")

# ============================ 16 ============================
h1("16. Edição manual (DaVinci Resolve ou CapCut)")
p("Quando quiser um toque manual, tudo já está organizado e numerado:")
bul(["Importe " + M("imagens/") + " (001, 002... já em ordem), " + M("narracao.wav") + " e a música.",
     "Use " + M("imagens/indice.csv") + " e " + M("timeline.json") + " (início e fim de cada cena) para posicionar.",
     "Importe " + M("legendas.srt") + " como legenda (DaVinci: Arquivo → Importar → Legenda; CapCut: Legendas → Importar).",
     "Ou simplesmente abra o " + M("video_final.mp4") + " e faça só os retoques."])

# ============================ 17 ============================
h1("17. Automação total: pipeline, n8n, Docker, GitHub e celular")
h2("17.1 Pipeline sem pausas")
code("""
./pipeline.sh "A arca de Noé" biblico-amigavel 9:16 remotion razoes-para-acreditar
./pipeline.sh "5 curiosidades sobre o Egito" realista 16:9 ffmpeg
""")
p("Para produzir vários de uma vez, crie " + M("temas.txt") + " (um por linha) e rode:")
code("""
while IFS= read -r tema; do ./pipeline.sh "$tema" biblico 9:16 ffmpeg; done < temas.txt
""")
h2("17.2 Pedir pelo celular")
p("Ative o <b>Remote Control</b> do Claude Code no computador da central (no app Claude para computador: Configurações → Claude Code → "
  "Remote Control, ou o comando " + M("claude remote-control") + " no terminal) e converse pelo app Claude no celular. "
  "O trabalho roda no seu computador, que precisa estar ligado.")
h2("17.3 n8n: pedidos por e-mail e agendamento (opcional)")
code("""
cd ~/central-videos
NODES_EXCLUDE="[]" npx n8n          # painel em http://localhost:5678
""")
bul(["No painel: Workflows → Import from File → importe os dois arquivos de " + M("n8n/") + ".",
     "Nos nós \"Dados do pedido\" e \"Ler resposta\", troque " + M("/home/SEU_USUARIO/central-videos") + " pelo caminho real (" + M("pwd") + ").",
     "Conecte a conta Google nos nós de Gmail e Google Drive e ative os fluxos.",
     "Assunto do e-mail: " + M("VIDEO: tema | estilo | formato | motor") + ". Você recebe " + M("REVISAR:") + " com o link; responda "
     + M("APROVADO") + " para publicar (privado) ou descreva ajustes."])
note(M("NODES_EXCLUDE=\"[]\"") + " libera o nó que roda comandos no seu computador. Não deixe esse n8n acessível pela internet. "
     "O " + M("docker-compose.yml") + " sobe o n8n no Docker, mas dentro do Docker ele não enxerga o Python e o Claude Code do "
     "seu computador: use Docker só se trocar os nós Execute Command por nós SSH.")
h2("17.4 GitHub Actions: produzir na nuvem")
bul(["Envie o projeto para o GitHub (capítulo 4.8).",
     "No repositório: Settings → Secrets and variables → Actions → crie " + M("CLAUDE_CODE_OAUTH_TOKEN") + ", " +
     M("GEMINI_API_KEY") + " e " + M("PEXELS_API_KEY") + ".",
     "Actions → <b>Produzir vídeo</b> → Run workflow → informe tema, estilo, formato e motor.",
     "No fim, baixe o vídeo em <b>Artifacts</b>. Publique pelo seu computador."], num=True)

# ============================ 18 ============================
h1("18. Rotina profissional semanal")
tbl([["Dia", "O que fazer", "Comando / pedido"],
     ["Segunda", "Pesquisa e escolha de 2 vídeos + 5 Shorts", M("/ideias-video") + " e \"monte o calendário da semana\""],
     ["Terça", "Roteiros e títulos/thumbnails", M("/produzir-video ...") + " até a aprovação do roteiro"],
     ["Quarta", "Produção e rascunhos", "\"continue os vídeos aprovados até o rascunho\""],
     ["Quinta", "Revisão, ajustes, versões finais", "\"refaça cena X\", \"monte no Remotion\""],
     ["Sexta", "Agendar a semana seguinte", "\"agende os vídeos para terça e sexta às 18h\""],
     ["48 h após publicar", "Analisar resultados", "\"analise retenção e CTR do último vídeo com o vidIQ e anote os aprendizados\""]],
    [2.6, 5.8, 8.1])
p("Os aprendizados vão para o " + M("CLAUDE.md") + ": a cada semana o roteiro, o ritmo e as thumbnails ficam mais ajustados ao seu público.")

# ============================ 19 ============================
h1("19. Regras do YouTube, custos e segurança")
h2("Regras que protegem o canal e a monetização")
bul(["<b>Conteúdo inautêntico ou repetitivo:</b> canais com vídeos produzidos em massa, quase iguais e sem valor próprio "
     "não são monetizados. Varie formatos, traga pesquisa, opinião e uma voz própria, e revise cada vídeo. A central foi "
     "desenhada com revisão humana por esse motivo.",
     "<b>Conteúdo sintético:</b> marque no YouTube Studio quando o vídeo mostrar pessoas, lugares ou eventos realistas criados por IA.",
     "<b>Conteúdo para crianças:</b> marque \"feito para crianças\" (" + M("\"para_criancas\": true") + ") quando for o caso; "
     "comentários e alguns anúncios são desativados por lei.",
     "<b>Direitos autorais:</b> use músicas da Biblioteca de Áudio, imagens geradas, suas ou do Pexels. Nada de trechos de filmes ou de outros canais.",
     "<b>Temas religiosos e históricos:</b> cite as fontes (livro e capítulo) e evite apresentar suposições como fato."])
h2("Controle de custos")
bul(["Orçamento com alerta no Google Cloud (capítulo 4.1).",
     "Rascunho antes do final; " + M("--cenas") + " para refazer só o necessário.",
     "Veo em no máximo 10% das cenas; Pexels para imagens reais grátis.",
     "Shorts primeiro para validar temas; vídeo longo só nos temas que responderem bem."])
h2("Segurança")
bul(["Chaves só no " + M(".env") + "; o Claude Code está proibido de lê-lo; " + M(".gitignore") + " impede envio ao GitHub.",
     "Repositório privado. Vídeos sempre sobem como privados.",
     "n8n só no seu computador (localhost). Chave vazada: revogue e crie outra imediatamente."])

# ============================ 20 ============================
h1("20. Problemas comuns e soluções")
tbl([["Problema", "Causa provável", "Solução"],
     ["API_KEY_SERVICE_BLOCKED", "Chave restrita sem a Generative Language API", "Capítulo 4.2"],
     ["404 model not found (Gemini)", "Nome de modelo mudou ou não liberado (Veo exige faturamento)", "Rode scripts/listar_modelos.py e troque o nome no .env"],
     ["429 / quota exceeded", "Limite de uso", "O script espera e tenta de novo; ative faturamento ou aguarde"],
     ["Erro de faturamento no Veo", "Projeto sem faturamento", "Capítulo 4.1"],
     ["Whisper lento", "Computador sem placa de vídeo", "WHISPER_MODEL=base no .env"],
     ["Whisper não baixa o modelo", "Rede/firewall", "Tente outra rede; sem ele a central estima os tempos"],
     ["Remotion: biblioteca faltando (WSL)", "Faltam bibliotecas do navegador", "Comando do capítulo 3.1"],
     ["Remotion: fonte não encontrada", "Fontes não baixadas", M(".venv/bin/python scripts/baixar_fontes.py")],
     ["Legenda com fonte errada (FFmpeg)", "Fonte não está em fontes/", "Rode baixar_fontes.py"],
     ["\"Cenas sem imagem nem clipe\"", "Imagem não gerada ou foto faltando", "Rode gemini_imagem.py --cenas N ou coloque a foto"],
     ["Vídeo travado como privado", "Projeto da API não auditado", "Publique pelo YouTube Studio"],
     ["Thumbnail não aplicada", "Canal não verificado", "youtube.com/verify"],
     ["Claude Code pede permissão toda hora", "Comando fora do settings.json", "\"adicione esse comando às permissões\""],
     ["Comando /produzir-video não aparece", "Claude Code aberto fora da pasta", M("cd ~/central-videos && claude")],
     ["n8n sem o nó Execute Command", "Nó desativado ou n8n Cloud", M("NODES_EXCLUDE=\"[]\" npx n8n")]], [4.6, 5.2, 6.7])
p("Para qualquer outro erro: copie a mensagem e diga ao Claude Code \"deu este erro, resolva\". Ele lê os scripts, "
  "entende o problema e corrige (sem acessar as suas chaves).")
h2("Glossário rápido")
tbl([["Termo", "Significado"],
     ["Terminal", "Janela onde você digita comandos (no Windows, o Ubuntu do WSL)"],
     ["API / chave de API", "Porta de acesso a um serviço; a chave identifica você e cobra o uso"],
     ["Skill", "Manual que o Claude Code segue; vira um comando /nome"],
     ["Pipeline", "Sequência automática de etapas"],
     ["Render", "Gerar o arquivo de vídeo final"],
     ["Outlier", "Vídeo que teve muito mais views do que o tamanho do canal sugere"],
     ["Ducking", "Abaixar a música automaticamente quando a voz fala"],
     ["Ken Burns", "Zoom e pan lentos sobre imagem estática"]], [4, 12.5])

# ============================ ANEXO ============================
h1("Anexo: código completo do projeto")
p("O mesmo conteúdo do repositório no GitHub. Linhas longas continuam na linha seguinte, marcadas com ↪.")
arquivos = (["CLAUDE.md", "canais/razoes-para-acreditar.md", "canais/_modelo.md", ".env.example", ".claude/settings.json", "pipeline.sh", "instalar.sh", "requirements.txt"]
            + [f".claude/skills/{s}/SKILL.md" for s in ("produzir-video", "roteiro", "ideias-video", "usar-minhas-imagens",
                                                         "dublar-video", "novo-estilo")]
            + ["estilos/biblico.json"]
            + [f"scripts/{n}" for n in ("comum.py", "novo_video.py", "gemini_imagem.py", "pexels.py", "preparar_imagens.py",
                                        "gemini_tts.py", "alinhar.py", "animar.py", "montar.py", "render_remotion.py",
                                        "thumbnail.py", "baixar_fontes.py", "pesquisar_youtube.py", "clonar_idioma.py",
                                        "youtube_upload.py", "listar_modelos.py")]
            + ["remotion/package.json", "remotion/src/Root.tsx", "remotion/src/temas.ts", "remotion/src/Video.tsx"])
for a in arquivos:
    h3(a)
    story.append(Preformatted(wrap((RAIZ / a).read_text(encoding="utf-8").rstrip(), 118), S["codep"]))


def rodape(c, d):
    c.saveState(); c.setFont("DV", 8); c.setFillColor(colors.HexColor("#9CA3AF"))
    c.drawString(2 * cm, 1.2 * cm, "Central de produção de vídeos com Claude Code · v2.1")
    c.drawRightString(A4[0] - 2 * cm, 1.2 * cm, f"página {d.page}"); c.restoreState()


SimpleDocTemplate(str(RAIZ / "guia-central-videos-claude.pdf"), pagesize=A4, leftMargin=2 * cm, rightMargin=2 * cm,
                  topMargin=1.8 * cm, bottomMargin=2 * cm, title="Central de produção de vídeos com Claude Code (v2.1)",
                  author="Claude").build(story, onFirstPage=lambda c, d: None, onLaterPages=rodape)
print("ok")
