#!/usr/bin/env python3
"""Build every combination of font x alignment x heading style for a resume
template, run automatic quality checks, and make comparison sheets.

Usage:
  python3 build_variants.py resume.tex --out variants/ \
      [--fonts sourceserif xcharter source helvetica fira] [--engine auto|lualatex|pdflatex] [--align justified ragged] \
      [--headings smallcaps caps] [--keywords "forecasting models" "Python"]

Needs: lualatex or pdflatex (TeX Live with texlive-fonts-extra; lualatex is needed for
the real Source Serif 4, pdflatex falls back to Source Serif Pro),
pdftotext and pdftoppm (poppler-utils). Optional: Pillow for contact sheets.
Writes <out>/<font>_<align>_<headings>.pdf/.png, report.csv, and sheet_<font>.png.
"""
import argparse, csv, itertools, os, re, shutil, subprocess, sys

def run(cmd, cwd=None):
    return subprocess.run(cmd, cwd=cwd, capture_output=True, text=True)

def text_lines(pdf):
    return run(["pdftotext", "-layout", pdf, "-"]).stdout.splitlines()

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("tex")
    ap.add_argument("--out", default="variants")
    ap.add_argument("--fonts", nargs="+", default=["sourceserif", "xcharter", "source", "helvetica", "fira"])
    ap.add_argument("--engine", default="auto", choices=["auto", "lualatex", "pdflatex"],
                    help="auto = lualatex if installed, else pdflatex")
    ap.add_argument("--align", nargs="+", default=["justified", "ragged"])
    ap.add_argument("--headings", nargs="+", default=["smallcaps", "caps"])
    ap.add_argument("--keywords", nargs="*", default=[], help="phrases that must survive text extraction")
    ap.add_argument("--dpi", type=int, default=100)
    a = ap.parse_args()

    engine = a.engine if a.engine != "auto" else ("lualatex" if shutil.which("lualatex") else "pdflatex")
    for tool in (engine, "pdftotext", "pdftoppm", "pdfinfo"):
        if not shutil.which(tool):
            sys.exit(f"missing tool: {tool}")
    tex = os.path.abspath(a.tex); out = os.path.abspath(a.out)
    os.makedirs(out, exist_ok=True)
    rows = []
    for font, align, head in itertools.product(a.fonts, a.align, a.headings):
        job = f"{font}_{align}_{head}"
        defs = rf"\def\ResumeFont{{{font}}}\def\ResumeAlign{{{align}}}\def\ResumeHeadings{{{head}}}"
        r = run([engine, "-interaction=nonstopmode", "-halt-on-error", f"-jobname={job}",
                 f"-output-directory={out}", defs + rf"\input{{{tex}}}"], cwd=os.path.dirname(tex))
        pdf = os.path.join(out, job + ".pdf")
        if r.returncode or not os.path.exists(pdf):
            rows.append({"variant": job, "status": "COMPILE FAILED"}); continue
        log = open(os.path.join(out, job + ".log"), errors="ignore").read()
        overfull = re.findall(r"Overfull \\hbox \(([\d.]+)pt too wide", log)
        visible = [float(x) for x in overfull if float(x) > 1.0]   # <1pt is invisible
        pages = int(re.search(r"Pages:\s+(\d+)", run(["pdfinfo", pdf]).stdout).group(1))
        flat = " ".join(run(["pdftotext", pdf, "-"]).stdout.split())
        missing_kw = [k for k in a.keywords if k not in flat]
        lines = [l.strip() for l in text_lines(pdf) if l.strip()]
        # a "widow" = a wrapped line holding a single word (headings excluded: Title/UPPER case)
        widows = [l for l in lines if len(l.split()) == 1 and l[:1].islower()]
        rows.append({"variant": job, "status": "ok", "pages": pages,
                     "visible_overflows": len(visible), "double_hyphen_dashes": flat.count("--"),
                     "one_word_lines": len(widows), "missing_keywords": "; ".join(missing_kw)})
        run(["pdftoppm", "-r", str(a.dpi), "-png", "-singlefile", pdf, os.path.join(out, job)])
        for ext in (".aux", ".out"):
            p = os.path.join(out, job + ext)
            if os.path.exists(p): os.remove(p)
    with open(os.path.join(out, "report.csv"), "w", newline="") as f:
        keys = ["variant", "status", "pages", "visible_overflows", "double_hyphen_dashes", "one_word_lines", "missing_keywords"]
        w = csv.DictWriter(f, fieldnames=keys); w.writeheader(); w.writerows(rows)
    for r in rows:
        flag = "" if r.get("status") == "ok" and r.get("pages") == 1 and not r.get("visible_overflows") \
               and not r.get("double_hyphen_dashes") and not r.get("one_word_lines") and not r.get("missing_keywords") else "  <-- check"
        print({k: v for k, v in r.items() if v not in ("", None)}, flag)
    try:
        from PIL import Image, ImageDraw
    except ImportError:
        print("Pillow not installed: skipping contact sheets"); return
    for font in a.fonts:
        ims = []
        for align, head in itertools.product(a.align, a.headings):
            p = os.path.join(out, f"{font}_{align}_{head}.png")
            if not os.path.exists(p): continue
            im = Image.open(p).convert("RGB"); im = im.resize((im.width * 3 // 4, im.height * 3 // 4))
            d = ImageDraw.Draw(im); d.rectangle([0, 0, im.width - 1, im.height - 1], outline="red", width=2)
            d.text((8, 6), f"{font} | {align} | {head}", fill="red"); ims.append(im)
        if not ims: continue
        cols = 2; rws = (len(ims) + 1) // 2; w, h = ims[0].size
        sheet = Image.new("RGB", (w * cols, h * rws), "white")
        for i, im in enumerate(ims): sheet.paste(im, ((i % cols) * w, (i // cols) * h))
        sheet.save(os.path.join(out, f"sheet_{font}.png"))
    print(f"wrote {out}/report.csv and contact sheets")

if __name__ == "__main__":
    main()
