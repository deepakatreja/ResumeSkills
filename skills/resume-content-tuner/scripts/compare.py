#!/usr/bin/env python3
"""Compare resume variants built by assemble.py, side by side.

Usage:
  python3 compare.py bank.yaml variants/ [--jd jd.yaml] [--names A B C] [--out variants/compare.md]
      [--sheet variants/sheet.png] [--crop 0.25 0.75]

Writes a Markdown report with:
  1. the dial settings that differ between variants
  2. checks: pages, room left, overflow, one-word lines, bold share, JD keyword
     coverage, orphan skills, repeated numbers, new numbers (truth check)
  3. clustering: how often each role's bullets switch theme
  4. bold-skim: only the bold phrases, in reading order
  5. keyword map: where each JD keyword appears (Summary, sKills, Bullets)
  6. text differences: every bullet whose wording or bolding differs
With --sheet (and PNGs from assemble.py --pdf) it also makes a side-by-side image;
--crop keeps only that vertical slice of each page (fractions of page height).
With a single variant it works as a diagnosis of that resume.
"""
import argparse, glob, json, os, re, sys
import yaml
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from assemble import load_bank

NUM = re.compile(r"(?<![\w.])(\$?~?\d[\d,.]*\s?(?:%|K|M|B|Cr|x|\+)?)(?![\w])")

def numbers(text):
    out = []
    for n in NUM.findall(text):
        core = n.strip()
        bare = re.sub(r"[^\d.]", "", core)
        if not bare or bare == ".": continue
        if re.fullmatch(r"(19|20)\d\d", core): continue        # years
        if re.fullmatch(r"\d{1,2}", core): continue             # bare small counts ("3 earlier ones", "15 teams")
        out.append(core.replace("~", ""))
    return out

def kw_hits(text, pats):
    t = text.lower()
    return any(p.lower() in t for p in pats)

def runs(seq):
    r = 0; last = object()
    for x in seq:
        if x != last: r += 1; last = x
    return r

def md_cell(s):
    return str(s).replace("|", "/").replace("\n", " ")

