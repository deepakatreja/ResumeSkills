# Bullet bank format

One YAML file holds every fact once. Variants are made by dials, not by rewriting.

```yaml
header:
  name: Alex Morgan        # normal case; the headings dial sets small caps or ALL CAPS
  contact: ["Pune, India", "alex@example.com"]
  link: {url: "https://www.linkedin.com/in/example", text: "linkedin.com/in/example"}

jd_keywords:                 # keyword: [text patterns that count as a match, case-insensitive]
  forecasting: [forecast]
  geospatial: [geospatial, GeoPandas]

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
            priority: 1                 # 1 must keep, 2 optional, 3 first to go
            source: "Master resume, rainfall project"
            text: "Built a [[rainfall-onset model|p,k]] with [[SARIMA|t]] at [[~80% accuracy|m]]"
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
| `k` | matches a JD keyword | `[[data pipeline\|k,p]]` |
| `*` | bold in today's resume (lets a profile reproduce it exactly) | `[[40 years of gridded data\|*,m]]` |

Plain text is escaped for LaTeX automatically: `& % $ # _` work as typed, `~` becomes ∼, `--` becomes an en dash.

## Skills `proof`

`compare.py` calls a listed skill an **orphan** when no bullet mentions it. By default it looks for the skill's name up to the first `(` or `/`. Give `proof: [patterns]` when the bullets use another word (e.g. VADER proven by "sentiment").
