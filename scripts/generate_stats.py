"""Generate local GitHub profile SVGs. Python standard library only."""
import argparse
from collections import Counter
from datetime import datetime, timezone
from html import escape
import json
import os
from pathlib import Path
from urllib.parse import quote
from urllib.request import Request, urlopen
from urllib.error import HTTPError, URLError
import xml.etree.ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
API = "https://api.github.com"
THEMES = {
    "dark": dict(bg="#101923", panel="#172432", line="#304258", fg="#e8eff8", muted="#a6b7ca", accent="#79b8ff", track="#27394c"),
    "light": dict(bg="#f6f9fd", panel="#ffffff", line="#d4dfea", fg="#172b43", muted="#50677d", accent="#175bb4", track="#dee8f3"),
}
COLORS = {"JavaScript":"#eab308","Python":"#3776ab","HTML":"#e34c26","CSS":"#7952b3","TypeScript":"#3178c6","Shell":"#7ca43c","PowerShell":"#4169e1","C#":"#6d49a8","Java":"#b07219","TSQL":"#cc2927","SQL":"#cc2927"}
PALETTE = ["#2a97a8","#a855f7","#e07a42","#cf527d","#5985cf","#8093a4"]

def request(path, token, payload=None):
    headers = {"Accept":"application/vnd.github+json","User-Agent":"marioriquee-profile-workflow"}
    if token:
        headers["Authorization"] = "Bearer " + token
    if payload is not None:
        headers["Content-Type"] = "application/json"
    req = Request(API + path, headers=headers, data=None if payload is None else json.dumps(payload).encode())
    with urlopen(req, timeout=35) as response:
        return json.load(response)

def collect(user, token):
    user_path = quote(user, safe="")
    profile = request("/users/" + user_path, token)
    repos = []
    for page in range(1, 101):
        batch = request(f"/users/{user_path}/repos?type=owner&per_page=100&page={page}", token)
        repos.extend(r for r in batch if not r["private"])
        if len(batch) < 100:
            break
    else:
        raise RuntimeError("Limite de paginação atingido.")
    languages = Counter()
    for repo in repos:
        if repo["fork"] or repo["name"].lower() == user.lower():
            continue
        path = "/repos/" + user_path + "/" + quote(repo["name"], safe="") + "/languages"
        languages.update(request(path, token))
    data = {"repos":len(repos), "stars":sum(r["stargazers_count"] for r in repos), "followers":profile["followers"],
            "commits":None, "prs":None, "contributions":None, "languages":dict(languages)}
    query = """query($login:String!){user(login:$login){contributionsCollection{
      totalCommitContributions totalPullRequestContributions contributionCalendar{totalContributions}
    }}}"""
    try:
        result = request("/graphql", token, {"query":query,"variables":{"login":user}})
        if result.get("errors"):
            raise RuntimeError("GraphQL retornou erros.")
        c = result["data"]["user"]["contributionsCollection"]
        data.update(commits=c["totalCommitContributions"], prs=c["totalPullRequestContributions"],
                    contributions=c["contributionCalendar"]["totalContributions"])
    except (HTTPError, URLError, TimeoutError, RuntimeError, KeyError, TypeError):
        print("::warning::Contribuições via GraphQL indisponíveis; os demais dados públicos foram coletados.")
    return data

def box(x,y,w,h,fill,stroke=None,r=12):
    border = f' stroke="{stroke}"' if stroke else ""
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}"{border}/>'

def label(x,y,value,color,size=16,weight=400,anchor="start"):
    return f'<text x="{x}" y="{y}" fill="{color}" font-size="{size}" font-weight="{weight}" text-anchor="{anchor}">{escape(str(value))}</text>'

def svg(theme,w,h,title,body):
    t=THEMES[theme]
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
            f'<title>{escape(title)}</title><g font-family="system-ui, -apple-system, Segoe UI, Arial, sans-serif">'
            +box(1,1,w-2,h-2,t["bg"],t["line"],16)+body+'</g></svg>\n')

def write(name, content):
    ET.fromstring(content)
    target=ASSETS/name
    temp=target.with_suffix(".tmp")
    temp.write_text(content,encoding="utf-8")
    temp.replace(target)

def header(t,title,sub):
    return box(24,24,5,43,t["accent"],r=2)+label(44,44,title,t["fg"],23,700)+label(44,65,sub,t["muted"],13)

