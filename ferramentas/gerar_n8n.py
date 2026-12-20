import json, uuid
OUT = str(__import__("pathlib").Path(__file__).resolve().parent.parent / "n8n") + "/"
ESC = lambda e: "{{ (" + e + ").replace(/'/g, \"'\\\\''\") }}"   # aspas seguras para o shell

def node(name, typ, ver, params, x, y=300, **extra):
    n = {"id": str(uuid.uuid4()), "name": name, "type": typ, "typeVersion": ver,
         "position": [x, y], "parameters": params}
    n.update(extra); return n

def conn(pairs):
    c = {}
    for a, b, *o in pairs:
        out = o[0] if o else 0
        c.setdefault(a, {"main": []})
        while len(c[a]["main"]) <= out: c[a]["main"].append([])
        c[a]["main"][out].append({"node": b, "type": "main", "index": 0})
    return c

def setnode(name, fields, x, y=300):
    return node(name, "n8n-nodes-base.set", 3.4, {"assignments": {"assignments": [
        {"id": str(uuid.uuid4()), "name": k, "value": v, "type": "string"} for k, v in fields]},
        "options": {}}, x, y)

def gmail_trigger(name, q, x):
    return node(name, "n8n-nodes-base.gmailTrigger", 1.2, {
        "pollTimes": {"item": [{"mode": "everyX", "value": 5, "unit": "minutes"}]},
        "simple": False, "filters": {"q": q}, "options": {}}, x)

def cmd(name, command, x, y=300, **extra):
    return node(name, "n8n-nodes-base.executeCommand", 1, {"command": command}, x, y, **extra)

def send(name, to, subject, message, x, y=300):
    return node(name, "n8n-nodes-base.gmail", 2.1, {"sendTo": to, "subject": subject,
        "emailType": "text", "message": message, "options": {"appendAttribution": False}}, x, y)

def ler_video(name, x, y=300):
    return node(name, "n8n-nodes-base.readWriteFile", 1, {"operation": "read",
        "fileSelector": "={{ $json.central }}/{{ $json.pasta }}/video_final.mp4", "options": {}}, x, y)

def drive(name, x, y=300):
    return node(name, "n8n-nodes-base.googleDrive", 3, {
        "name": "={{ $json.pasta.split('/').pop() }}.mp4",
        "driveId": {"__rl": True, "mode": "list", "value": "My Drive"},
        "folderId": {"__rl": True, "mode": "list", "value": "root", "cachedResultName": "/ (Root folder)"},
        "options": {}}, x, y)

CENTRAL = "/home/SEU_USUARIO/central-videos"
MSG_REVISAO = ("=Vídeo pronto para revisão.\n\n"
    "Pasta: {{ $('Dados do vídeo').item.json.pasta }}\n"
    "Vídeo: https://drive.google.com/file/d/{{ $json.id }}/view\n\n"
    "{{ $('Título e revisão').item.json.stdout }}\n\n"
    "------------------------------\n"
    "Para publicar: responda este e-mail com a primeira linha só com a palavra que libera a publicação (APROVADO).\n"
    "Para ajustar: responda descrevendo as mudanças.")
RESUMO = ("=cd {{ $json.central }} && python3 -c \"import json;print('Título: '+json.load(open('{{ $json.pasta }}/roteiro.json',encoding='utf-8'))['titulo'])\""
          " && echo && cat {{ $json.pasta }}/revisao.md 2>/dev/null || true")

