---
name: resume-content-tuner
description: Tune resume content with dials (cluster skills and bullets by theme, choose what to bold - JD keywords, tools, products or results - bold density, result-first or lean wording, merged bullets) from a tagged bullet bank; diagnose the current resume, build variants side by side as text or rendered PDFs, fit each to one page by dropping the least JD-relevant bullets, and check bold-skim, keyword coverage, orphan skills and invented numbers
---

# Resume Content Tuner

## When to Use This Skill

Use this skill when the user wants to:
- Group related technologies (LSTM, SARIMA, Prophet → "Time-series forecasting") in skills, or keep bullets about the same kind of work together
- Change what stands out: bold the JD keywords, the tools, the products, or the results; more or less bold
- Try more or fewer bullets, more or fewer numbers, result-first wording, merged bullets
- Compare several content versions of a resume side by side before choosing
- Mentions: "cluster", "group skills", "what should I bold", "highlight the tech stack", "too much bold", "fewer bullets", "more quantified", "compare versions", "tweak my resume"

Pairs with: `latex-resume-typesetter` (the page design this skill renders into), `resume-tailor` / `job-description-analyzer` (which JD keywords matter), `resume-bullet-writer` / `resume-quantifier` (writing the alternative wordings), `resume-version-manager` (saving the chosen dial profile per application).

## Files

| File | Purpose |
|---|---|
| `bank-format.md` | How to write the bullet bank: one YAML file holding every fact once, with tagged phrases and alternative wordings |
| `knobs.md` | Every dial, its levels, and what it does on the page |
| `scripts/assemble.py` | Bank + dial profiles → one `.tex` per variant (+ PDF, PNG and checks with `--pdf`; one-page fitting with `--fit`) |
| `scripts/compare.py` | Side-by-side report: dials, checks, clustering, bold-skim, JD keyword map, text differences; image sheet with `--sheet` |
| `example/` | A fictional bank and profiles (Alex Morgan) to try the tools |

## Workflow

### 1. Build the bank (once per person, updated per JD)
Read the user's source documents and write `bank.yaml` (see `bank-format.md`). Rules:
- Every number and claim must come from the sources. Put the source in each bullet's `source:` field.
- Tag phrases with `[[phrase|tags]]`: `t` tech, `p` product, `r` result, `m` metric, `c` client, `k` JD keyword, `*` bold in today's resume.
- Every bullet must **stand alone**. "Productionized **it**…" or "for **the same** client" breaks as soon as clustering moves the bullet. `compare.py` flags these.
- Add `jd_keywords:` from the job description (use `job-description-analyzer`).
- Write alternative wordings (`alt: lean / result_first / tech`) only for bullets where they make a real difference. The wordings are where your effort goes; everything else is mechanical.

Keep the user's real bank private (their scratch folder or drive), never in a public repo.

### 2. Diagnose the resume as it is
Make a profile that reproduces it (`bold: [current]`, `bold_per_bullet: 99`, `exp_cluster: none`, `skills_cluster: flat`), build it with `--pdf`, check that its text matches the existing PDF, then run `compare.py` on that single variant. Report in plain words, for example:
- "Your bullets at your current employer switch theme 6 times; forecasting bullets are split in 3 places."
- "27% of words are bold (8–15% reads best); bold is mostly numbers, while 'geospatial dashboard', a JD match, isn't bold."
- "7 skills are listed but no bullet proves them: GeoPandas, Shapely, Folium…"
- "'stakeholder management' (JD) appears nowhere."

### 3. Ask the dials
Use AskUserQuestion with multi-select so the user picks which options go into the comparison. Default questions (adapt to the diagnosis; mention the numbers from step 2 in each question):
1. **Clustering**: group silently · italic sub-headings · theme label on each bullet · skills by method family
2. **Bold**: JD keywords + products · results + metrics · tech/tools · lighter (1 per bullet)
3. **Wording**: name the tools · result-first · leaner · merge related bullets · fewer bullets
4. **Preview**: render PDFs side by side · text table first (see step 4)

Build at most 4–5 variants plus the current one: vary one thing at a time, then one combined variant. Don't build every combination.

### 4. Choose the preview mode (token rule)
Variants are small patches over the bank, so writing them costs the same either way. Rendering and the checks are scripts. The only extra cost of a PDF preview is looking at screenshots (about 1.5–3K input tokens per page image), so:

| Variants change | Preview | Why |
|---|---|---|
| Look: bold, clustering, sub-headings, layout | Render PDFs directly (`--pdf --fit`, `--sheet`) | Can only be judged by seeing; same cost |
| Words: result-first, lean, JD phrasing | Text table first (`compare.py` section 6 without `--pdf`), then render the winner | Words are easier to compare in a table |
| Mixed, or more than 4 variants | Text table first, then render the top 2–3 | Fewer screenshots |

When rendering, look at a cropped sheet of the changed sections (`--crop 0.17 0.66`) rather than full pages. Send the sheet and `compare.md` to the user; you don't need to inspect every image yourself, because the checks are automatic.

### 5. Build, fit and compare
```bash
python3 scripts/assemble.py bank.yaml profiles.yaml --out v1 --pdf --fit
python3 scripts/compare.py bank.yaml v1 --names current A B C --sheet v1/sheet.png
python3 scripts/compare.py bank.yaml v1 --names current A B C --sheet v1/sheet_exp.png --crop 0.17 0.66
```
`--fit` never shrinks fonts or spacing. If a variant runs over a page, it drops optional bullets (priority 2+, fewest JD keywords first), then puts back any that still fit, most valuable first. It reports what it dropped. Always tell the user what each variant **cost**, e.g. "sub-headings fit only by dropping the internship, side-project and mentoring bullets".

### 6. Read the report with the user
`compare.md` sections: dials · checks · clustering · bold-skim · JD keyword map · text differences. Points to raise:
- Any `<-- check` row: second page, overflow, one-word line (fix by rewording the bullet in the bank)
- **New numbers vs bank**: a number in an alternative wording that isn't in the original. Confirm it with the user or remove it.
- **Leans on previous bullet**: reword so it stands alone.
- **Keywords missing** or **only in skills**: suggest a truthful bullet change.
- A JD keyword lost because the fit solver dropped its bullet (e.g. mentoring)

### 7. Combine and finish
Dials are independent, so "B's wording with C's bolding" is just a new profile. Build the final one with `--pdf`, run the `latex-resume-typesetter` verification (one page, `pdftotext` keywords, en dashes), and save the winning profile next to the bank for the next application.

## Rules
- Never invent facts, numbers, tools or clients. Alternative wordings may reorder, trim, merge or name tools the sources confirm.
- Never shrink fonts below 10pt, margins below 0.5in, or spacing to fit. Cut content instead, and say what was cut.
- Bold works only if it is rare: aim for 8–15% of words and at most 2 phrases per bullet. Bold a phrase only once on the page.
- Sub-headings cost about one line each. Use them only when the role has 6+ bullets across 3+ themes.
