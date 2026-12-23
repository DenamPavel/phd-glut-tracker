# /// script
# requires-python = ">=3.10"
# dependencies = ["openpyxl"]
# ///
"""Rebuild the tracker: uv run build.py

Writes data/fields.csv, data/languages.csv, FIELDS.md, the charts, and the generated tables in README.md.
Sources: NSF Survey of Earned Doctorates Tables 9-1 to 9-16 (2023-2025), IPEDS completions
(2021-22 to 2023-24), and MLA Job List counts typed into data/mla_tenure_track_ads.csv.
"""
import csv, io, pathlib, re, urllib.request, warnings, zipfile
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
import openpyxl
import chart

warnings.filterwarnings("ignore")
HERE = pathlib.Path(__file__).parent
SED = {2023: "nsf24336", 2024: "nsf25349", 2025: "nsf26326"}
LABELS = {"n": "Doctorate recipients reporting", "postdoc": "Definite postdoctoral", "emp": "Definite employment",
          "seeking": "Seeking employment", "academe": "Academe", "tt": "In tenure track"}
# IPEDS codes per language group. "shared" codes hold PhDs who could belong to several groups.
CIPS = {"East Asian": (["16.03"], ["05.0104"]), "French": (["16.0901"], ["16.0900", "16.0999"]),
        "German and Scandinavian": (["16.05"], []), "Italian": (["16.0902"], ["16.0900", "16.0999"]),
        "Romance, combined": (["16.09"], ["05.0107"]), "Russian and Slavic": (["16.04"], ["05.0110"]),
        "Spanish": (["16.0905", "16.0908"], ["16.0900", "16.0999", "05.0107"]), "English": (["23."], [])}


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=55) as r:
        return r.read()


def sed_table(key):
    year, n = key
    url = f"https://ncses.nsf.gov/pubs/{SED[year]}/assets/data-tables/tables/{SED[year]}-tab009-{n:03d}.xlsx"
    rows = [r for r in openpyxl.load_workbook(io.BytesIO(get(url))).active.iter_rows(values_only=True)
            if any(c is not None for c in r)]
    if "by sex" not in str(rows[1][0]):
        raise SystemExit(f"Unexpected table layout: {url}")
    start = next(i for i, r in enumerate(rows) if str(r[0]).startswith(LABELS["n"]))
    head = {}
    for r in rows[3:start]:
        head.update({j: re.sub(r"\s+", " ", str(c)).strip() for j, c in enumerate(r) if j and c is not None})
    # First match only: later rows repeat these labels for men and women.
    pick = {k: next(r for r in rows[start:] if str(r[0]).strip().startswith(p)) for k, p in LABELS.items()}
    out = []
    for j, f in head.items():
        if n > 2 and f.startswith("All ") or n == 2 and f == "All fields" or f == "Total":
            continue
        v = {k: r[j] if isinstance(r[j], (int, float)) else None for k, r in pick.items()}
        full = None not in (v["emp"], v["academe"], v["tt"])
        v["tt_all"] = v["emp"] * v["academe"] * v["tt"] / 1e4 if full else None
        out.append((year, "broad" if n < 3 else "specific", f, v))
    return out


def ipeds(year):
    z = zipfile.ZipFile(io.BytesIO(get(f"https://nces.ed.gov/ipeds/datacenter/data/C{year}_A.zip")))
    name = next((x for x in z.namelist() if "_rv" in x.lower()), z.namelist()[0])  # prefer revised data
    r = csv.DictReader(io.TextIOWrapper(z.open(name), "latin-1"))
    r.fieldnames = [f.strip().lstrip("\ufeffï»¿").upper() for f in r.fieldnames]
    d = defaultdict(int)
    for x in r:
        cip = x["CIPCODE"].strip().strip('"')
        if x["AWLEVEL"].strip() == "17" and x["MAJORNUM"].strip() == "1" and len(cip) == 7:
            d[cip] += int(x["CTOTALT"] or 0)
    return d


