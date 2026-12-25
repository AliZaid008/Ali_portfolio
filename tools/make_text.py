"""Writes work.html (the text version) and the no-JavaScript summary inside index.html.
Run it after changing a project page:  python tools/make_text.py"""
import re
from pathlib import Path
from bs4 import BeautifulSoup

ROOT = Path(__file__).resolve().parent.parent
PROJECTS = ["pulse", "route", "fixtrack", "fraud", "living", "twin", "green"]
index = (ROOT / "index.html").read_text(encoding="utf-8")
# the parser hides text inside <template>, so read those as plain blocks
soup = BeautifulSoup(index.replace("<template", "<div").replace("</template>", "</div>"), "html.parser")


def words(node):
    return re.sub(r"\s+", " ", node.get_text(" ", strip=True)).strip()


def links(box):
    out = []
    for a in box.select(".links a"):
        out.append(f'<a href="{a["href"]}">{words(a).replace(" ↗", "")}</a>')
    return out


articles, short = [], []
for key in PROJECTS:
    t = soup.select_one(f"#t-{key}")
    title, intro = words(t.select_one(".ph")), t.select_one(".pl").decode_contents().strip()
    title = title.split(",")[0]
    facts = "".join(f"<li><b>{words(f.b)}</b> {words(f.span)}</li>" for f in t.select(".facts > div"))
    holds = "".join(f"<dt>{words(d.dt)}</dt><dd>{words(d.dd)}</dd>" for d in t.select(".holds dl > div"))
    parts = "".join(
        f"<div><h4>{words(c.h4)}</h4>" + (str(c.ul) if c.ul else f"<p>{words(c.p)}</p>") + "</div>"
        for c in t.select(".cols3 > div") if c.h4)
    tools = ", ".join(words(c) for c in t.select(".chips span"))
    articles.append(f"""<article id="{key}">
<header><p class="when">{words(t.select_one(".pk"))}</p><h2>{title}</h2></header>
<img src="img/film_{key}.jpg" alt="" width="1200" height="750" loading="lazy">
<div class="body"><p class="lead">{intro}</p>
{f'<ul class="facts">{facts}</ul>' if facts else ''}
{f'<h3>How it holds up</h3><dl>{holds}</dl>' if holds else ''}
{f'<div class="parts">{parts}</div>' if parts else ''}
<p class="tools">Built with {tools}.</p>
<p class="go">{" ".join(links(t))}</p></div>
</article>""")
    short.append(f"<h2>{title}</h2><p>{intro}</p><p>{' · '.join(links(t))}</p>")

menu = "".join(f'<a href="#{k}">{words(soup.select_one(f"#t-{k} .ph")).split(",")[0]}</a>' for k in PROJECTS)
about = soup.select_one("#t-about .pl").decode_contents().strip()

page = (ROOT / "tools" / "work_template.html").read_text(encoding="utf-8")
page = page.replace("{{menu}}", menu).replace("{{about}}", about).replace("{{articles}}", "\n".join(articles))
(ROOT / "work.html").write_text(page, encoding="utf-8")

note = f"""<noscript><div class="plain"><h1>Ali Hamandi, AI and Big Data, Baghdad</h1><p>{about}</p>
{"".join(short)}
<p><a href="work.html">Everything as text</a> · <a href="Ali_Zaid_Hamandi_CV.pdf">CV (PDF)</a> · <a href="https://github.com/AliZaid008">GitHub</a> · <a href="https://www.linkedin.com/in/ali-hamandi-9a1079392">LinkedIn</a> · alizaid2008c@gmail.com</p></div></noscript>"""
style = """<noscript><style>#gate,#intro,#home,#page{display:none!important}html,body{overflow:auto!important;height:auto!important;position:static!important}
.plain{max-width:720px;margin:0 auto;padding:56px 20px;line-height:1.65}.plain h1,.plain h2{font:italic 500 40px/1.15 "Bodoni Moda",serif}.plain h2{font-size:30px;margin:36px 0 8px}.plain a{color:#e9b48c}</style></noscript>"""
for name, block in (("noscript", note), ("text", style)):
    index = re.sub(rf"(<!--{name}:start-->).*?(<!--{name}:end-->)", lambda m: m[1] + block + m[2], index, flags=re.S)
(ROOT / "index.html").write_text(index, encoding="utf-8")
assert not re.search(r"<(h2|b|dt|dd|h4)></\1>", page + note), "something came out empty"
print(len(words(BeautifulSoup(page, "html.parser")).split()), "words in work.html")
