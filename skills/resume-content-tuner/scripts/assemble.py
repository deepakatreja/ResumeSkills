#!/usr/bin/env python3
"""Assemble resume variants from a tagged bullet bank and dial profiles.

Usage:
  python3 assemble.py bank.yaml profiles.yaml --jd jd.yaml --out variants/ [--only A B] [--pdf] [--fit]
      [--template ../../latex-resume-typesetter/template/resume.tex]
  python3 assemble.py bank.yaml --jd jd.yaml --jd-check     (JD keyword evidence report only)

bank.yaml holds the person's facts (reused for every job); jd.yaml holds one job's
keywords, extra phrases to treat as JD matches, and priority changes. Phrases that
match the JD get the "jd" tag automatically, so the bank needs no k tags.

For each profile it writes <out>/<name>.tex and <out>/<name>.json (the rendered
content, used by compare.py). With --pdf it also compiles <name>.pdf and
<name>.png and stores automatic checks (pages, overflow, one-word lines) in the
JSON. See ../knobs.md for every dial and ../bank-format.md for the bank format.
"""
import argparse, json, os, re, shutil, subprocess, sys
import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DEFAULT_TEMPLATE = os.path.join(HERE, "..", "..", "latex-resume-typesetter", "template", "resume.tex")

TAG_ALIASES = {"t": "tech", "tech": "tech", "tool": "tech", "p": "product", "product": "product",
               "r": "result", "result": "result", "m": "metric", "metric": "metric",
               "c": "client", "client": "client", "k": "jd", "jd": "jd", "keyword": "jd",
               "*": "current", "now": "current", "current": "current"}   # "*" = bold in the resume as it is today
SPAN = re.compile(r"\[\[(.+?)\|([^\]]+)\]\]")

DEFAULT_PROFILE = {
    "font": "sourceserif", "align": "justified", "headings": "smallcaps", "layout": "stacked", "sep": "bullet",
    "skills_cluster": "flat",      # flat | family | family_jd
    "exp_cluster": "none",         # none | group | lead | subhead
    "theme_order": "jd",           # "jd" (most JD-tagged theme first) or a list of theme ids
    "bold": ["jd", "result", "metric", "product", "tech", "client"],  # tags that may be bold, in priority order
    "bold_per_bullet": 2,          # max bold phrases per bullet (0 = none, 99 = every tagged phrase)
    "bold_summary": True,
    "prefer": [],                  # alternative wordings to use when a bullet has them, e.g. [lean] or [rich, result_first]
    "summary": "default",          # key in bank summary
    "max_priority": 3,             # keep bullets with priority <= this (1 = must keep)
    "max_bullets": {},             # {entry id: N} cap per entry, lowest priority dropped first
    "flags": [],                   # switch on bullets marked only_if: <flag> (and off not_if: <flag>)
    "tools_line": False,           # add "Tools: ..." under each entry from its tech-tagged phrases
    "bold_once": True,             # bold a phrase only the first time it appears (summary counts)
    "subhead_min": 1,              # sub-heading only over theme groups with at least this many bullets
    "drop": [],                    # bullet ids to leave out (the fit solver adds to this)
}

# ---------------------------------------------------------------- text helpers
def tex_escape(s):
    out = []
    for ch in s:
        out.append({"&": r"\&", "%": r"\%", "$": r"\$", "#": r"\#", "_": r"\_",
                    "~": r"$\sim$", "–": r"\textendash{}", "—": r"\textemdash{}"}.get(ch, ch))
    s = "".join(out)
    s = s.replace(" -- ", r" \textendash{} ").replace("--", r"\textendash{}")
    return s

def parse_spans(text):
    """Return list of (phrase, tags or None) chunks in order."""
    chunks, pos = [], 0
    for m in SPAN.finditer(text):
        if m.start() > pos: chunks.append((text[pos:m.start()], None))
        tags = []
        for t in m.group(2).split(","):
            t = t.strip().lower()
            if t not in TAG_ALIASES: sys.exit(f"unknown tag '{t}' in: {m.group(0)}")
            tags.append(TAG_ALIASES[t])
        chunks.append((m.group(1), tags)); pos = m.end()
    if pos < len(text): chunks.append((text[pos:], None))
    return chunks

def plain(text):
    return SPAN.sub(lambda m: m.group(1), text).replace("--", "–")

