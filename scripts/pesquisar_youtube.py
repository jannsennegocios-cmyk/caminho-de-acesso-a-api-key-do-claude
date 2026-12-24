"""Pesquisa vídeos em alta no YouTube para um assunto, com a chave grátis da YouTube Data API.
Mostra visualizações, views por dia e o "fator outlier" (views ÷ inscritos do canal):
acima de 1 = o vídeo foi muito além do tamanho do canal, sinal de tema/título com demanda.
Uso: python scripts/pesquisar_youtube.py "histórias bíblicas" [--dias 30] [--max 25] [--shorts] [--regiao BR]
Custo de cota: cerca de 100 unidades por pesquisa (a cota grátis diária é 10.000)."""
import datetime as dt, re
from comum import *

if len(sys.argv) < 2:
    sys.exit(__doc__)
termo = sys.argv[1]
opc = lambda k, p: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else p
dias, maximo, regiao = int(opc("--dias", 30)), int(opc("--max", 25)), opc("--regiao", "BR")
CHAVE = env("YOUTUBE_API_KEY")
if CHAVE == "injetada-pela-rede":
    CHAVE = None   # na nuvem a rede põe a chave real no cabeçalho; um "key" falso no endereço faria o Google recusar
API = "https://www.googleapis.com/youtube/v3"
desde = (dt.datetime.utcnow() - dt.timedelta(days=dias)).strftime("%Y-%m-%dT%H:%M:%SZ")

busca = requests.get(f"{API}/search", timeout=60, params={
    "key": CHAVE, "q": termo, "part": "id", "type": "video", "order": "viewCount", "maxResults": maximo,
    "publishedAfter": desde, "regionCode": regiao, "relevanceLanguage": "pt",
    "videoDuration": "short" if "--shorts" in sys.argv else "any"}).json()
if "error" in busca:
    sys.exit(f"Erro da YouTube API: {busca['error']['message']}")
ids = [i["id"]["videoId"] for i in busca.get("items", [])]
if not ids:
    sys.exit("Nada encontrado.")
videos = requests.get(f"{API}/videos", timeout=60, params={
    "key": CHAVE, "id": ",".join(ids), "part": "snippet,statistics,contentDetails"}).json()["items"]
canais_ids = list({v["snippet"]["channelId"] for v in videos})
canais = {c["id"]: int(c["statistics"].get("subscriberCount", 0) or 0) for c in requests.get(
    f"{API}/channels", timeout=60, params={"key": CHAVE, "id": ",".join(canais_ids), "part": "statistics"}).json()["items"]}


def minutos(iso):
    h, m, s = (int(x) if x else 0 for x in re.match(r"PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?", iso).groups())
    return h * 60 + m + s / 60


linhas = []
for v in videos:
    views = int(v["statistics"].get("viewCount", 0))
    publicado = dt.datetime.strptime(v["snippet"]["publishedAt"][:19], "%Y-%m-%dT%H:%M:%S")
    idade = max((dt.datetime.utcnow() - publicado).days, 1)
    inscritos = canais.get(v["snippet"]["channelId"], 0)
    linhas.append({"titulo": v["snippet"]["title"], "canal": v["snippet"]["channelTitle"], "views": views,
                   "views_dia": views // idade, "inscritos": inscritos,
                   "outlier": round(views / inscritos, 1) if inscritos else 0,
                   "min": round(minutos(v["contentDetails"]["duration"]), 1),
                   "url": f"https://youtu.be/{v['id']}"})
linhas.sort(key=lambda l: l["outlier"], reverse=True)

md = [f"# Pesquisa: {termo} (últimos {dias} dias, {dt.date.today()})", "",
      "| Outlier | Views | Views/dia | Inscritos | Min | Título | Canal |", "|---|---|---|---|---|---|---|"]
md += [f"| {l['outlier']}x | {l['views']:,} | {l['views_dia']:,} | {l['inscritos']:,} | {l['min']} | "
       f"[{l['titulo'].replace('|', '/')}]({l['url']}) | {l['canal']} |" for l in linhas]
(RAIZ / "pesquisa").mkdir(exist_ok=True)
nome = re.sub(r"[^a-z0-9]+", "-", termo.lower()).strip("-")
arq = RAIZ / "pesquisa" / f"{dt.date.today()}-{nome}.md"
arq.write_text("\n".join(md), encoding="utf-8")
salvar_json(arq.with_suffix(".json"), linhas)
print("\n".join(md[:14]))
print(f"\nCompleto em {arq}")
