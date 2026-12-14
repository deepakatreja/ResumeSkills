# resume-content-tuner

Tune what a resume says and what stands out, with dials instead of rewrites.

1. Put every fact once in a tagged **bullet bank** (`bank-format.md`).
2. Describe variants as **dial profiles** (`knobs.md`): skills clustering, bullet clustering (grouped, sub-headings, labels), what to bold (JD keywords, tools, products, results) and how much, lean / result-first / tool-naming wordings, fewer bullets, merged bullets.
3. `scripts/assemble.py` builds each variant as LaTeX through the `latex-resume-typesetter` template, renders it, and fits it to one page by dropping the least JD-relevant optional bullets (never by shrinking type).
4. `scripts/compare.py` reports the variants side by side: checks, clustering, bold-skim, JD keyword map, orphan skills, invented numbers, bullets that break when reordered, and a screenshot sheet.

Needs Python 3 with PyYAML (and Pillow for sheets), plus lualatex (or pdflatex) and poppler-utils for `--pdf`.

```bash
cd example
python3 ../scripts/assemble.py bank.yaml profiles.yaml --out out --pdf --fit
python3 ../scripts/compare.py bank.yaml out --names current A_group B_subheads C_results --sheet out/sheet.png
```