def render_marked(text, prof, limit=None):
    """LaTeX text with chosen spans bold; also return the bold phrases and all spans."""
    chunks = parse_spans(text)
    order = prof["bold"]
    cands = []
    for i, (ph, tags) in enumerate(chunks):
        if tags:
            hits = [order.index(t) for t in tags if t in order]
            if hits: cands.append((min(hits), 0 if "jd" in tags else 1, i))
    n = prof["bold_per_bullet"] if limit is None else limit
    seen = prof.setdefault("_bolded", set())
    if prof.get("bold_once", True):
        cands = [c for c in cands if chunks[c[2]][0].lower() not in seen]
    chosen = {i for _, _, i in sorted(cands)[:n]}
    seen.update(chunks[i][0].lower() for i in chosen)
    tex, bold = [], []
    for i, (ph, tags) in enumerate(chunks):
        if i in chosen: tex.append(r"\textbf{" + tex_escape(ph) + "}"); bold.append(plain(ph))
        else: tex.append(tex_escape(ph))
    spans = [{"phrase": plain(ph), "tags": tags} for ph, tags in chunks if tags]
    return "".join(tex), bold, spans

# ---------------------------------------------------------------- JD overlay
def _retag(text, pats, phrases):
    """Add the jd tag to spans matching a keyword pattern or a JD phrase; wrap JD phrases found in plain text."""
    out = []
    for ph, tags in parse_spans(text):
        if tags is None:
            if phrases:   # one pass, longest phrase first, so wrapped phrases never nest
                alt = "|".join(re.escape(x) for x in sorted(phrases, key=len, reverse=True))
                ph = re.sub(r"(?<!\w)(" + alt + r")(?!\w)", r"[[\1|jd]]", ph, flags=re.I)
            out.append(ph)
        else:
            low = ph.lower()
            if "jd" not in tags and (any(p in low for p in pats) or any(x.lower() in low for x in phrases)):
                tags = tags + ["jd"]
            out.append("[[" + ph + "|" + ",".join(tags) + "]]")
    return "".join(out)

def apply_jd(bank, jd):
    """Merge a per-job jd.yaml into the bank (in memory). Returns the bank."""
    kws = {k: (v or [k]) for k, v in (jd.get("keywords") or {}).items()}
    pats = [x.lower() for v in kws.values() for x in v]
    phrases = list(jd.get("phrases") or [])
    bank["jd_keywords"] = kws
    bank["jd_role"] = jd.get("role", "")
    for k, v in list((bank.get("summary") or {}).items()):
        bank["summary"][k] = _retag(v, pats, phrases)
    prio = jd.get("priority") or {}
    for b in all_bullets(bank):
        b["text"] = _retag(b["text"], pats, phrases)
        for k, v in list((b.get("alt") or {}).items()):
            b["alt"][k] = _retag(v, pats, phrases)
        if b["id"] in prio: b["priority"] = prio[b["id"]]
    unknown = set(prio) - {b["id"] for b in all_bullets(bank)}
    if unknown: sys.exit(f"jd.yaml priority: unknown bullet ids {sorted(unknown)}")
    listed = set(jd.get("skills") or [])
    for key, it in (bank.get("skills") or {}).get("items", {}).items():
        it["jd"] = key in listed or any(p in it["name"].lower() for p in pats)
    return bank

def load_bank(bank_path, jd_path=None):
    bank = yaml.safe_load(open(bank_path))
    if jd_path: apply_jd(bank, yaml.safe_load(open(jd_path)) or {})
    return bank

def jd_check(bank):
    """Plain-language evidence report: which JD keywords the bank proves, and where."""
    kws = {k: (v or [k]) for k, v in (bank.get("jd_keywords") or {}).items()}
    bl = list(all_bullets(bank))
    skills = " ".join(it["name"] for it in (bank.get("skills") or {}).get("items", {}).values()).lower()
    summ = " ".join((bank.get("summary") or {}).values())
    print(f"JD check{(': ' + bank['jd_role']) if bank.get('jd_role') else ''}")
    for k, pats in kws.items():
        hit = lambda t: any(p.lower() in plain(t).lower() for p in pats)
        ids = [b["id"] for b in bl if hit(b["text"]) or any(hit(v) for v in (b.get("alt") or {}).values())]
        where = (f"bullets: {', '.join(ids)}" if ids else
                 "skills/summary only (no bullet proves it)" if (hit(summ) or any(p.lower() in skills for p in pats)) else
                 "NO EVIDENCE: ask the user")
        print(f"  {'ok ' if ids else '-- '} {k}: {where}")

# ---------------------------------------------------------------- selection
def pick_text(b, prof):
    for key in prof["prefer"]:
        if key in (b.get("alt") or {}): return b["alt"][key], key
    return b["text"], "default"

