# Bullet bank format

Two files: **`bank.yaml`** holds every fact about the person once, and is reused for every job. **`jd.yaml`** holds one job's keywords and priorities. Variants are made by dials, not by rewriting.

```yaml
header:
  name: Alex Morgan        # normal case; the headings dial sets small caps or ALL CAPS
  contact: ["Pune, India", "alex@example.com"]
  link: {url: "https://www.linkedin.com/in/example", text: "linkedin.com/in/example"}

themes:                      # id: label used in sub-headings (order = tie-break order)
  pipelines: Data pipelines
  forecasting: Forecasting

summary:
  default: "Data scientist building [[forecasting models|k]] ..."
  short: "..."

skills:
  families: [Programming, Time-series forecasting]   # order for skills_cluster: family
  items:
    python: {name: "Python (pandas)", family: Programming, jd: true}
    sarima: {name: SARIMA, family: Time-series forecasting, proof: [SARIMA, ARIMA]}
  flat:                       # today's skills lines (skills_cluster: flat)
    - {label: "Languages", items: [python]}
    - {label: "Modelling", items: [sarima]}

sections:
  - {title: Summary, kind: summary}
  - {title: Technical Skills, kind: skills}
  - title: Experience
    entries:
      - id: acme               # used by max_bullets and in reports
        org: Acme Analytics
        org_note: family business      # optional, shown as "(family business)"
        title: Data Scientist
        place: Pune, India
        dates: Jan 2022 -- Present     # "--" becomes an en dash
        lines: [["Extra line", "with separators"]]   # optional non-bullet lines (education)
        bullets:
          - id: rainfall
            theme: forecasting          # or [forecasting, geospatial]: first one is used for grouping
            priority: 1                 # 1 must keep, 2 optional, 3 first to go (jd.yaml can change it per job)
            source: "Master resume, rainfall project"   # or "user answer, 2026-12-14"
            text: "Built a [[rainfall-onset model|p]] with [[SARIMA|t]] at [[~80% accuracy|m]]"
            alt:
              lean: "..."
              result_first: "..."
              tech: "..."
            only_if: some_flag          # optional
            not_if: other_flag          # optional
      - id: acme-intern
        continued: true                 # same employer, another title: no company line
        title: Intern
        place: Pune, India
        dates: 2020 -- 2021
  - title: Leadership
    bullets: [...]                       # section-level bullets, no role line
```

## Phrase tags

Write `[[phrase|tags]]` around any phrase that could be bold. Tags (comma-separated):

| Tag | Meaning | Example |
|---|---|---|
| `t` | tech / tool / method | `[[PySpark\|t]]` |
| `p` | product / deliverable | `[[geospatial dashboard\|p,k]]` |
| `r` | result / outcome | `[[30 days to 4--5\|r,m]]` |
| `m` | metric / number | `[[~12M records\|m]]` |
| `c` | client / organisation | `[[state agriculture department\|c]]` |
| `k` | matches a JD keyword. Normally added automatically from `jd.yaml`; write it by hand only in an old single-file bank | `[[data pipeline\|k,p]]` |
| `*` | bold in today's resume (lets a profile reproduce it exactly) | `[[40 years of gridded data\|*,m]]` |

Plain text is escaped for LaTeX automatically: `& % $ # _` work as typed, `~` becomes ∼, `--` becomes an en dash.

## Skills `proof`

`compare.py` calls a listed skill an **orphan** when no bullet mentions it. By default it looks for the skill's name up to the first `(` or `/`. Give `proof: [patterns]` when the bullets use another word (e.g. VADER proven by "sentiment").

## The JD overlay: `jd.yaml`

One per application. Pass it to `assemble.py` and `compare.py` with `--jd jd.yaml`.

```yaml
role: Senior Data Scientist, Example Climate Lab
keywords:                  # keyword: [text patterns, case-insensitive]
  forecasting: [forecast]
  geospatial: [geospatial, GeoPandas]
  mentoring: [mentor]
phrases: [Mentored 4 analysts]   # extra phrases to treat as JD matches
skills: [python, sarima]         # skill ids that count as JD skills
priority: {mentor: 1}            # this job only: keep the mentoring bullet
```

At build time:
- A tagged phrase (`[[...|tags]]`) that contains a keyword pattern gets the `jd` tag. Patterns don't touch untagged text, so a pattern like `forecast` never bolds half a word.
- A `phrases` entry inside a tagged phrase adds `jd` to it; in plain text it is wrapped as a new JD phrase that can be bolded.
- A skill is a JD skill if it's listed under `skills` or its name contains a keyword pattern.
- `priority` overrides the bank's priority for this job; unknown bullet ids stop the build.

`assemble.py bank.yaml --jd jd.yaml --jd-check` prints each keyword with the bullets that prove it, `skills/summary only`, or `NO EVIDENCE` (ask the user before writing anything for it).

An old single-file bank (with `jd_keywords:` and `k` tags inside it) still works without `--jd`.