# ---------- Fluxo 1 ----------
n1 = [
    gmail_trigger("Pedido por e-mail", 'subject:"VIDEO:" is:unread', 0),
    setnode("Dados do pedido", [
        ("central", CENTRAL),
        ("tema", "={{ $json.subject.replace(/^.*?VIDEO:\\s*/i, '').split('|')[0].trim() }}"),
        ("estilo", "={{ ($json.subject.split('|')[1] || 'realista').trim() }}"),
        ("formato", "={{ ($json.subject.split('|')[2] || '16:9').trim() }}"),
        ("motor", "={{ ($json.subject.split('|')[3] || 'ffmpeg').trim() }}"),
        ("email", "={{ $json.from.value[0].address }}")], 220),
    cmd("Produzir vídeo", "=cd {{ $json.central }} && ./pipeline.sh '" + ESC("$json.tema") +
        "' '{{ $json.estilo }}' '{{ $json.formato }}' '{{ $json.motor }}' > producao/ultimo.log 2>&1 && tail -1 producao/ultimo.log", 440,
        onError="continueErrorOutput"),
    setnode("Dados do vídeo", [
        ("central", "={{ $('Dados do pedido').item.json.central }}"),
        ("tema", "={{ $('Dados do pedido').item.json.tema }}"),
        ("email", "={{ $('Dados do pedido').item.json.email }}"),
        ("pasta", "={{ $json.stdout.trim().split('\\n').pop() }}")], 660),
    cmd("Título e revisão", RESUMO, 880),
    node("Repassar dados", "n8n-nodes-base.set", 3.4, {"mode": "raw",
        "jsonOutput": "={{ $('Dados do vídeo').item.json }}", "options": {}}, 1100),
    ler_video("Ler vídeo", 1320),
    drive("Enviar ao Drive", 1540),
    send("E-mail de revisão", "={{ $('Dados do vídeo').item.json.email }}",
         "=REVISAR: {{ $('Dados do vídeo').item.json.tema }}", MSG_REVISAO, 1760),
    send("Avisar falha", "={{ $('Dados do pedido').item.json.email }}",
         "=FALHOU: {{ $('Dados do pedido').item.json.tema }}",
         "=A produção falhou. Veja o arquivo producao/ultimo.log na central.\n\n{{ $json.error ? JSON.stringify($json.error).slice(0, 1500) : '' }}",
         660, 520),
]
w1 = {"name": "Central de vídeos 1 - Pedido e produção", "nodes": n1, "settings": {"executionOrder": "v1"},
      "connections": conn([("Pedido por e-mail", "Dados do pedido"), ("Dados do pedido", "Produzir vídeo"),
          ("Produzir vídeo", "Dados do vídeo", 0), ("Produzir vídeo", "Avisar falha", 1),
          ("Dados do vídeo", "Título e revisão"), ("Título e revisão", "Repassar dados"),
          ("Repassar dados", "Ler vídeo"), ("Ler vídeo", "Enviar ao Drive"),
          ("Enviar ao Drive", "E-mail de revisão")])}

# ---------- Fluxo 2 ----------
AJUSTE = ("=cd {{ $json.central }} && claude -p 'Aplique estes ajustes ao vídeo da pasta "
          "{{ $json.pasta }}, seguindo o passo 13 da skill produzir-video (refaça só as cenas afetadas com --cenas, depois "
          "preparar_imagens, alinhar e a mesma montagem usada antes; não publique). Ajustes pedidos: " + ESC("$json.pedido") +
          " . No fim, atualize revisao.md com um resumo do que mudou.' "
          "--allowedTools 'Read,Write,Edit,Bash(.venv/bin/python scripts/*)' > {{ $json.pasta }}/log_ajuste.txt 2>&1")
