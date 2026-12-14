---
name: resume-content-tuner
description: Build and tune a resume from a JD and source documents - intake questions, a private master bullet bank plus a per-job JD overlay, then dials (cluster skills and bullets by theme, choose what to bold - JD keywords, tools, products or results - bold density, result-first or lean wording, merged bullets) from a tagged bullet bank; diagnose the current resume, build variants side by side as text or rendered PDFs, fit each to one page by dropping the least JD-relevant bullets, and check bold-skim, keyword coverage, orphan skills and invented numbers
---

# Resume Content Tuner

## When to Use This Skill

Use this skill when the user wants to:
- Group related technologies (LSTM, SARIMA, Prophet → "Time-series forecasting") in skills, or keep bullets about the same kind of work together
- Change what stands out: bold the JD keywords, the tools, the products, or the results; more or less bold
- Try more or fewer bullets, more or fewer numbers, result-first wording, merged bullets
- Compare several content versions of a resume side by side before choosing
- Build a resume for a new job from a JD and source documents, keeping a reusable master bullet bank
- Mentions: "build my resume for this JD", "bullet bank", "cluster", "group skills", "what should I bold", "highlight the tech stack", "too much bold", "fewer bullets", "more quantified", "compare versions", "tweak my resume"

Pairs with: `latex-resume-typesetter` (the page design this skill renders into), `resume-tailor` / `job-description-analyzer` (which JD keywords matter), `resume-bullet-writer` / `resume-quantifier` (writing the alternative wordings), `resume-version-manager` (saving the chosen dial profile per application).

## Files

| File | Purpose |
|---|---|
| `bank-format.md` | How to write the bullet bank (one YAML file holding every fact once, with tagged phrases and alternative wordings) and the per-job `jd.yaml` |
| `knobs.md` | Every dial, its levels, and what it does on the page |
| `scripts/assemble.py` | Bank + dial profiles → one `.tex` per variant (+ PDF, PNG and checks with `--pdf`; one-page fitting with `--fit`) |
| `scripts/compare.py` | Side-by-side report: dials, checks, clustering, bold-skim, JD keyword map, text differences; image sheet with `--sheet` |
| `example/` | A fictional bank, JD overlay and profiles (Alex Morgan) to try the tools |

## Where things live

Two kinds of files, kept apart:

| File | One per | Holds |
|---|---|---|
| `bank.yaml` (master bank) | person | Every fact once, with its source. No job-specific tags. Grows with each application. |
| `jd.yaml` | application | The job's keywords, extra JD phrases, priority changes (see `bank-format.md`) |
| `profiles.yaml` | application | The dial settings tried, and the winner |
| PDF, `.tex`, Google Doc | application | The deliverables, nothing else |

Store them in the user's private storage (Google Drive if connected), **never in a public repo**. Suggested layout:

```
Resume/
  _bank/bank.yaml                        master bank
  _bank/applications/<org-role>/         jd.yaml, profiles.yaml, the JD text
  <Org - Role>/                          PDF, .tex, Google Doc only
```

The session's scratch folder is temporary: upload the bank and overlay before the session ends. The Drive connector can't edit a file's content in place, so to save a new version upload it and trash the old one (only files the connector made can be trashed).

## Workflow

The user answers three rounds of questions: **facts** (step 1), **dials** (step 4) and **pick** (step 6). Design (font, alignment, separator) is not asked: the `latex-resume-typesetter` defaults apply unless the user asks to change them.

### 1. Intake: read everything, then ask about facts (round 1)
Collect the JD and the source documents (old resumes, LinkedIn export, project notes; Drive files or uploads). If a master bank already exists, load it first: only new or changed facts need questions.

1. Analyse the JD (`job-description-analyzer`): must-have and nice-to-have keywords, the role's themes.
2. Draft the bank from the sources (step 2) and the `jd.yaml` (step 3), then run `assemble.py bank.yaml --jd jd.yaml --jd-check`. It lists every JD keyword with the bullets that prove it, `skills/summary only`, or `NO EVIDENCE`.
3. Ask one AskUserQuestion round, built from what you found. Typical questions:
   - **Conflicts:** two sources disagree ("~27M records" vs "25M"). Which is right?
   - **Missing numbers:** a claim with no number. Is there one, or keep it qualitative?
   - **JD gaps:** each `NO EVIDENCE` keyword. "The JD asks for stakeholder management. Do you have a real example?" Add only what the user confirms, with `source: user answer, <date>`.
   - **Sensitivity:** client names, revenue, anything to anonymise or leave out.
   Don't ask what the sources already answer.

### 2. Build or update the master bank
Write `bank.yaml` (see `bank-format.md`). Rules:
- Every number and claim must come from the sources or the user's answers. Put the source in each bullet's `source:` field.
- Tag phrases with `[[phrase|tags]]`: `t` tech, `p` product, `r` result, `m` metric, `c` client, `*` bold in today's resume. **Don't tag JD keywords in the bank**: `jd.yaml` does that per job.
- Every bullet must **stand alone**. "Productionized **it**…" or "for **the same** client" breaks as soon as clustering moves the bullet. `compare.py` flags these.
- Write alternative wordings (`alt: lean / result_first / tech`) only for bullets where they make a real difference. The wordings are where your effort goes; everything else is mechanical.
- Updating an existing bank: add new facts as new bullets or `alt` wordings, never overwrite a sourced fact without the user's say-so.

