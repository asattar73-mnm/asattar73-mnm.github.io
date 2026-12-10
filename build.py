#!/usr/bin/env python3
"""Creations Toolkit build v1.6.0 (shared; do not edit per tool).

Usage:  python3 engine/build.py <tool-id>
Reads   tools/<id>/<id>.data.json, shared/*.json, shared/assets/*
Writes  dist/public/<id>/index.html            taste version for YouTube (publish); 1.4.0
        dist/private/<id>/<id>-checklist.pdf   printable checklist (full tool only since 1.6.0); with views, one PDF per view
        dist/public/<id>/<id>-sources.html     limitations and references (publish)
        dist/private/<id>/<id>-full.html       full version (never publish)
        dist/private/<id>/<id>-checklist.html  PDF source
"""
import base64, copy, html, json, math, pathlib, subprocess, sys, tempfile

ROOT = pathlib.Path(__file__).resolve().parent.parent
ENGINE = ROOT / "engine"
SHARED = ROOT / "shared"
ENGINE_VERSION = (ENGINE / "VERSION").read_text().strip()


def b64(path):
    return base64.b64encode(path.read_bytes()).decode("ascii")


def t(field, lang="en"):
    if isinstance(field, str):
        return field
    return field.get(lang, field.get("en", "")) if field else ""


def pick(obj, key, view):
    """1.3.0: a per-view value from obj["views"][view][key], else obj[key]."""
    if view and isinstance(obj, dict):
        v = (obj.get("views") or {}).get(view) or {}
        if v.get(key) is not None:
            return v[key]
    return obj.get(key) if isinstance(obj, dict) else None


def fonts_css():
    """1.5.0: Merriweather (headings) and Lato (body), matching sattaramri.com. Latin subsets, SIL Open Font License."""
    a = SHARED / "assets"
    return (
        '@font-face{font-family:"Merriweather";font-style:normal;font-weight:100 900;font-display:swap;'
        f'src:url(data:font/woff;base64,{b64(a / "merriweather-700.woff")}) format("woff");}}\n'
        '@font-face{font-family:"Lato";font-style:normal;font-weight:100 500;font-display:swap;'
        f'src:url(data:font/woff;base64,{b64(a / "lato-400.woff")}) format("woff");}}\n'
        '@font-face{font-family:"Lato";font-style:normal;font-weight:600 900;font-display:swap;'
        f'src:url(data:font/woff;base64,{b64(a / "lato-700.woff")}) format("woff");}}'
    )


def load_data(tool):
    data = json.loads((ROOT / "tools" / tool / f"{tool}.data.json").read_text(encoding="utf-8"))
    labels = json.loads((SHARED / "labels.json").read_text(encoding="utf-8"))
    labels.update(data.get("labels") or {})
    data["labels"] = labels
    data["family"] = json.loads((SHARED / "family.json").read_text(encoding="utf-8"))
    data["about"]["photo"] = "data:image/jpeg;base64," + b64(SHARED / "assets" / "photo.jpg")
    data["meta"]["engineVersion"] = ENGINE_VERSION
    logo = ROOT / "tools" / tool / "logo.svg"
    if logo.exists():  # 1.5.0: framework mark in the hero and on the printable checklist
        data["hero"]["logo"] = "data:image/svg+xml;base64," + base64.b64encode(logo.read_bytes()).decode()
    return data


def free_edition(data):
    """Strip fix and why from criteria below freeMinWeight. Everything else stays."""
    d = copy.deepcopy(data)
    d["meta"]["edition"] = "free"
    min_w = d["priorities"]["freeMinWeight"]
    for s in d["sections"]:
        for c in s["criteria"]:
            if c.get("weight", 1) < min_w:
                c.pop("fix", None)
                c.pop("why", None)
                for v in (c.get("views") or {}).values():
                    v.pop("fix", None)
                    v.pop("why", None)
    return d


def taste_edition(data):
    """1.6.0: the YouTube taste offers stage 1 only. Its look-fors can be ticked and give that stage's reading;
    the other stages (and the ground) are shown locked, with no look-fors. No score, priorities, fixes, layers,
    quadrant or printable checklist: those come with the full tool."""
    d = copy.deepcopy(data)
    d["meta"]["edition"] = "taste"
    lang = d["meta"]["lang"]
    secs = d["sections"]
    first = next(s for s in secs if not s.get("ground"))
    d["sections"] = [first]
    d["lockedSections"] = [{k: v for k, v in s.items() if k != "criteria"} for s in secs if s is not first]
    for c in first["criteria"]:
        c.pop("fix", None)
        c.pop("why", None)
        for v in (c.get("views") or {}).values():
            v.pop("fix", None)
            v.pop("why", None)
    ext = d.get("extensions") or {}
    for k in ("layers", "quadrant"):
        ext.pop(k, None)
    for o in (ext.get("views") or {}).get("options", []):
        o.pop("pdf", None)
        for k in ("text",):
            if isinstance(o.get(k), dict):
                o[k].pop("nextLevel", None)
    d["hero"]["pdf"] = None
    name = t(d["meta"]["name"], lang)
    stage = first["letter"] + " · " + t(first["name"], lang)
    d["checklist"]["intro"] = {lang: fill(t(d["labels"]["tasteIntro"], lang), {"stage": stage})}
    d["meta"]["pageDescription"] = {lang: fill(t(d["labels"]["tasteDescription"], lang), {"tool": name})}
    return d