def write(path, rows):
    with open(HERE / path, "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=rows[0].keys()); w.writeheader(); w.writerows(rows)


with ThreadPoolExecutor(8) as ex:
    degrees_f = [ex.submit(ipeds, y) for y in (2022, 2023, 2024)]
    sed = [r for t in ex.map(sed_table, [(y, n) for y in SED for n in range(1, 17)]) for r in t]
    degrees = [f.result() for f in degrees_f]

by = defaultdict(dict)
for year, level, f, v in sed:
    by[level, f][year] = v
fields = []
for (level, f), ys in by.items():
    now = ys.get(2025)
    if not now:
        print("not in 2025 release, skipped:", f, sorted(ys)); continue
    r1 = lambda x: None if x is None else round(x, 1)
    fields.append({"level": level, "field": f, "phds_reporting_2025": int(now["n"]),
                   **{f"tenure_track_pct_{y}": r1(ys.get(y, {}).get("tt_all")) for y in SED},
                   "postdoc_pct_2025": now["postdoc"],
                   "other_job_pct_2025": None if now["tt_all"] is None else r1(now["emp"] - now["tt_all"]),
                   "still_looking_pct_2025": now["seeking"]})
fields.sort(key=lambda d: (d["level"], d["tenure_track_pct_2025"] is None, d["tenure_track_pct_2025"] or 0))
write("data/fields.csv", fields)

ads = defaultdict(lambda: [0, 0, 0])
for r in csv.DictReader(open(HERE / "data/mla_tenure_track_ads.csv")):
    for i, y in enumerate(("2022-23", "2023-24", "2024-25")):
        ads[r["group"]][i] += int(r[y])
# Portuguese has too few degrees under its own code for a separate row, so it counts only here.
ads["Romance, combined"] = [sum(ads[g][i] for g in ("French", "Spanish", "Italian", "Portuguese")) for i in range(3)]
langs = []
for g, (own, shared) in CIPS.items():
    tot = lambda ps: sum(v for d in degrees for c, v in d.items() if any(c.startswith(p) for p in ps)) / 3
    lo, hi, a = tot(own), tot(own + shared), sum(ads[g]) / 3
    langs.append({"group": g, "phds_per_year_low": round(lo), "phds_per_year_high": round(hi),
                  "tt_ads_per_year": round(a), "tt_ads_2024_25": ads[g][2],
                  "phds_per_ad_low": round(lo / a, 1), "phds_per_ad_high": round(hi / a, 1),
                  "ads_change_pct_2022_to_2024": round(100 * (ads[g][2] / ads[g][0] - 1))})
langs.sort(key=lambda d: -d["phds_per_ad_high"])
write("data/languages.csv", langs)

pct = lambda x: "withheld" if x is None else f"{x:.0f}"
def field_table(rows):
    t = ["| Field | Tenure-track job | Postdoc | Other job | Still looking |", "|---|---|---|---|---|"]
    return "\n".join(t + [f"| {r['field']} | {pct(r['tenure_track_pct_2025'])} | {pct(r['postdoc_pct_2025'])} | "
                          f"{pct(r['other_job_pct_2025'])} | {pct(r['still_looking_pct_2025'])} |" for r in rows])
rng = lambda a, b, s="": f"{a}{s}" if a == b else f"{a} to {b}{s}"
lang_table = "\n".join(["| Field | New PhDs a year | Entry-level tenure-track ads a year | PhDs per ad | Ads, 2022-23 to 2024-25 |", "|---|---|---|---|---|"] +
    [f"| {r['group']} | {rng(r['phds_per_year_low'], r['phds_per_year_high'])} | {r['tt_ads_per_year']} | "
     f"{rng(r['phds_per_ad_low'], r['phds_per_ad_high'])} | {r['ads_change_pct_2022_to_2024']:+d}% |" for r in langs])
want = ["Physics", "Neurobiology and neurosciences", "Clinical psychology", "History", "Computer science", "Philosophy and religious studies",
        "Foreign languages, literatures, and linguistics", "English language and literature, letters", "Economics"]
spec = {r["field"]: r for r in fields if r["level"] == "specific"}
allf = next(r for r in fields if r["field"] == "All fields")
readme = (HERE / "README.md").read_text()
for tag, body in {"fields": field_table(sorted([spec[w] for w in want] + [allf], key=lambda r: r["tenure_track_pct_2025"])), "languages": lang_table}.items():
    readme, k = re.subn(rf"(<!-- {tag} -->\n).*?(<!-- /{tag} -->)", lambda m: m[1] + body + "\n" + m[2], readme, flags=re.S)
    assert k == 1, tag
(HERE / "README.md").write_text(readme)
(HERE / "FIELDS.md").write_text("# Every field\n\nOut of every 100 new PhDs in 2025 who reported their plans. See the [README](README.md) for what this can and can't tell you.\n\n"
    "## Specific fields\n\n" + field_table([r for r in fields if r["level"] == "specific"]) +
    "\n\n## Broad groups\n\n" + field_table([r for r in fields if r["level"] == "broad"]) + "\n\nNSF withholds some figures to protect privacy. Rows may not add to 100 because of rounding and a small \"other plans\" group.\n")
chart.draw()
print(len(fields), "fields;", len(langs), "language groups")
