# Recently funded B2B startups (open dataset, updated every Monday)

[![License: CC BY 4.0](https://img.shields.io/badge/license-CC%20BY%204.0-blue.svg)](LICENSE)
![Companies](https://img.shields.io/badge/companies-{{TOTAL}}-green.svg)
![Last updated](https://img.shields.io/badge/updated-{{BADGE_DATE}}-orange.svg)

**{{TOTAL}} B2B startups that recently raised money** in the US ({{US}}), Europe ({{EUROPE}}), India ({{INDIA}}) and the Middle East ({{ME}}).
Each row gives the company, what it does, the round, the amount in US dollars, the date, the investors and a link to the public source.

Last updated: **{{UPDATED}}**. New rounds are added every week.

Maintained by [Tailr]({{PAGE}}), the signal-led prospecting CRM for outbound teams. Browse and filter the list at **[tailrcrm.com/funded-startups]({{PAGE}})**.

## Download

| File | What is in it |
|---|---|
| [`data/funded_startups.csv`](data/funded_startups.csv) | The whole list, newest rounds first |
| [`data/funded_startups.json`](data/funded_startups.json) | The same list as JSON |
| [`data/by-region/`](data/by-region) | One CSV each for US, Europe, India and Middle East |
| [`data/weekly/`](data/weekly) | Only the companies added in each weekly update |
| [`data/meta.json`](data/meta.json) | Counts and the date of the last update |

## Newest 40 rounds

{{PREVIEW}}

[See all {{TOTAL}} companies](data/funded_startups.csv)

## Columns

| Column | Meaning |
|---|---|
| `company` | Company name |
| `website` | Company website |
| `what_they_do` | What they do and for whom, in plain words |
| `industry` | Industry or category |
| `location` | City and/or country |
| `region` | US, Europe, India or Middle East |
| `round` | Round type, as reported (Pre-seed, Seed, Series A...). Y Combinator companies show "Pre-seed (YC)" |
| `amount_reported` | Amount as reported, in the original currency (blank if not disclosed) |
| `amount_usd` | Amount in US dollars. A dollar figure is used as reported; other currencies are converted at the European Central Bank rate and marked `~` |
| `date` | Date the round was announced (YYYY-MM-DD), or the Y Combinator batch, e.g. "Fall 2026" |
| `investors` | Investors named in the source, or "Not stated" |
| `source_url` | Public article, press release or Y Combinator page with the funding news |

## Use it

**Python (pandas)**
```python
import pandas as pd
df = pd.read_csv("https://raw.githubusercontent.com/{{REPO}}/main/data/funded_startups.csv")
df[df.region == "Europe"].head()
```

**Google Sheets**
```
=IMPORTDATA("https://raw.githubusercontent.com/{{REPO}}/main/data/funded_startups.csv")
```

**Command line**
```bash
curl -sL https://raw.githubusercontent.com/{{REPO}}/main/data/funded_startups.csv -o funded_startups.csv
```

## How the list is made

- Rounds come from public funding news, company press releases and the Y Combinator directory. Every row links to its source.
- Each company is checked before it is added: it sells to businesses, it is a startup, its website works and is the right company, and the source says it raised this round.
- Not included: consumer apps and consumer finance, investment funds, large or listed companies, staffing firms and drug makers. Sales and marketing software companies are also left out.
- Only company details are published. The list holds no personal contact details.

**Limitations.** The list covers B2B rounds we could find and confirm. It is not every round in every country. Amounts and investors are as reported by the source. Converted amounts are approximate.

Found a mistake or a missing round? [Open an issue](../../issues) with a link to the source.

## License

[CC BY 4.0](LICENSE). Use it for anything, including commercial work. Please credit **Tailr** with a link to [tailrcrm.com/funded-startups]({{PAGE}}).

To cite it, use the "Cite this repository" button (see [`CITATION.cff`](CITATION.cff)).

---

Want these as alerts for the companies you sell to, with the people to contact? Tailr finds the signals and the accounts for you: **[tailrcrm.com]({{PAGE}})**.