def active(b, prof):
    f = set(prof["flags"])
    if b.get("only_if") and b["only_if"] not in f: return False
    if b.get("not_if") and b["not_if"] in f: return False
    if b["id"] in prof["drop"]: return False
    return b.get("priority", 2) <= prof["max_priority"]

def theme_rank(bank, prof):
    themes = list((bank.get("themes") or {}).keys())
    if isinstance(prof["theme_order"], list):
        order = prof["theme_order"] + [t for t in themes if t not in prof["theme_order"]]
    else:  # "jd": themes covering the most distinct JD keywords first, ties keep bank order
        kws = bank.get("jd_keywords") or {}
        hits = {t: set() for t in themes}
        for b in all_bullets(bank):
            th = primary_theme(b)
            if th not in hits: continue
            if kws:
                low = plain(b["text"]).lower()
                hits[th] |= {k for k, pats in kws.items() if any(p.lower() in low for p in (pats or [k]))}
            else:  # old bank without keywords: count k-tagged phrases
                hits[th] |= {ph.lower() for ph, tags in parse_spans(b["text"]) if tags and "jd" in tags}
        order = sorted(themes, key=lambda t: (-len(hits[t]), themes.index(t)))
    return {t: i for i, t in enumerate(order)}

def primary_theme(b):
    th = b.get("theme")
    return th[0] if isinstance(th, list) else th

def all_bullets(bank):
    for sec in bank["sections"]:
        for b in sec.get("bullets", []) or []: yield b
        for e in sec.get("entries", []) or []:
            for b in e.get("bullets", []) or []: yield b

# ---------------------------------------------------------------- rendering
def render_bullets(bullets, prof, bank, rank, entry_id, record):
    bl = [b for b in bullets if active(b, prof)]
    cap = prof["max_bullets"].get(entry_id)
    if cap and len(bl) > cap:
        keep = sorted(bl, key=lambda b: (b.get("priority", 2), bl.index(b)))[:cap]
        bl = [b for b in bl if b in keep]
    mode = prof["exp_cluster"]
    if mode != "none" and entry_id != "_section":
        bl = sorted(bl, key=lambda b: rank.get(primary_theme(b), 99))  # stable: keeps bank order inside a theme
    if not bl: return []
    names = bank.get("themes") or {}
    out, last = [r"\begin{itemize}"], object()
    for b in bl:
        text, variant = pick_text(b, prof)
        tex, bold, spans = render_marked(text, prof)
        th = primary_theme(b)
        size = sum(1 for x in bl if primary_theme(x) == th)
        if mode == "subhead" and entry_id != "_section" and th != last and size >= prof["subhead_min"]:
            out.append(r"\item[] \hspace{-14pt}\textit{" + tex_escape(names.get(th, th or "")) + "}")
        if mode == "lead" and entry_id != "_section":
            tex = r"\textit{" + tex_escape(names.get(th, th or "")) + ":} " + tex
        last = th
        out.append(r"\item " + tex)
        record.append({"id": b["id"], "entry": entry_id, "theme": th, "variant": variant,
                       "text": plain(text), "bold": bold, "spans": spans,
                       "source": b.get("source", ""), "default_text": plain(b["text"])})
    out.append(r"\end{itemize}")
    if prof["tools_line"] and entry_id != "_section":
        tools = []
        for r in record:
            if r["entry"] == entry_id:
                tools += [s["phrase"] for s in r["spans"] if "tech" in s["tags"] and s["phrase"] not in tools]
        if tools: out.insert(-1, r"\item[] \hspace{-14pt}\textit{Tools:} " + tex_escape(", ".join(tools)))
    return out

def render_skills(bank, prof):
    sk = bank["skills"]; items = sk["items"]
    def name(k):
        if k not in items: sys.exit(f"skill '{k}' used but not defined in skills.items")
        return items[k]["name"]
    lines = []
    if prof["skills_cluster"] == "flat":
        for row in sk["flat"]: lines.append((row["label"], [name(k) for k in row["items"]]))
    else:
        fams = list(sk.get("families") or [])
        for k, v in items.items():
            if v["family"] not in fams: fams.append(v["family"])
        groups = {f: [k for k, v in items.items() if v["family"] == f] for f in fams}
        if prof["skills_cluster"] == "family_jd":
            fams.sort(key=lambda f: -sum(1 for k in groups[f] if items[k].get("jd")))
            for f in fams: groups[f].sort(key=lambda k: 0 if items[k].get("jd") else 1)
        for f in fams:
            if groups[f]: lines.append((f, [name(k) for k in groups[f]]))
    return lines