n2 = [
    gmail_trigger("Resposta de revisão", 'subject:"REVISAR:" is:unread', 0),
    node("É uma resposta?", "n8n-nodes-base.if", 2.2, {"conditions": {
        "options": {"caseSensitive": False, "leftValue": "", "typeValidation": "loose", "version": 2},
        "combinator": "and", "conditions": [{"id": str(uuid.uuid4()),
            "leftValue": "={{ /^(re|res)\\s*:/i.test($json.subject) && /Pasta: producao\\//.test($json.text || '') }}",
            "rightValue": "", "operator": {"type": "boolean", "operation": "true", "singleValue": True}}]},
        "looseTypeValidation": True, "options": {}}, 220),
    setnode("Ler resposta", [
        ("central", CENTRAL),
        ("email", "={{ $json.from.value[0].address }}"),
        ("messageId", "={{ $json.id }}"),
        ("tema", "={{ $json.subject.replace(/^.*?REVISAR:\\s*/i, '').trim() }}"),
        ("pasta", "={{ ($json.text.match(/Pasta: (producao\\/[^\\s>]+)/) || [])[1] }}"),
        ("pedido", "={{ $json.text.split(/\\n\\s*(On |Em |Le |El ).{0,200}(wrote|escreveu)/)[0].replace(/\\n>.*$/gm, '').trim() }}"),
        ("aprovado", "={{ /^\\s*aprovad[oa]\\b/i.test($json.text) ? 'sim' : 'nao' }}")], 440),
    node("Aprovado?", "n8n-nodes-base.if", 2.2, {"conditions": {
        "options": {"caseSensitive": True, "leftValue": "", "typeValidation": "strict", "version": 2},
        "combinator": "and", "conditions": [{"id": str(uuid.uuid4()), "leftValue": "={{ $json.aprovado }}",
            "rightValue": "sim", "operator": {"type": "string", "operation": "equals"}}]}, "options": {}}, 660),
    cmd("Publicar no YouTube", "=cd {{ $json.central }} && .venv/bin/python scripts/youtube_upload.py "
        "'{{ $json.pasta }}' > {{ $json.pasta }}/log_upload.txt 2>&1 && tail -1 {{ $json.pasta }}/log_upload.txt",
        880, 200, onError="continueRegularOutput"),
    node("Confirmar publicação", "n8n-nodes-base.gmail", 2.1, {"operation": "reply",
        "messageId": "={{ $('Ler resposta').item.json.messageId }}", "emailType": "text",
        "message": "={{ $json.stdout ? $json.stdout : 'O upload falhou. Veja ' + $('Ler resposta').item.json.pasta + '/log_upload.txt' }}",
        "options": {"appendAttribution": False}}, 1100, 200),
    cmd("Aplicar ajustes (Claude Code)", AJUSTE, 880, 420),
    node("Repassar dados", "n8n-nodes-base.set", 3.4, {"mode": "raw",
        "jsonOutput": "={{ $('Ler resposta').item.json }}", "options": {}}, 1100, 420),
    ler_video("Ler vídeo", 1320, 420),
    drive("Enviar ao Drive", 1540, 420),
    send("Nova revisão", "={{ $('Ler resposta').item.json.email }}",
         "=REVISAR: {{ $('Ler resposta').item.json.tema }} (ajustado)",
         "=Ajustes aplicados.\n\nPasta: {{ $('Ler resposta').item.json.pasta }}\n"
         "Vídeo: https://drive.google.com/file/d/{{ $json.id }}/view\n\n"
         "------------------------------\nPara publicar: responda com a primeira linha só com a palavra APROVADO.\n"
         "Para ajustar de novo: responda descrevendo as mudanças.", 1760, 420),
]
w2 = {"name": "Central de vídeos 2 - Aprovação e publicação", "nodes": n2, "settings": {"executionOrder": "v1"},
      "connections": conn([("Resposta de revisão", "É uma resposta?"), ("É uma resposta?", "Ler resposta", 0),
          ("Ler resposta", "Aprovado?"), ("Aprovado?", "Publicar no YouTube", 0),
          ("Aprovado?", "Aplicar ajustes (Claude Code)", 1), ("Publicar no YouTube", "Confirmar publicação"),
          ("Aplicar ajustes (Claude Code)", "Repassar dados"), ("Repassar dados", "Ler vídeo"),
          ("Ler vídeo", "Enviar ao Drive"), ("Enviar ao Drive", "Nova revisão")])}

for f, w in [("1-pedido-e-producao.json", w1), ("2-aprovacao-e-publicacao.json", w2)]:
    json.dump(w, open(OUT + f, "w", encoding="utf-8"), ensure_ascii=False, indent=2)
print("ok")
