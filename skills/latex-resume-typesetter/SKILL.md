---
name: latex-resume-typesetter
description: Typeset a one-page, ATS-safe resume in LaTeX with a tested design (Source Serif 4, justified text, small-caps headings), switchable to XCharter / Source Sans / Helvetica / Fira, ragged-right, or ALL-CAPS headings; build and score every design combination, and catch the common LaTeX resume bugs (95%-scaled Helvetica, "--" dates, letter-spaced headings, one-word lines)
---

# LaTeX Resume Typesetter

## When to Use This Skill

Use this skill when the user wants to:
- Turn resume content into a polished one-page PDF with LaTeX
- Fix how a LaTeX resume looks: fonts, spacing between sections, heading sizes, line wrapping
- Compare several visual designs of the same resume and pick one
- Mentions: "LaTeX resume", "pdflatex", "lualatex", "Overleaf resume", "resume typography", "font for resume", "justified vs ragged", "section spacing", "small caps"

For the words on the page (bullets, keywords, tailoring), use `resume-bullet-writer`, `resume-tailor` and `resume-ats-optimizer` first. This skill handles how the page looks once the content is settled.

## What's in this skill

| File | Purpose |
|---|---|
| `template/resume.tex` | The tested template, with five switches and every fix built in. Fictional sample content. |
| `scripts/build_variants.py` | Builds every combination of the switches, runs automatic checks, renders PNGs and 2x2 comparison sheets |
| `report/REPORT.md` | Plain-language study: how 16 designs were built, checked and scored, with screenshots |

## The five switches

Set them at the top of `template/resume.tex`, or from the command line without editing:

```bash
lualatex "\def\ResumeFont{source}\def\ResumeAlign{ragged}\def\ResumeHeadings{smallcaps}\input{resume.tex}"
```

The template builds with **LuaLaTeX** (recommended) or pdfLaTeX. Only the default font cares: under LuaLaTeX (or XeLaTeX) `sourceserif` is the real Source Serif 4; under pdfLaTeX, or if the Source Serif 4 files are missing, it falls back to Source Serif Pro, the same design without optical sizes. Every other font looks the same on both engines.

| Switch | Options | Default |
|---|---|---|
| `\ResumeFont` | `sourceserif` (Source Serif 4), `xcharter` (serif), `source` (Source Sans), `helvetica`, `fira` (Fira Sans) | `sourceserif` |
| `\ResumeAlign` | `justified` (both edges straight), `ragged` (straight left edge, natural right edge) | `justified` |
| `\ResumeHeadings` | `smallcaps`, `caps` (ALL CAPS); applies to section headings **and the name** (type the name in normal case) | `smallcaps` |
| `\ResumeSep` | `bullet` (• middle dot), `pipe` (bold \|, sits on the baseline), `dot` (·), `space` (wide gap only) | `bullet` |
| `\ResumeLayout` | `oneline` (Company \| Title \| Place … dates), `stacked` (Company … dates, then *Title* … *Place* on a second line) | `oneline` |

**Which to choose** (from the study in `report/REPORT.md`, plus a later bold test):
- **Source Serif 4 + justified + small caps** is the default. It has the same academic, paper-like feel as XCharter, which suits research, policy, university and consulting roles, plus a real heavy Bold, so bolded keywords and results stand out in a quick skim.
- **XCharter + justified + small caps** scored best in the original study (46/50), but XCharter has only one, light Bold: bolded phrases look grey rather than black. A thin outline stroke on the bold can make up for it, but that is a workaround; switching to Source Serif 4 fixes it properly.
- **Source Sans + ragged + small caps** came second (45/50) and is the best sans-serif choice, suited to tech companies and startups.
- Pair **serif with justified** and **sans-serif with ragged**. Sans fonts showed visibly squeezed or stretched lines when justified.
- Small caps beat ALL CAPS in every font.
- `stacked` gives the title and place their own line (italic). It reads more calmly but costs one line per role; use `oneline` when space is tight.

To change the content itself (clustering, what to bold, fewer bullets), use `resume-content-tuner`, which renders through this template.

## Fixed settings (same for every design)

| Setting | Value | Why |
|---|---|---|
| Body text | 10pt | `resume-formatter`: "Minimum readable: 10pt" |
| Name : heading : role line : body | 21 : 12 : 10 : 10pt (about 2.1 : 1.2 : 1 : 1) | `resume-formatter` ranges (name 16–20, headers 12–14, body 10–12); RenderCV and Awesome-CV templates use larger names |
| Margins / page | 0.5in, A4 (use `letterpaper` for US) | `resume-formatter`: 0.5–1in |
| Line spacing | `\linespread{1.06}` | `resume-formatter`: 1.0–1.15 |
| Section heading spacing | 12pt above, 0.5pt rule 2pt below the heading, 5pt to the content | Space above clearly larger than below, so the heading belongs to its own section (RenderCV 0.5cm/0.3cm, Awesome-CV 3mm/2.5mm) |
| Between roles / between bullets | 3pt / 0.5pt | Entries more separated than bullets (RenderCV) |
| Dates | `\small`, right-aligned | Less visual weight than titles |
| Hyphenation | Off | A split keyword ("geo-spatial") can break ATS keyword search |
| Ligatures | Off (`\DisableLigatures`) | "fi"/"ff" stay real letters in extracted text |
| Text extraction | pdfLaTeX: `glyphtounicode`, `\pdfgentounicode=1`, `\pdfinterwordspaceon`; LuaLaTeX does this by itself | Real Unicode letters and real spaces when an ATS reads the PDF |
| `microtype` | protrusion + expansion | Smoother line endings, more even word gaps |

## Known traps (each one happened in the original study)