def assemble(bank, prof, template):
    pre = open(template).read().split(r"\begin{document}")[0]
    defs = "\n".join(rf"\def\{m}{{{prof[k]}}}" for m, k in
                     [("ResumeFont", "font"), ("ResumeAlign", "align"), ("ResumeHeadings", "headings"), ("ResumeLayout", "layout"), ("ResumeSep", "sep")])
    pre = defs + "\n" + pre  # \def before \providecommand wins
    h = bank["header"]
    body = [r"\begin{document}", r"\begin{center}",
            r"{\fontsize{21}{25}\selectfont\bfseries\HeadCase{" + tex_escape(h["name"]) + r"}}\\[4pt]"]  # name follows the headings switch
    contact = [tex_escape(c) for c in h.get("contact", [])]
    if h.get("link"):
        contact.append(r"\href{" + h["link"]["url"] + r"}{\textcolor{blue!60!black}{" + tex_escape(h["link"]["text"]) + "}}")
    body += [r"\sep ".join(contact), r"\end{center}", ""]
    prof["_bolded"] = set()
    rec = {"profile": {k: v for k, v in prof.items() if not k.startswith("_")}, "summary": None, "skills": [], "bullets": [], "lines": []}
    rank = theme_rank(bank, prof)
    for sec in bank["sections"]:
        kind = sec.get("kind", "entries")
        body.append(r"\section{" + tex_escape(sec["title"]) + "}")
        if kind == "summary":
            s = bank["summary"].get(prof["summary"]) or bank["summary"]["default"]
            tex, bold, spans = render_marked(s, prof, limit=99 if prof["bold_summary"] else 0)
            body.append(tex); rec["summary"] = {"text": plain(s), "bold": bold, "spans": spans}
        elif kind == "skills":
            lines = render_skills(bank, prof); rec["skills"] = lines
            body.append("\\\\\n".join(r"\textbf{" + tex_escape(l) + r":} " + tex_escape(", ".join(v)) for l, v in lines))
        else:
            for e in sec.get("entries", []) or []:
                eid = e.get("id") or e.get("org") or e.get("title")
                dates = tex_escape(e.get("dates", ""))
                if e.get("continued"):
                    body.append(r"\subrole{" + tex_escape(e["title"]) + "}{" + tex_escape(e.get("place", "")) + "}{" + dates + "}")
                else:
                    org = tex_escape(e["org"]) + (r" \textmd{(" + tex_escape(e["org_note"]) + ")}" if e.get("org_note") else "")
                    body.append(r"\role{" + org + "}{" + tex_escape(e.get("title", "")) + "}{" + tex_escape(e.get("place", "")) + "}{" + dates + "}")
                for ln in e.get("lines", []) or []:
                    body.append(r"\sep ".join(tex_escape(x) for x in ln) if isinstance(ln, list) else tex_escape(ln))
                    rec["lines"].append(ln)
                body += render_bullets(e.get("bullets", []) or [], prof, bank, rank, eid, rec["bullets"])
            if sec.get("bullets"):
                body += render_bullets(sec["bullets"], prof, bank, rank, "_section", rec["bullets"])
        body.append("")
    body.append(r"\end{document}")
    return pre + "\n".join(body) + "\n", rec

# ---------------------------------------------------------------- checks
ENGINE = "pdflatex"

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