### 3. Write the JD overlay
Write `jd.yaml` for this application: `keywords` (keyword → text patterns), `phrases` for JD matches no pattern catches, `skills` that count as JD skills, and `priority` changes (e.g. make the mentoring bullet must-keep when the JD asks for mentoring). Pass it to every command with `--jd jd.yaml`. Re-run `--jd-check` until every keyword is either proven or confirmed missing by the user.

### 4a. Diagnose the resume as it is
Make a profile that reproduces it (`bold: [current]`, `bold_per_bullet: 99`, `exp_cluster: none`, `skills_cluster: flat`), build it with `--pdf`, check that its text matches the existing PDF, then run `compare.py` on that single variant. Report in plain words, for example:
- "Your bullets at your current employer switch theme 6 times; forecasting bullets are split in 3 places."
- "27% of words are bold (8–15% reads best); bold is mostly numbers, while 'geospatial dashboard', a JD match, isn't bold."
- "7 skills are listed but no bullet proves them: GeoPandas, Shapely, Folium…"
- "'stakeholder management' (JD) appears nowhere."

### 4b. Ask the dials (round 2)
Building from scratch, there is no "resume as it is": diagnose a plain baseline profile (`exp_cluster: none`, `bold: [jd, result]`, `bold_per_bullet: 2`) instead.

Use AskUserQuestion with multi-select so the user picks which options go into the comparison. Default questions (adapt to the diagnosis; mention the numbers from step 4a in each question):
1. **Clustering**: group silently · italic sub-headings · theme label on each bullet · skills by method family
2. **Bold**: JD keywords + products · results + metrics · tech/tools · lighter (1 per bullet)
3. **Wording**: name the tools · result-first · leaner · merge related bullets · fewer bullets
4. **Preview**: render PDFs side by side · text table first (see step 4)

Build at most 4–5 variants plus the current one: vary one thing at a time, then one combined variant. Don't build every combination.

### 4c. Choose the preview mode (token rule)
Variants are small patches over the bank, so writing them costs the same either way. Rendering and the checks are scripts. The only extra cost of a PDF preview is looking at screenshots (about 1.5–3K input tokens per page image), so:

| Variants change | Preview | Why |
|---|---|---|
| Look: bold, clustering, sub-headings, layout | Render PDFs directly (`--pdf --fit`, `--sheet`) | Can only be judged by seeing; same cost |
| Words: result-first, lean, JD phrasing | Text table first (`compare.py` section 6 without `--pdf`), then render the winner | Words are easier to compare in a table |
| Mixed, or more than 4 variants | Text table first, then render the top 2–3 | Fewer screenshots |

When rendering, look at a cropped sheet of the changed sections (`--crop 0.17 0.66`) rather than full pages. Send the sheet and `compare.md` to the user; you don't need to inspect every image yourself, because the checks are automatic.

### 5. Build, fit and compare
```bash
python3 scripts/assemble.py bank.yaml profiles.yaml --jd jd.yaml --out v1 --pdf --fit
python3 scripts/compare.py bank.yaml v1 --jd jd.yaml --names current A B C --sheet v1/sheet.png
python3 scripts/compare.py bank.yaml v1 --jd jd.yaml --names current A B C --sheet v1/sheet_exp.png --crop 0.17 0.66
```
`--fit` never shrinks fonts or spacing. If a variant runs over a page, it drops optional bullets (priority 2+, fewest JD keywords first), then puts back any that still fit, most valuable first. It reports what it dropped. Always tell the user what each variant **cost**, e.g. "sub-headings fit only by dropping the internship, side-project and mentoring bullets".

### 6. Read the report with the user, then pick (round 3)
`compare.md` sections: dials · checks · clustering · bold-skim · JD keyword map · text differences. Points to raise:
- Any `<-- check` row: second page, overflow, one-word line (fix by rewording the bullet in the bank)
- **New numbers vs bank**: a number in an alternative wording that isn't in the original. Confirm it with the user or remove it.
- **Leans on previous bullet**: reword so it stands alone.
- **Keywords missing** or **only in skills**: suggest a truthful bullet change.
- A JD keyword lost because the fit solver dropped its bullet (e.g. mentoring)

Ask the pick as one AskUserQuestion: which variant (or which mix: "B's wording with C's bold"), and confirm every flagged new number or reworded claim.

### 7. Combine, finish and save
Dials are independent, so "B's wording with C's bolding" is just a new profile. Build the final one with `--pdf`, run the `latex-resume-typesetter` verification (one page, `pdftotext` keywords, en dashes).

Then save, in the layout above:
1. The deliverables (PDF, `.tex`, and a Google Doc with the same text if the user wants one) in the application's folder.
2. `jd.yaml`, `profiles.yaml` (winner marked in its `note`) and the JD text in `_bank/applications/<org-role>/`.
3. The updated master `bank.yaml`: every fact the user confirmed this round is now in it, so the next application starts richer.

Hand-edits made to the final `.tex` (a last rewording) go back into the bank as the bullet's text or an `alt`, or they are lost next time.

## Rules
- Never invent facts, numbers, tools or clients. Alternative wordings may reorder, trim, merge or name tools the sources confirm.
- Never shrink fonts below 10pt, margins below 0.5in, or spacing to fit. Cut content instead, and say what was cut.
- Bold works only if it is rare: aim for 8–15% of words and at most 2 phrases per bullet. Bold a phrase only once on the page.
- Sub-headings cost about one line each. Use them only when the role has 6+ bullets across 3+ themes.
