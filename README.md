# PhD job market health warnings

Thinking about a PhD because you want to be a professor? Look up your field first.

Across all fields, about 7 in 100 new US PhDs have a tenure-track job lined up when they graduate. The numbers vary widely by field.

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="chart-dark.svg">
  <img src="chart-light.svg" alt="Stacked bars showing where new PhDs go in 23 fields. Tenure-track jobs range from about 1 in 100 in neuroscience and physics to 53 in 100 in business. The full numbers are in FIELDS.md.">
</picture>

## Where new PhDs go

Out of every 100 new PhDs in 2025 who reported their plans:

<!-- fields -->
| Field | Tenure-track job | Postdoc | Other job | Still looking |
|---|---|---|---|---|
| Neurobiology and neurosciences | 1 | 46 | 13 | 30 |
| Physics | 1 | 41 | 24 | 32 |
| Clinical psychology | 2 | 75 | 14 | 8 |
| All fields | 7 | 27 | 33 | 30 |
| History | 9 | 22 | 34 | 32 |
| Computer science | 9 | 17 | 48 | 24 |
| Philosophy and religious studies | 10 | 22 | 30 | 34 |
| Foreign languages, literatures, and linguistics | 10 | 12 | 34 | 39 |
| English language and literature, letters | 13 | 10 | 38 | 35 |
| Economics | 21 | 19 | 39 | 18 |
<!-- /fields -->

[See every field](FIELDS.md).

**A low tenure-track number means different things in different fields.** In physics and biology, a postdoc usually comes first, so few people get a faculty job straight away. These figures don't show how many get one later. "Other job" includes industry, government and teaching jobs off the tenure track. For some fields that is the goal, not a failure.

## English vs other languages

NSF doesn't publish job outcomes for individual languages. This table compares new PhDs with entry-level tenure-track ads on the MLA Job List, using three-year averages:

<!-- languages -->
| Field | New PhDs a year | Entry-level tenure-track ads a year | PhDs per ad | Ads, 2022-23 to 2024-25 |
|---|---|---|---|---|
| Italian | 21 to 99 | 15 | 1.4 to 6.5 | -60% |
| French | 65 to 144 | 44 | 1.5 to 3.3 | -64% |
| German and Scandinavian | 61 | 18 | 3.3 | -55% |
| Spanish | 182 to 266 | 80 | 2.3 to 3.3 | -50% |
| English | 1142 | 345 | 3.3 | -28% |
| Russian and Slavic | 26 | 8 | 3.2 | -71% |
| East Asian | 69 to 91 | 35 | 2.0 to 2.6 | -38% |
| Romance, combined | 352 to 357 | 146 | 2.4 | -55% |
<!-- /languages -->

**Real competition is tougher than "PhDs per ad" suggests.** The figure leaves out everyone still looking from earlier years, and people who already have a job and want to move.

- **There is no separate Chinese figure.** Only about 12 PhDs a year are recorded as Chinese, while about 30 are recorded as general East Asian with no language given. A Chinese-only number would probably look too good, so East Asian combines Chinese, Japanese and Korean.
- **Ranges** appear where some degrees can't be assigned to one language, such as a PhD in Romance languages. The low end leaves those degrees out. The high end counts all of them, so it is too high for any single language.
- **Language ads can be counted twice.** An ad for Chinese or Japanese counts under both, so there are fewer jobs than the table suggests. English counts each ad once.
- **Not every job is advertised with the MLA**, and one ad can cover more than one job.
- **Small fields swing a lot** from year to year.

## What this can't tell you

- Your own odds. Your program, advisor and subfield matter, and none of them are in here.
- Lifetime odds of becoming a professor.
- Anything about people who didn't report their plans to NSF.

## Sources

- [NSF Survey of Earned Doctorates](https://ncses.nsf.gov/surveys/earned-doctorates), Tables 9-1 to 9-16, 2023 to 2025. The tenure-track figure is calculated from three published percentages: employed × in academia × tenure-track.
- [IPEDS completions](https://nces.ed.gov/ipeds/datacenter/), research doctorates by program, 2021-22 to 2023-24.
- [MLA Job List reports](https://www.mla.org/Resources/Career/Job-List/Reports-on-the-MLA-Job-List), 2022-23 to 2024-25: Table 6 for languages, Table 3 for English.

## Rebuild

Run `uv run build.py`. It downloads the NSF and IPEDS files and regenerates every table here. MLA figures are typed by hand from its PDFs into `data/mla_tenure_track_ads.csv`.

## License

The code is under the [MIT License](LICENSE). The data comes from the sources above.
