# How Should a One-Page Resume Look? Testing 16 Designs of the Same Resume

> **Update:** the template's default font is now **Source Serif 4** (`\ResumeFont{sourceserif}`). XCharter still won this study on overall looks, but a later close-up test showed its only Bold is light and looks grey next to the body text, so bolded keywords don't stand out in a quick skim. Source Serif 4 keeps the same serif, justified, small-caps look with a real heavy Bold. The study below is unchanged.

*A plain-language study report from the `latex-resume-typesetter` skill. No typography background needed.*

---

## Abstract

We took one real one-page resume for a senior data-science role and typeset it in **16 different designs**: 4 fonts × 2 ways of aligning text × 2 styles of section heading. Every other setting (text size, margins, spacing, heading sizes) was fixed to values recommended by resume guides and established LaTeX resume templates. Each design was first **checked automatically** (one page, nothing spilling into the margin, every keyword still readable by hiring software) and then **scored by eye** on five criteria, out of 50.

All 16 passed the automatic checks, so the scores rest on looks. The winner was **XCharter (a serif font) with justified text and small-caps headings, at 46/50**, narrowly ahead of **Source Sans (a sans-serif font) with ragged-right text and small-caps headings, at 45/50**. Building the designs also exposed **four bugs** that appear in many LaTeX resumes, plus one common mistake that quietly shrinks Helvetica to 95% size.

> **Privacy note.** The scores come from the study on the real resume. The screenshots here were regenerated with the same pipeline from a **fictional sample resume** ("Alex Morgan") with the same structure and length, so no personal details are published.

---

## 1. Why this matters

A recruiter's first pass over a resume often takes seconds, and before that, hiring software (an *Applicant Tracking System*, or **ATS**) usually reads the PDF as plain text to search for keywords. So a resume has two readers:

1. **The software**, which only sees text. Anything that garbles the text (words split by hyphens, letters glued together, dates shown as "--") can cost a keyword match.
2. **The person**, who decides in seconds whether the page looks clear and professional. Sizes, spacing and alignment decide where their eye goes first.

This study looks for a design that serves both readers.

---

## 2. Key terms in plain language

| Term | What it means |
|---|---|
| **Serif / sans-serif** | Serif fonts have small strokes at the ends of letters, like a printed book (XCharter). Sans-serif fonts don't, like most websites and apps (Source Sans, Helvetica, Fira). |
| **Justified** | Every full line is stretched so both the left and right edges form straight vertical lines, as in a newspaper. The spaces between words vary a little to make that happen. |
| **Ragged-right** | Lines end wherever the last word ends, so the right edge is uneven; spaces between words are always equal. This is what most emails and Word documents do. |
| **Small caps** | Headings in capital letters where the "lowercase" letters are smaller capitals, as in **S**UMMARY. Calmer than ALL CAPS. |
| **Type scale** | The ratio between sizes: name vs. section headings vs. job titles vs. body text. |
| **One-word line (widow)** | A bullet whose last line holds a single word, such as "planning". It wastes a whole line and looks unfinished. |
| **Overflow** | A line too long to fit, which pokes into the margin. |
| **Hyphenation** | Splitting a word across two lines with a hyphen ("geo-spatial"). Bad for ATS keyword search. |
| **Ligature** | Two letters printed as one joined shape (fi, ff). ATS software can misread them, and in LaTeX `--` becoming an en dash (–) also works through a ligature. |

**Figure 1. Justified vs. ragged-right, same font and same words.** In the justified version, every full line ends exactly at the right margin.

![Justified vs ragged](img/fig_justified_vs_ragged.jpg)

---

## 3. Method

### 3.1 What stayed the same in all 16 designs