1. **Helvetica is usually 95% size.** Most templates load `\usepackage[scaled]{helvet}`. `scaled` shrinks Helvetica to 0.95, so "10pt" text is really 9.5pt, below the 10pt minimum. Load `\usepackage{helvet}` without `[scaled]`. If you inherit a template, search for `scaled` first.
2. **Turning off ligatures also breaks `--`.** In LaTeX, `--` becomes an en dash through a ligature, so `\DisableLigatures` makes dates show "2019 -- 2021". Write `\textendash{}` for every range.
3. **The "no short last line" rule must stay inside lists.** Limiting `\parfillskip` globally also stretches one-line headings into letter-spaced text. Apply it only through `\setlist[itemize]{before=...}`. In ragged mode the register is `\RaggedRightParfillskip`.
4. **The rule removes the problem only partly.** It discourages one-word last lines but can't always prevent them. Always run the checker and fix any flagged line by rewording, after the design is chosen, since each font wraps differently.
5. **Nested brackets in `\titleformat`.** `[\vspace{-2pt}\titlerule[0.5pt]]` breaks titlesec's argument parsing ("Missing \begin{document}"). Wrap it: `[{\vspace{-2pt}\titlerule[0.5pt]}]`.
6. **`%` comments swallow settings.** Anything after `%` on a line is ignored. Keep each setting on its own line, before any comment.
7. **Fira Sans defaults to old-style numbers** ("4 years" sits low). Load it with `lining`.
8. **Small caps need a font that has them.** Source Serif, XCharter, Source Sans and Fira have real small caps; Helvetica's are weaker, so it gains the least from them. IBM Plex and Lato have none (LaTeX silently prints normal letters). Under LuaLaTeX, small-caps text extracts as capitals ("ALEX MORGAN"), which ATS reads fine.
9. **Heading too close to its rule.** `\vspace` of -4pt or more under the heading makes the text sit on the line; -2pt leaves visible air.
10. **Separators: a typed `|` dips below the text, and a drawn line renders unevenly.** The pipe hangs below the baseline, so between fields it pokes under the line the words sit on. A drawn `\rule` fixes the bottom, but a 1pt rule lands between screen pixels and shows up 1 or 2 pixels wide, so some separators look bolder than others. `\ResumeSep{pipe}` uses the font's own bold `|`, raised onto the baseline and resized to ascender height (`\resizebox{\width}{\fontcharht\font`l}{\raisebox{\depth}{\bfseries\textbar}}`, needs `graphicx`); it renders evenly but looks slightly short next to capitals. The default `\ResumeSep{bullet}` (•) avoids the problem entirely: it sits at mid-height, so there is no edge to line up, it separates as clearly as a bold pipe, and it extracts as "•" for ATS. `space` extracts as separate words with no separator, so prefer it only for print.
11. **Check the bold, not just the body.** A font can look right in body text and still have a weak Bold. Zoom into a bullet with several bold phrases: the bold should read as clearly darker at a glance. XCharter's does not; Source Serif 4, Source Sans, Fira and IBM Plex do.

## Workflow

1. **Install** (Debian/Ubuntu):
   ```bash
   apt-get install -y --no-install-recommends texlive-latex-base texlive-latex-recommended texlive-latex-extra texlive-fonts-recommended texlive-fonts-extra lmodern poppler-utils
   ```
   Add `texlive-luatex` for LuaLaTeX. `texlive-fonts-extra` (about 630 MB download) provides XCharter, Source Serif Pro, Source Sans and Fira. Source Serif 4 is the TeX Live package `sourceserif4` (TeX Live 2023 and later; Overleaf has it). On older systems, download the OTF files from Adobe's `adobe-fonts/source-serif` GitHub release and put `SourceSerif4-Regular/It/Bold/BoldIt.otf` next to `resume.tex`. In Overleaf, set the compiler to LuaLaTeX (Menu > Compiler).
2. **Fill the template.** Copy `template/resume.tex`, replace the sample content, and keep using `\role{Company}{Title}{Place}{Dates}` (and `\subrole{Title}{Place}{Dates}` for another title at the same employer) and `\textendash{}` in dates.
3. **Build every design and run the checks:**
   ```bash
   python3 scripts/build_variants.py resume.tex --out variants/ --keywords "forecasting models" "Python" "SQL"
   ```
   It writes one PDF and PNG per design, `report.csv`, and `sheet_<font>.png` comparison sheets. Any row marked `<-- check` has a problem: more than one page, an overflow wider than 1pt, "--" in the text, a one-word line, or a missing keyword.
4. **Look at the sheets and score them.** Use the rubric in `report/REPORT.md` (readability, hierarchy, wrapping, spacing, fit for the audience; 10 points each). Zoom into the densest bullets of the top two before deciding: justified gaps that look fine as thumbnails can be uneven up close.
5. **Fix flagged lines by rewording,** then rebuild only the chosen design, for example:
   ```bash
   lualatex "\def\ResumeFont{sourceserif}\def\ResumeAlign{justified}\def\ResumeHeadings{smallcaps}\input{resume.tex}"
   ```
6. **Verify before sending:** `pdfinfo resume.pdf` shows `Pages: 1`; `grep -c Overfull resume.log` returns 0, or only sub-1pt overflows; `pdftotext resume.pdf -` shows every keyword intact and dates with a real en dash.

## Rules

- One page, one column, standard section names (Summary, Skills, Experience, Education).
- If it runs over a page, cut words. Don't shrink the font below 10pt, narrow the margins below 0.5in, or squeeze the spacing (the `docx` skill's rule).
- Never put text in images, tables or text boxes. Everything must survive `pdftotext`.
- Use the `₹` sign only with fonts that have it. pdfLaTeX's standard fonts don't, so write "INR" (safe in every font and every ATS).
