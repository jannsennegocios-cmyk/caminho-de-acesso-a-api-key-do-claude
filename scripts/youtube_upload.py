"""Envia o vídeo ao YouTube como PRIVADO (ou agendado), com thumbnail e, opcionalmente, legendas.
Primeira vez: abre o navegador para você autorizar o canal (o token fica em config/token-<canal>.json).
Uso: python scripts/youtube_upload.py producao/<pasta> [--video arquivo.mp4] [--agendar 2026-12-24T18:00:00-03:00] [--legendas]
--legendas envia o legendas.srt como faixa de legenda (custa cota extra da API)."""
from google_auth_oauthlib.flow import InstalledAppFlow
from google.oauth2.credentials import Credentials
from google.auth.transport.requests import Request
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from comum import *

ESCOPOS = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]
_canal = ler_roteiro(pasta_do_video()).get("canal") if len(sys.argv) > 1 else None
# Um token por canal: cada canal do YouTube é autorizado uma vez (config/token-<canal>.json).
TOKEN = RAIZ / "config" / (f"token-{_canal}.json" if _canal else "token.json")
SEGREDO = RAIZ / "config" / "client_secret.json"


def credenciais():
    cred = Credentials.from_authorized_user_file(str(TOKEN), ESCOPOS) if TOKEN.exists() else None
    if cred and cred.expired and cred.refresh_token:
        cred.refresh(Request())
    if not cred or not cred.valid:
        if not SEGREDO.exists():
            sys.exit("Falta config/client_secret.json (veja o capítulo de chaves do guia).")
        cred = InstalledAppFlow.from_client_secrets_file(str(SEGREDO), ESCOPOS).run_local_server(port=0)
    TOKEN.write_text(cred.to_json())
    return cred


pasta = pasta_do_video()
rot = ler_roteiro(pasta)
opc = lambda k: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else None
video = pasta / (opc("--video") or "video_final.mp4")
if not video.exists():
    sys.exit(f"Vídeo não encontrado: {video}")
descricao = rot.get("descricao", "")
if (pasta / "creditos.txt").exists():
    descricao += "\n\nCréditos de imagens/vídeos:\n" + (pasta / "creditos.txt").read_text(encoding="utf-8")
status = {"privacyStatus": "private", "selfDeclaredMadeForKids": rot.get("para_criancas", False)}
if opc("--agendar"):
    status["publishAt"] = opc("--agendar")   # precisa ser privado; o YouTube publica sozinho na data
corpo = {"snippet": {"title": rot["titulo"][:100], "description": descricao[:4900], "tags": rot.get("tags", [])[:30],
                     "categoryId": str(rot.get("categoria", 27)), "defaultLanguage": rot.get("idioma", "pt-BR"),
                     "defaultAudioLanguage": rot.get("idioma", "pt-BR")}, "status": status}

yt = build("youtube", "v3", credentials=credenciais())
req = yt.videos().insert(part="snippet,status", body=corpo,
                         media_body=MediaFileUpload(str(video), chunksize=8 * 1024 * 1024, resumable=True))
resp = None
while resp is None:
    progresso, resp = req.next_chunk()
    if progresso:
        print(f"enviando... {int(progresso.progress() * 100)}%")
vid = resp["id"]
for thumb in (pasta / "thumb.jpg", pasta / "thumb.png"):
    if thumb.exists():
        try:
            yt.thumbnails().set(videoId=vid, media_body=MediaFileUpload(str(thumb))).execute()
        except Exception as e:
            print("Thumbnail não aplicada (o canal precisa ser verificado em youtube.com/verify):", e)
        break
if "--legendas" in sys.argv and (pasta / "legendas.srt").exists():
    yt.captions().insert(part="snippet", body={"snippet": {"videoId": vid, "language": rot.get("idioma", "pt-BR")[:2],
                         "name": "Português", "isDraft": False}},
                         media_body=MediaFileUpload(str(pasta / "legendas.srt"))).execute()
(pasta / "publicado.txt").write_text(f"https://youtu.be/{vid}\n")
print(f"Enviado como {'agendado' if opc('--agendar') else 'privado'}: https://youtu.be/{vid}")
print("Antes de tornar público: no YouTube Studio, marque 'conteúdo alterado ou sintético' se houver cenas realistas feitas por IA.")