def fill(s, vars):
    for k, v in vars.items():
        s = s.replace("{" + k + "}", v)
    return s


def full_edition(data):
    d = copy.deepcopy(data)
    d["meta"]["edition"] = "full"
    return d


def page_data(d):
    """1.2.0: the tool page carries only the short citation; full references and limitations go to <id>-sources.html."""
    d = copy.deepcopy(d)
    d["references"] = [{"id": r["id"], "short": r["short"]} for r in d.get("references", [])]
    d.get("related", {}).pop("limitation", None)
    return d


def page(d, robots):
    d = page_data(d)
    lang = d["meta"]["lang"]
    data_json = json.dumps(d, ensure_ascii=False, indent=1).replace("</", "<\\/")
    noscript = html.escape(t(d["labels"]["noscript"], lang)) + ((' <a href="' + html.escape(d["hero"]["pdf"]) + '">' + html.escape(t(d["labels"]["pdfBtn"], lang)) + "</a>") if d["hero"].get("pdf") else "")
    out = (ENGINE / "template.html").read_text(encoding="utf-8")
    repl = {
        "{{LANG}}": lang,
        "{{DIR}}": d["meta"].get("dir", "ltr"),
        "{{TITLE}}": html.escape(t(d["meta"]["pageTitle"], lang)),
        "{{OG_TITLE}}": html.escape(t(d["meta"]["ogTitle"], lang)),
        "{{DESCRIPTION}}": html.escape(t(d["meta"]["pageDescription"], lang)),
        "{{ROBOTS}}": robots,
        "{{ENGINE_VERSION}}": ENGINE_VERSION,
        "{{NOSCRIPT}}": noscript,
        "{{FONTS}}": fonts_css(),
        "{{CSS}}": (ENGINE / "engine.css").read_text(encoding="utf-8"),
        "{{DATA}}": data_json,
        "{{ENGINE}}": (ENGINE / "engine.js").read_text(encoding="utf-8"),
    }
    for k, v in repl.items():
        out = out.replace(k, v)
    return out


def checklist_html(d, view=None):
    lang = d["meta"]["lang"]
    e = lambda f: html.escape(t(f, lang))
    P = d["pdf"]
    p = {k: pick(P, k, view) for k in P if k != "views"}
    head = d["hero"]["headline"]
    title = html.escape(t(head, lang))
    import re
    title = re.sub(r"\{([^}]+)\}", r"<em>\1</em>", title)
    secs = [s for s in d["sections"] if not s.get("ground")]
    ground = [s for s in d["sections"] if s.get("ground")]  # 1.1.0 ground, merged in 1.5.0
    split = P.get("breakBefore", math.ceil(len(secs) / 2))  # 1.3.0: optional section index for the page break
    parts = []
    for i, s in enumerate(secs + ground):
        rows = "".join(
            '<div class="row"><div class="box"></div><div>'
            + (f'<span class="code">{html.escape(c["code"])}</span>' if c.get("code") else "")
            + e(pick(c, "text", view)) + "</div></div>"
            for c in s["criteria"]
        )
        brk = ' pagebreak' if i == split else ''
        if s.get("ground"):
            brk += ' ground'
        parts.append(
            f'<div class="sec{brk}"><div class="sec-h"><span class="n">{html.escape(s["letter"])}</span><h2>{e(s["name"])}</h2>'
            f'<span class="q">{e(pick(s, "question", view))}</span></div>{rows}'
            f'<div class="count">____ / {len(s["criteria"])}</div></div>'
        )
    if ground and p.get("groundNote"):
        parts.insert(split, f'<div class="gnote"><b>{e(p["groundNoteTitle"])}</b>{e(p["groundNote"])}</div>')
    total = sum(len(s["criteria"]) for s in secs)
    uses = ""
    for blk in d.get("overview", []):
        if blk.get("type") == "table":
            uses = '<div class="uses">' + "".join(f'<div><b>{e(r["label"])}</b>{e(r["text"])}</div>' for r in blk["rows"]) + "</div>"
            break
    if ground:
        reflect = '<div class="rqs">' + "".join(f'<div class="rqc"><div class="rq">{e(q)}</div><div class="rl"></div><div class="rl"></div></div>' for q in p["reflectQs"]) + "</div>"
    else:
        reflect = "".join(f'<div class="rq">{e(q)}</div><div class="rl"></div><div class="rl"></div>' for q in p["reflectQs"])
    return f"""<!DOCTYPE html><html lang="{lang}" dir="{d['meta'].get('dir','ltr')}"><head><meta charset="utf-8">
<title>{e(p['title'])}</title><style>{fonts_css()}
{(ENGINE / 'checklist.css').read_text(encoding='utf-8')}</style></head><body class="{'has-ground' if ground else ''}{' compact' if P.get('compact') else ''}">
<div class="top">{('<img class="tlogo" alt="" src="' + d["hero"]["logo"] + '">') if d["hero"].get("logo") else ''}<div class="brand">{e(p['title'])}</div><h1>{title}</h1><p>{e(p['subtitle'])}</p></div>
{uses}
<div class="meta"><span class="lessonline">{e(p['lessonLine'])}<span class="line"></span></span><span>{e(p['tickHint'])}</span></div>
{('<p class="scorehint">' + e(p['scoreHint']) + '</p>') if p.get('scoreHint') else ''}
{''.join(parts)}
<div class="reflect"><h3>{e(p['reflectTitle'])}</h3>{reflect}<div class="count">____ / {total}</div></div>
<div class="foot"><b>{e(p['onlineLine'])}</b><br>{e(p['credit'])}<br>{e(p['rights'])}</div>
</body></html>"""