def compile_and_check(out, name):
    r = run([ENGINE, "-interaction=nonstopmode", "-halt-on-error", name + ".tex"], cwd=out)
    pdf = os.path.join(out, name + ".pdf")
    if r.returncode or not os.path.exists(pdf):
        return {"status": "COMPILE FAILED", "log_tail": r.stdout[-800:]}
    log = open(os.path.join(out, name + ".log"), errors="ignore").read()
    over = [float(x) for x in re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide", log) if float(x) > 1.0]
    pages = int(re.search(r"Pages:\s+(\d+)", run(["pdfinfo", pdf]).stdout).group(1))
    lines = [l.strip() for l in run(["pdftotext", "-layout", pdf, "-"]).stdout.splitlines() if l.strip()]
    widows = [l for l in lines if len(l.split()) == 1 and l[:1].islower()]
    # space left at the bottom of page 1 (in points); negative means it spilled over
    bbox = run(["pdftotext", "-bbox", "-f", "1", "-l", "1", pdf, "-"]).stdout
    ys = [float(y) for y in re.findall(r'yMax="([\d.]+)"', bbox)]
    ph = re.search(r'<page width="[\d.]+" height="([\d.]+)"', bbox)
    room = round(float(ph.group(1)) - 36 - max(ys), 1) if ys and ph else None
    over_lines = len([l for l in run(["pdftotext", "-f", "2", "-layout", pdf, "-"]).stdout.splitlines() if l.strip()]) if pages > 1 else 0
    run(["pdftoppm", "-r", "110", "-png", "-singlefile", pdf, os.path.join(out, name)])
    for ext in (".aux", ".out"):
        p = os.path.join(out, name + ext)
        if os.path.exists(p): os.remove(p)
    return {"status": "ok", "pages": pages, "visible_overflows": len(over),
            "one_word_lines": widows, "lines_over": over_lines, "room_pt": (max(room, 0.0) or 0.0) if pages == 1 and room is not None else None}

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bank"); ap.add_argument("profiles", nargs="?")
    ap.add_argument("--jd", help="per-job jd.yaml: keywords, phrases, priority changes")
    ap.add_argument("--jd-check", action="store_true", help="only print which JD keywords the bank proves")
    ap.add_argument("--out", default="variants")
    ap.add_argument("--only", nargs="*")
    ap.add_argument("--pdf", action="store_true")
    ap.add_argument("--template", default=DEFAULT_TEMPLATE)
    ap.add_argument("--fit", action="store_true",
                    help="if a variant runs over one page, drop optional bullets (priority 2+, fewest JD keywords first) until it fits")
    a = ap.parse_args()
    bank = load_bank(a.bank, a.jd)
    if a.jd_check:
        jd_check(bank); return
    if not a.profiles: sys.exit("profiles.yaml is required unless --jd-check")
    profs = yaml.safe_load(open(a.profiles))
    base = {**DEFAULT_PROFILE, **(profs.pop("defaults", None) or {})}
    os.makedirs(a.out, exist_ok=True)
    global ENGINE
    ENGINE = "lualatex" if shutil.which("lualatex") else "pdflatex"   # lualatex gives the real Source Serif 4
    if a.pdf and not shutil.which(ENGINE): sys.exit("lualatex/pdflatex not found (see latex-resume-typesetter install step)")
    ids = [b["id"] for b in all_bullets(bank)]
    dup = {i for i in ids if ids.count(i) > 1}
    if dup: sys.exit(f"duplicate bullet ids: {sorted(dup)}")
    for name, p in profs.items():
        if a.only and name not in a.only: continue
        prof = {**base, **(p or {}), "name": name}
        tex, rec = assemble(bank, prof, a.template)
        open(os.path.join(a.out, name + ".tex"), "w").write(tex)
        if a.pdf:
            rec["checks"] = compile_and_check(a.out, name)
            dropped = []
            while a.fit and rec["checks"].get("pages", 1) > 1:
                cand = [b for b in all_bullets(bank) if active(b, prof) and b.get("priority", 2) >= 2]
                if not cand: break
                jd = lambda b: sum(1 for _, t in parse_spans(b["text"]) if t and "jd" in t)
                order = list(all_bullets(bank))
                victim = sorted(cand, key=lambda b: (-b.get("priority", 2), jd(b), -order.index(b)))[0]
                prof = {**prof, "drop": prof["drop"] + [victim["id"]]}; dropped.append(victim["id"])
                tex, rec = assemble(bank, prof, a.template)
                open(os.path.join(a.out, name + ".tex"), "w").write(tex)
                rec["checks"] = compile_and_check(a.out, name)
            # restore pass: put back dropped bullets (most valuable first) that still fit
            for bid in reversed(list(dropped)):
                trial = {**prof, "drop": [d for d in prof["drop"] if d != bid]}
                t_tex, t_rec = assemble(bank, trial, a.template)
                open(os.path.join(a.out, name + ".tex"), "w").write(t_tex)
                t_rec["checks"] = compile_and_check(a.out, name)
                if t_rec["checks"].get("pages") == 1:
                    prof, tex, rec = trial, t_tex, t_rec; dropped.remove(bid)
            open(os.path.join(a.out, name + ".tex"), "w").write(tex)
            rec["checks"] = compile_and_check(a.out, name)   # leave the kept version's PDF/PNG on disk
            rec["checks"]["dropped_to_fit"] = dropped
            c = rec["checks"]
            flag = "" if c.get("status") == "ok" and c["pages"] == 1 and not c["visible_overflows"] and not c["one_word_lines"] else "  <-- check"
            print(f"{name}: {json.dumps({k: v for k, v in c.items() if k != 'log_tail'})}{flag}")
            if c.get("status") != "ok": print(c.get("log_tail", ""))
        else:
            print(f"{name}: wrote {name}.tex")
        json.dump(rec, open(os.path.join(a.out, name + ".json"), "w"), indent=1)

if __name__ == "__main__":
    main()
