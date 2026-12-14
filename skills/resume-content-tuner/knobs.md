# Dials

Set dials in a profiles file. `defaults:` applies to every profile; each named profile overrides what it lists.

```yaml
defaults: {layout: stacked, bold: [jd, tech], bold_per_bullet: 2}
current:  {note: "As it is today", bold: [current], bold_per_bullet: 99, exp_cluster: none}
A:        {note: "Sub-headings", exp_cluster: subhead}
B:        {note: "A + result-first", exp_cluster: subhead, prefer: [result_first]}
```

| Dial | Levels | What changes on the page |
|---|---|---|
| `skills_cluster` | `flat` (the bank's `skills.flat` lines, i.e. today's layout) · `family` (grouped by each skill's `family`, in `skills.families` order) · `family_jd` (families with most JD-relevant skills first; JD skills first inside each line) | Skills section lines |
| `exp_cluster` | `none` (bank order) · `group` (bullets of the same theme next to each other, no labels) · `subhead` (group + small italic theme line above each group) · `lead` (group + italic "Theme:" at the start of each bullet) | Bullet order and labels inside each role |
| `theme_order` | `jd` (theme whose bullets cover the most distinct JD keywords first) · a list of theme ids | Which group comes first |
| `subhead_min` | number (default 1) | Groups smaller than this get no sub-heading |
| `bold` | ordered list of tags: `jd`, `tech`, `product`, `result`, `metric`, `client`, `current` | Which tagged phrases may be bold, highest priority first |
| `bold_per_bullet` | 0 · 1 · 2 (default) · 99 | Max bold phrases per bullet (summary: all matching, if `bold_summary`) |
| `bold_summary` | true · false | Bold the summary's matching phrases |
| `bold_once` | true (default) · false | A phrase already bold (summary included) isn't bolded again |
| `prefer` | list of `alt` keys, e.g. `[lean]`, `[result_first, lean]`, `[tech]` | Each bullet uses the first listed alternative it has, else its main text |
| `summary` | a key under `summary:` in the bank (`default`, `full`, …) | Which summary version |
| `max_priority` | 1 · 2 · 3 (default) | Keep only bullets with priority ≤ this ("fewer bullets") |
| `max_bullets` | `{entry id: N}` | Cap a role at N bullets, lowest priority dropped first |
| `flags` | list, e.g. `[merge_claims]` | Turns on bullets marked `only_if: flag` and off bullets marked `not_if: flag` (use for merged bullets) |
| `drop` | list of bullet ids | Leave these out |
| `tools_line` | true · false | Adds an italic "Tools: …" line under each role from its tech-tagged phrases |
| `layout` | `oneline` · `stacked` | Role line: "Company \| Title \| Place … dates" or two lines |
| `sep` | `bullet` (• middle dot, default) · `pipe` · `dot` · `space` | Separator between fields on the contact and role lines |
| `font`, `align`, `headings` | see `latex-resume-typesetter` | Page design |
| `note` | text | Shown in the comparison report |

## User wishes → dials

| The user says | Dial |
|---|---|
| "Group LSTM, SARIMA… together" | `skills_cluster: family` |
| "Keep bullets of the same kind together" | `exp_cluster: group` or `subhead` |
| "Highlight the tech stack / tools" | `bold: [tech, jd]` (+ `prefer: [tech]` to name more tools) |
| "Highlight results" | `bold: [result, metric]`, or `[result, jd, tech]` to keep one JD keyword per bullet too |
| "Too much bold" | `bold_per_bullet: 1` |
| "Fewer bullets" | `max_priority: 1` or `max_bullets` |
| "More / less quantified" | `prefer: [rich]` / `[lean]` (write those alternatives in the bank) |
| "Lead with impact" | `prefer: [result_first]` |
| "Merge these two" | a merged bullet with `only_if: <flag>`, originals with `not_if: <flag>`, profile `flags: [<flag>]` |

## Bold order decides who gets the slots

With `bold_per_bullet: 2`, the first tag in `bold` that a bullet has takes the first slot. Many bullets carry two JD-keyword phrases, so `bold: [jd, result, tech]` never bolds a result: the JD phrases fill both slots. To make sure each bullet shows its outcome, put `result` first: `bold: [result, jd, tech]` gives one result plus the top JD keyword.