def sources_html(d):
    import re
    lang = d["meta"]["lang"]
    e = lambda f: html.escape(t(f, lang))
    tool = t(d["meta"]["name"], lang)
    L = lambda k: html.escape(t(d["labels"][k], lang).replace("{tool}", tool))
    apa = lambda s: re.sub(r"\*([^*]+)\*", r"<em>\1</em>", html.escape(s))
    refs = sorted(d.get("references", []), key=lambda r: t(r["apa"], lang).casefold())
    lim = d.get("related", {}).get("limitation")
    lim_html = (f'<section><div class="wrap"><h2>{L("limitationsTitle")}</h2><p class="limit">{e(lim)}</p></div></section>' if lim else "")
    links = [{"url": d["links"]["youtube"], "name": d["labels"]["channel"]}] + d["family"]["tools"] + [{"url": d["links"]["card"], "name": d["labels"]["card"]}]
    nav = "".join(f'<a href="{html.escape(l["url"])}">{e(l["name"])}</a>' for l in links)
    return f"""<!DOCTYPE html>
<html lang="{lang}" dir="{d['meta'].get('dir', 'ltr')}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{L("sourcesTitle")}</title>
<meta name="robots" content="index, follow">
<meta name="generator" content="Creations Toolkit engine {ENGINE_VERSION}">
<style>
{fonts_css()}
{(ENGINE / "engine.css").read_text(encoding="utf-8")}
</style>
</head>
<body>
<header class="hero"><div class="wrap">
<div class="brandline">{e(d["hero"]["brandline"])} <span>{e(d["hero"]["byline"])}</span></div>
<h1>{L("sourcesTitle")}</h1>
<p class="lead">{L("sourcesIntro")}</p>
<div class="btns"><a class="btn btn-line" href="index.html">{L("backToTool")}</a></div>
</div></header>
<main>
{lim_html}
<section><div class="wrap"><h2>{L("referencesTitle")}</h2><div class="refs">{"".join(f"<p>{apa(t(r['apa'], lang))}</p>" for r in refs)}</div></div></section>
</main>
<footer><div class="wrap"><span>{e(d["labels"]["copyright"])}</span><nav aria-label="{L("footerNav")}">{nav}</nav></div></footer>
</body>
</html>
"""


def chrome_pdf(src, dst):
    with tempfile.TemporaryDirectory() as prof:
        subprocess.run([
            "google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu", f"--user-data-dir={prof}",
            "--no-pdf-header-footer", f"--print-to-pdf={dst}", src.as_uri(),
        ], check=True, capture_output=True, timeout=120)


def main(tool):
    data = load_data(tool)
    pub = ROOT / "dist" / "public" / tool
    prv = ROOT / "dist" / "private" / tool
    pub.mkdir(parents=True, exist_ok=True)
    prv.mkdir(parents=True, exist_ok=True)
    (pub / "index.html").write_text(page(taste_edition(data), "index, follow"), encoding="utf-8")
    (prv / f"{tool}-full.html").write_text(page(full_edition(data), "noindex, nofollow"), encoding="utf-8")
    (pub / f"{tool}-sources.html").write_text(sources_html(data), encoding="utf-8")
    views = (data.get("extensions") or {}).get("views")
    pdfs = []
    if views:
        for o in views["options"]:
            src = prv / (pathlib.Path(o["pdf"]).stem + ".html")
            src.write_text(checklist_html(data, o["id"]), encoding="utf-8")
            chrome_pdf(src, prv / o["pdf"])
            pdfs.append(prv / o["pdf"])
    else:
        src = prv / f"{tool}-checklist.html"
        src.write_text(checklist_html(data), encoding="utf-8")
        chrome_pdf(src, prv / f"{tool}-checklist.pdf")
        pdfs.append(prv / f"{tool}-checklist.pdf")
    for f in [pub / "index.html", pub / f"{tool}-sources.html", prv / f"{tool}-full.html"] + pdfs:
        print(f"{f.relative_to(ROOT)}  {f.stat().st_size // 1024} KB")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "quadlens")