These values came from the `resume-formatter` skill, the anthropics `frontend-design` skill, and the source code of well-known LaTeX resume templates (Jake's Resume, RenderCV, Awesome-CV, moderncv).

| Setting | Value | Reason |
|---|---|---|
| Body text | 10pt | The minimum readable size in resume guides |
| Name / section heading / role line / body | 21 / 12 / 10 / 10pt | A clear hierarchy without shouting; roughly 2.1 : 1.2 : 1 : 1 |
| Margins | 0.5 inch | Recommended range is 0.5–1 inch |
| Line spacing | 1.06 | Recommended range is 1.0–1.15 |
| Around section headings | 12pt above, a thin 0.5pt line 2pt below the heading, then 5pt to the content | Each heading should sit closer to its own section than to the one before |
| Between jobs / between bullets | 3pt / 0.5pt | Jobs separate more clearly than bullets |
| Summary | Cut from 5 lines to 3 | Guides suggest 2–4 lines |
| Hyphenation, ligatures | Off | Keeps every keyword intact for ATS |

### 3.2 What changed

| Factor | Options |
|---|---|
| Font | XCharter (serif), Source Sans, Helvetica, Fira Sans |
| Alignment | Justified, ragged-right |
| Headings | Small caps, ALL CAPS |

4 × 2 × 2 = **16 designs**, built automatically from one template (`scripts/build_variants.py`).

### 3.3 Automatic checks (pass or fail)

- **Exactly one page**
- **No visible overflow** (any overflow wider than 1 point, about 0.35 mm)
- **No one-word lines** in bullets
- **Real en dashes** in dates (no "--" in the extracted text)
- **Every keyword survives text extraction**: we ran `pdftotext`, the same kind of extraction an ATS does, and searched for 10 key phrases

### 3.4 Visual scoring (out of 50)

Each design got 0–10 on five criteria, judged from full-page screenshots, with close-ups of the densest bullets for the top contenders:

| Criterion | Question asked |
|---|---|
| Readability | Is the text comfortable to read at normal size? |
| Hierarchy | Can you tell name > section > job > detail at a glance? |
| Wrapping | Are word gaps even, the right edge tidy, and no awkward line endings? |
| Spacing | Does each heading clearly belong to its section? Is space used evenly? |
| Fit | Does the look suit the audience? Here: a university-run research lab. For a tech startup, this column would favour sans-serif fonts. |

---

## 4. Bugs found along the way

Building all 16 designs from one template surfaced problems that were hard to spot in a single PDF. All are fixed in `template/resume.tex`, and they're common in LaTeX resumes generally.

**Bug 0, Helvetica at 95% size.** Most templates load Helvetica with the `scaled` option, which shrinks it to 95%. Text that claims to be 10pt is really 9.5pt, below the readability minimum. Loading `helvet` without `[scaled]` fixes it.

![Helvetica scaled vs unscaled](img/fig_helvetica_95_percent.jpg)

**Bug 1, "--" instead of a dash.** Switching off ligatures (good for ATS) also switched off the shortcut that turns `--` into an en dash, so dates read "Jan 2022 -- Present". Writing `\textendash{}` fixes it.

![En dash bug](img/fig_bug_en_dash.jpg)

**Bug 2, letter-spaced headings.** A setting meant to stop one-word last lines in bullets was applied to the whole document. On short one-line headings it spread the words apart ("Technical  Skills") and stretched the summary. Applying it only inside bullet lists fixes it.

![Spaced headings bug](img/fig_bug_spaced_headings.jpg)

**Bug 3, heading sitting on its line.** The line under each heading was pulled up too far, so the heading touched it. A 2pt gap fixes it.

![Rule spacing bug](img/fig_bug_rule_spacing.jpg)

**Bug 4, old-style numbers in Fira.** Fira Sans prints numbers in a "lowercase" style by default ("4 years" sits low). The `lining` option fixes it.

**A limit worth knowing:** the setting that discourages one-word last lines can't always prevent them, because each font wraps differently. The skill's checker flags any that remain, and the fix is to reword the bullet slightly once a design is chosen.

---

## 5. Results

### 5.1 Automatic checks

All 16 designs passed: one page, no visible overflow, no one-word lines, real en dashes, and all 10 keywords intact. Blank space left at the bottom of the page was 3.6–4.4%. **The automatic checks couldn't separate the designs, so the decision rests on how they look.**

### 5.2 Visual scores

| Rank | Font | Alignment | Headings | Readability | Hierarchy | Wrapping | Spacing | Fit | **Total /50** |
|---|---|---|---|---|---|---|---|---|---|
| 1 | **XCharter** | Justified | Small caps | 9 | 9 | 9 | 9 | 10 | **46** |
| 2 | **Source Sans** | Ragged | Small caps | 9 | 9 | 10 | 9 | 8 | **45** |
| 3 | XCharter | Ragged | Small caps | 9 | 9 | 8 | 9 | 9 | 44 |
| 4 | Source Sans | Justified | Small caps | 9 | 9 | 7 | 9 | 8 | 42 |
| 5 | XCharter | Justified | ALL CAPS | 9 | 8 | 9 | 8 | 8 | 42 |
| 6 | Source Sans | Ragged | ALL CAPS | 9 | 8 | 10 | 8 | 7 | 42 |
| 7 | Fira Sans | Ragged | Small caps | 8 | 8 | 9 | 8 | 7 | 40 |
| 8 | XCharter | Ragged | ALL CAPS | 9 | 8 | 8 | 8 | 7 | 40 |
| 9 | Helvetica | Ragged | Small caps | 8 | 8 | 9 | 8 | 7 | 40 |
| 10 | Helvetica | Ragged | ALL CAPS | 8 | 7 | 9 | 8 | 7 | 39 |
| 11 | Source Sans | Justified | ALL CAPS | 9 | 8 | 7 | 8 | 7 | 39 |
| 12 | Fira Sans | Justified | Small caps | 8 | 8 | 7 | 8 | 7 | 38 |
| 13 | Fira Sans | Ragged | ALL CAPS | 8 | 7 | 9 | 7 | 6 | 37 |
| 14 | Helvetica | Justified | Small caps | 8 | 8 | 7 | 8 | 6 | 37 |
| 15 | Helvetica | Justified | ALL CAPS | 8 | 7 | 7 | 7 | 6 | 35 |
| 16 | Fira Sans | Justified | ALL CAPS | 8 | 7 | 6 | 7 | 6 | 34 |

### 5.3 The designs side by side

Each sheet shows one font in all four combinations (top row ragged, bottom row justified; left small caps, right ALL CAPS).

**XCharter (serif)**
![XCharter sheet](img/fig_sheet_xcharter.jpg)

**Source Sans**
![Source Sans sheet](img/fig_sheet_source.jpg)

**Helvetica**
![Helvetica sheet](img/fig_sheet_helvetica.jpg)

**Fira Sans**
![Fira sheet](img/fig_sheet_fira.jpg)

### 5.4 The two winners

| #1 XCharter, justified, small caps (46/50) | #2 Source Sans, ragged, small caps (45/50) |
|---|---|
| ![winner 1](img/fig_winner_xcharter_justified_smallcaps.jpg) | ![winner 2](img/fig_winner_source_ragged_smallcaps.jpg) |

---

## 6. Discussion: why these won

1. **Small caps beat ALL CAPS in every font.** Headings in small caps still stand out but don't shout. ALL CAPS looked heavier than the content it introduces. One local guide (`resume-formatter`) recommends caps; Anthropic's `frontend-design` skill calls all caps a common sign of generated design, and Jake's Resume template uses small caps. On the page, small caps won every time.
2. **Justified works with serif fonts; ragged-right works with sans-serif.** With hyphenation off (needed for ATS), justified text has to absorb all the leftover space in the gaps between words. Serif XCharter hid the variation well; the sans fonts showed visibly squeezed or stretched lines. Ragged-right avoids the problem entirely.
3. **Narrow fonts fit more per line.** Source Sans is narrower than the others, so more bullets finished in one line and fewer words got stranded. Fira Sans is wide and light, so bullets wrapped more and bold text looked heavy against it.
4. **Helvetica is safe but generic.** It's perfectly readable and ATS-friendly, but nothing about it signals care.
5. **The audience decided first place.** The resume was for a university-run research lab, where a serif page that reads like an academic paper fits. For a tech company, #2 (Source Sans, ragged) would be the better pick, and the two are only one point apart.

---

## 7. Limitations

- **One judge.** The visual scores came from a single reviewer (an AI assistant) looking at screenshots, not from a panel of recruiters. Treat them as a structured opinion, not a measurement.
- **One resume.** A resume with more or shorter bullets would wrap differently and could change the close rankings.
- **ATS checks were approximated** with `pdftotext`. Real ATS products differ, though they read PDFs in broadly similar ways.
- **The "Fit" column depends on the audience** and should be re-scored for each kind of employer.
- **Fonts limited to pdfLaTeX-ready options** in TeX Live. Commercial fonts weren't tested.

---

## 8. How to reproduce this study on your own resume

```bash
# 1. Install TeX Live with the extra fonts, plus poppler for the checks
apt-get install -y --no-install-recommends texlive-latex-base texlive-latex-recommended \
  texlive-latex-extra texlive-fonts-recommended texlive-fonts-extra lmodern poppler-utils

# 2. Put your content into template/resume.tex, then build and check all 16 designs
python3 scripts/build_variants.py template/resume.tex --out variants/ \
  --keywords "your key phrase" "Python" "SQL"

# 3. Open variants/sheet_*.png, score each design with the rubric in section 3.4,
#    reword any line the checker flags, and rebuild your chosen design
pdflatex "\def\ResumeFont{xcharter}\def\ResumeAlign{justified}\def\ResumeHeadings{smallcaps}\input{resume.tex}"
```

---

## 9. Sources

- `resume-formatter`, `resume-ats-optimizer`, `creative-portfolio-resume` skills (this repository)
- `frontend-design` skill, github.com/anthropics/skills
- `resume-builder` skill, github.com/toddward/claude-skills-playground
- Jake's Resume, github.com/jakegut/resume
- RenderCV, github.com/rendercv/rendercv
- Awesome-CV, github.com/posquit0/Awesome-CV
- moderncv, github.com/moderncv/moderncv
- Butterick's *Practical Typography*: only search-result summaries were seen; the site itself could not be opened