def bolded(text, bold):
    for b in sorted(set(bold), key=len, reverse=True):
        text = text.replace(b, f"**{b}**", 1)
    return text

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("bank"); ap.add_argument("dir")
    ap.add_argument("--jd", help="the same jd.yaml given to assemble.py")
    ap.add_argument("--names", nargs="*")
    ap.add_argument("--out")
    ap.add_argument("--sheet")
    ap.add_argument("--crop", nargs=2, type=float)
    a = ap.parse_args()
    bank = load_bank(a.bank, a.jd)
    names = a.names or sorted(os.path.splitext(os.path.basename(p))[0] for p in glob.glob(os.path.join(a.dir, "*.json")))
    V = {n: json.load(open(os.path.join(a.dir, n + ".json"))) for n in names}
    if not V: sys.exit("no variant JSON files found")
    kws = bank.get("jd_keywords") or {}
    kws = {k: (v or [k]) for k, v in kws.items()}
    items = bank["skills"]["items"]
    L = []
    L.append(f"# Variant comparison ({len(V)} variant{'s' if len(V) > 1 else ''})\n")

    # 1. dials
    dial_keys = ["layout", "skills_cluster", "exp_cluster", "theme_order", "bold", "bold_per_bullet",
                 "prefer", "summary", "max_priority", "max_bullets", "flags", "tools_line", "font", "align"]
    show = [k for k in dial_keys if len(V) == 1 or len({json.dumps(v["profile"].get(k)) for v in V.values()}) > 1]
    L.append("## 1. Dials\n")
    L.append("| Dial | " + " | ".join(names) + " |"); L.append("|---" * (len(names) + 1) + "|")
    for k in show:
        L.append(f"| {k} | " + " | ".join(md_cell(json.dumps(V[n]['profile'].get(k)).strip('"')) for n in names) + " |")
    if names and V[names[0]]["profile"].get("note"):
        L.append("")
        for n in names:
            if V[n]["profile"].get("note"): L.append(f"- **{n}**: {V[n]['profile']['note']}")
    L.append("")

    # 2. checks
    rows = {}
    for n, v in V.items():
        c = v.get("checks") or {}
        summ = v.get("summary") or {"text": "", "bold": []}
        texts = [summ["text"]] + [b["text"] for b in v["bullets"]]
        words = sum(len(t.split()) for t in texts)
        bwords = sum(len(p.split()) for p in summ["bold"]) + sum(len(p.split()) for b in v["bullets"] for p in b["bold"])
        skills_text = " ".join(x for _, vals in v["skills"] for x in vals)
        btext = " ".join(b["text"] for b in v["bullets"])
        in_b = [k for k, p in kws.items() if kw_hits(btext, p)]
        only_sk = [k for k, p in kws.items() if k not in in_b and kw_hits(skills_text + " " + summ["text"], p)]
        missing = [k for k, p in kws.items() if not kw_hits(btext + " " + skills_text + " " + summ["text"], p)]
        orphans = []
        listed = {x for _, vals in v["skills"] for x in vals}
        for key, it in items.items():
            if it["name"] not in listed: continue
            proof = it.get("proof") or [re.split(r"[(/]", it["name"])[0].strip()]
            if not kw_hits(btext, proof): orphans.append(it["name"])
        allnums = [x for t in texts for x in numbers(t)]
        repeated = sorted({x for x in allnums if allnums.count(x) > 1})
        new_nums = []
        for b in v["bullets"]:
            if b["variant"] != "default":
                base = set(numbers(b["default_text"]))
                new_nums += [f"{x} ({b['id']})" for x in numbers(b["text"]) if x not in base]
        dangling = [b["id"] for b in v["bullets"]
                    if re.search(r"\b(it|this|that|these|the same|also|again|then)\b", " ".join(b["text"].split()[:4]), re.I)]
        rows[n] = {
            "pages": c.get("pages", "-"), "room left (pt)": c.get("room_pt", "-"),
            "visible overflows": c.get("visible_overflows", "-"),
            "one-word lines": len(c["one_word_lines"]) if "one_word_lines" in c else "-",
            "lines over page 1": c.get("lines_over", "-"),
            "bullets dropped to fit": ", ".join(c.get("dropped_to_fit") or []) or "none",
            "bullets": len(v["bullets"]), "words": words,
            "bold share": f"{100 * bwords / max(words, 1):.0f}%",
            "JD keywords in bullets": f"{len(in_b)}/{len(kws)}",
            "keywords only in skills/summary": ", ".join(only_sk) or "none",
            "keywords missing": ", ".join(missing) or "none",
            "orphan skills (no bullet proves them)": ", ".join(orphans) or "none",
            "leans on previous bullet (breaks when reordered)": ", ".join(dangling) or "none",
            "repeated numbers (same fact twice?)": ", ".join(repeated) or "none",
            "new numbers vs bank (confirm!)": ", ".join(new_nums) or "none",
        }
    L.append("## 2. Checks\n")
    L.append("| Check | " + " | ".join(names) + " |"); L.append("|---" * (len(names) + 1) + "|")
    for k in next(iter(rows.values())):
        L.append(f"| {k} | " + " | ".join(md_cell(rows[n][k]) for n in names) + " |")
    L.append("\nRules of thumb: pages must be 1; room left 0–40pt is a full page; bold share 8–15% reads well "
             "(over 20% stops standing out); every JD keyword should appear in at least one bullet, not only in skills.\n")

    # 3. clustering
    themes = bank.get("themes") or {}
    L.append("## 3. Clustering (theme order inside each role)\n")
    L.append("Fragmentation = theme switches beyond the minimum. 0 means bullets about the same theme sit together.\n")
    L.append("| Role | " + " | ".join(names) + " |"); L.append("|---" * (len(names) + 1) + "|")
    entries = []
    for v in V.values():
        for b in v["bullets"]:
            if b["entry"] not in entries and b["entry"] != "_section": entries.append(b["entry"])
    for e in entries:
        cells = []
        for n in names:
            seq = [b["theme"] for b in V[n]["bullets"] if b["entry"] == e]
            if not seq: cells.append("-"); continue
            frag = runs(seq) - len(set(seq))
            cells.append(f"{frag} · " + " → ".join(themes.get(t, t or "?") for t in seq))
        L.append(f"| {e} | " + " | ".join(md_cell(c) for c in cells) + " |")
    L.append("")
    for n in names:
        if V[n]["skills"]:
            L.append(f"**Skills lines, {n}:** " + " / ".join(f"{l}: {', '.join(vals)}" for l, vals in V[n]["skills"]))
    L.append("")

    # 4. bold-skim
    L.append("## 4. Bold-skim (what a 6-second reader sees)\n")
    for n in names:
        v = V[n]; seq = list((v.get("summary") or {}).get("bold", []))
        for b in v["bullets"]: seq += b["bold"]
        tags = {}
        for b in v["bullets"]:
            for s in b["spans"]:
                if s["phrase"] in b["bold"]:
                    for t in s["tags"]: tags[t] = tags.get(t, 0) + 1
        mix = ", ".join(f"{t} {c}" for t, c in sorted(tags.items(), key=lambda x: -x[1]))
        L.append(f"- **{n}** ({len(seq)} phrases; tags of bold phrases: {mix or 'none'}): " + " · ".join(seq))
    L.append("")

    # 5. keyword map
    if kws:
        L.append("## 5. JD keyword map (S = summary, K = skills, B = number of bullets, * = bold somewhere)\n")
        L.append("| Keyword | " + " | ".join(names) + " |"); L.append("|---" * (len(names) + 1) + "|")
        for k, p in kws.items():
            cells = []
            for n in names:
                v = V[n]; parts = []
                s = v.get("summary") or {"text": "", "bold": []}
                if kw_hits(s["text"], p): parts.append("S")
                if kw_hits(" ".join(x for _, vals in v["skills"] for x in vals), p): parts.append("K")
                nb = sum(1 for b in v["bullets"] if kw_hits(b["text"], p))
                if nb: parts.append(f"B{nb}")
                allbold = s["bold"] + [x for b in v["bullets"] for x in b["bold"]]
                star = "*" if any(kw_hits(x, p) for x in allbold) else ""
                cells.append((" ".join(parts) or "—") + star)
            L.append(f"| {k} | " + " | ".join(cells) + " |")
        L.append("")

    # 6. text differences
    L.append("## 6. Text differences (only bullets that differ; bold shown as **bold**)\n")
    ids = []
    for v in V.values():
        for b in v["bullets"]:
            if b["id"] not in ids: ids.append(b["id"])
    shown = 0
    for i in ids:
        vers = {}
        for n in names:
            b = next((b for b in V[n]["bullets"] if b["id"] == i), None)
            vers[n] = bolded(b["text"], b["bold"]) if b else "*(dropped)*"
        if len(set(vers.values())) == 1: continue
        shown += 1
        L.append(f"**{i}**\n")
        for n in names: L.append(f"- {n}: {vers[n]}")
        L.append("")
    if shown == 0: L.append("No wording or bolding differences." if len(V) > 1 else "(Only one variant: nothing to compare.)")
    sv = {n: json.dumps(V[n].get("summary")) for n in names}
    if len(set(sv.values())) > 1:
        L.append("**summary**\n")
        for n in names:
            s = V[n]["summary"]; L.append(f"- {n}: {bolded(s['text'], s['bold'])}")
        L.append("")

    out = a.out or os.path.join(a.dir, "compare.md")
    open(out, "w").write("\n".join(L) + "\n")
    print(f"wrote {out}")

    if a.sheet:
        try:
            from PIL import Image, ImageDraw, ImageFont
        except ImportError:
            sys.exit("Pillow not installed: no sheet")
        ims = []
        for n in names:
            p = os.path.join(a.dir, n + ".png")
            if not os.path.exists(p): print(f"no PNG for {n} (run assemble.py --pdf)"); continue
            im = Image.open(p).convert("RGB")
            if a.crop: im = im.crop((0, int(im.height * a.crop[0]), im.width, int(im.height * a.crop[1])))
            bar = Image.new("RGB", (im.width, 34), (178, 34, 34))
            try: font = ImageFont.truetype("DejaVuSans-Bold.ttf", 20)
            except OSError: font = ImageFont.load_default()
            ImageDraw.Draw(bar).text((10, 6), n, fill="white", font=font)
            card = Image.new("RGB", (im.width + 12, im.height + 34 + 12), (200, 200, 200))
            card.paste(bar, (6, 6)); card.paste(im, (6, 40)); ims.append(card)
        if ims:
            cols = min(len(ims), 4 if a.crop else 3); rws = (len(ims) + cols - 1) // cols
            w = max(i.width for i in ims); h = max(i.height for i in ims)
            sheet = Image.new("RGB", (w * cols, h * rws), "white")
            for k, im in enumerate(ims): sheet.paste(im, ((k % cols) * w, (k // cols) * h))
            sheet.save(a.sheet); print(f"wrote {a.sheet}")

if __name__ == "__main__":
    main()