def stats_svg(theme,data,date):
    t=THEMES[theme]
    b=header(t,"Visão geral do GitHub","Repositórios públicos e atividade visível")
    metrics=[("Repos. públicos","repos"),("Estrelas recebidas","stars"),("Seguidores","followers"),
             ("Commits · 12 meses","commits"),("Pull requests · 12 meses","prs"),("Contribuições · 12 meses","contributions")]
    for i,(name,key) in enumerate(metrics):
        x=24+(i%3)*238; y=84+(i//3)*91
        v=data.get(key)
        b+=box(x,y,224,78,t["panel"],t["line"])+label(x+14,y+24,name,t["muted"],14,500)
        b+=label(x+14,y+57,format(v,",").replace(",",".") if isinstance(v,int) else "—",t["accent"],26,700)
    b+=label(24,278,"Atualizado em "+date if date else "Aguardando primeira execução do GitHub Actions",t["muted"],12)
    return svg(theme,760,294,"Estatísticas do GitHub",b)

def languages_svg(theme,data,date):
    t=THEMES[theme]
    b=header(t,"Linguagens mais utilizadas","Volume de código em repositórios públicos próprios, sem forks")
    langs=Counter(data.get("languages",{}))
    total=sum(langs.values())
    if total <= 0:
        b+=label(24,111,"Aguardando primeira execução" if not date else "Nenhum código contabilizado",t["muted"],16)
        return svg(theme,760,133,"Linguagens",b)
    top=langs.most_common(5)
    remaining=total-sum(v for _,v in top)
    if remaining: top.append(("Outras",remaining))
    x=24; width=712
    b+=box(x,85,width,12,t["track"],r=3)
    for i,(name,value) in enumerate(top):
        segment=width*value/total
        color=COLORS.get(name,PALETTE[i])
        b+=f'<rect x="{x:.3f}" y="85" width="{segment:.3f}" height="12" fill="{color}"/>'
        x+=segment
        cx=24+(i%2)*356; cy=130+(i//2)*32
        b+=box(cx,cy-12,12,12,color,r=3)+label(cx+21,cy,name,t["fg"],15,500)
        b+=label(cx+330,cy,f"{100*value/total:.1f}%".replace(".",","),t["muted"],14,500,"end")
    h=150+((len(top)+1)//2-1)*32
    return svg(theme,760,h,"Linguagens",b)

def render(data,date):
    for theme in THEMES:
        write(f"stats-{theme}.svg",stats_svg(theme,data,date))
        write(f"languages-{theme}.svg",languages_svg(theme,data,date))

def stack(theme):
    t=THEMES[theme]
    groups=[
      ("FRONTEND", [("HTML5","#e34f26"),("CSS3","#2965f1"),("JavaScript","#d6a600"),("React","#169bc5")]),
      ("BACKEND", [("Node.js","#539e43"),("Express","#8293a8"),("Python","#3776ab"),("APIs REST","#6684e4")]),
      ("DADOS & BI", [("SQL Server","#c84048"),("SQL","#2879bd"),("Power BI","#d2a600"),("DAX","#a56bca")]),
      ("FERRAMENTAS", [("Git","#dc563e"),("GitHub","#8293a8"),("VS Code","#1689cc"),("Nginx","#24965a"),("PM2","#7357dc")])]
    b=""
    for i,(group,items) in enumerate(groups):
        y=20+i*81
        b+=label(24,y+15,group,t["muted"],12,700)
        x=24
        for name,color in items:
            w=len(name)*8+37
            b+=box(x,y+25,w,32,t["panel"],t["line"],8)
            b+=box(x+10,y+37,8,8,color,r=2)
            b+=label(x+25,y+46,name,t["fg"],14,600)
            x+=w+9
    return svg(theme,760,340,"Tecnologias e ferramentas",b)

def placeholders():
    render({},None)
    for theme,t in THEMES.items():
        write(f"stack-{theme}.svg",stack(theme))
        b=label(380,45,"Aguardando a primeira execução da Snake",t["muted"],17,500,"middle")
        write(f"snake-{theme}.svg",svg(theme,760,80,"Snake aguardando geração",b))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--username",default="marioriquee")
    parser.add_argument("--initialize",action="store_true")
    args=parser.parse_args()
    ASSETS.mkdir(exist_ok=True)
    if args.initialize:
        placeholders()
    else:
        data=collect(args.username, os.environ["GITHUB_TOKEN"])
        render(data,datetime.now(timezone.utc).strftime("%d/%m/%Y")+" (UTC)")
