"""Draw chart-light.svg and chart-dark.svg from data/fields.csv. build.py runs this; no dependencies."""
import csv, pathlib
from xml.sax.saxutils import escape

HERE = pathlib.Path(__file__).parent
PICK = {  # NSF field name: label
    "Business, other": "Business (excl. management)", "Economics": "Economics",
    "Sociology, demography, and population studies": "Sociology and demography",
    "Political science and government": "Political science", "Nursing and nursing science": "Nursing",
    "English language and literature, letters": "English", "Foreign languages, literatures, and linguistics": "Languages and linguistics",
    "Philosophy and religious studies": "Philosophy and religion", "Education research": "Education research",
    "Computer science": "Computer science", "History": "History", "Anthropology": "Anthropology", "Statistics": "Statistics",
    "Research and experimental psychology": "Experimental psychology", "Electrical and computer engineering": "Electrical engineering",
    "Public health": "Public health", "Mathematics": "Mathematics", "Mechanical engineering": "Mechanical engineering",
    "Clinical psychology": "Clinical psychology", "Ecology, evolutionary biology, and epidemiology": "Ecology and epidemiology",
    "Physics": "Physics", "Microbiology and immunology": "Microbiology", "Neurobiology and neurosciences": "Neuroscience"}
SERIES = [("tenure_track_pct_2025", "Tenure-track job"), ("postdoc_pct_2025", "Postdoc"),
          ("other_job_pct_2025", "Other job"), ("still_looking_pct_2025", "Still looking"), (None, "Other plans")]
THEMES = {"light": ("#ffffff", "#191919", "#666666", ["#257de0", "#f47230", "#00b894", "#f2a600", "#c4c4c4"]),
          "dark": ("#191919", "#efefef", "#9c9c9c", ["#338ced", "#e76624", "#00a888", "#d28e05", "#5c5c5c"])}


def draw():
    data = {r["field"]: r for r in csv.DictReader(open(HERE / "data/fields.csv")) if r["level"] == "specific" or r["field"] == "All fields"}
    rows = [(label, data[f]) for f, label in PICK.items()] + [("All fields", data["All fields"])]
    rows.sort(key=lambda r: -float(r[1]["tenure_track_pct_2025"]))
    x0, width, top, step, bar = 262, 610, 142, 25, 16
    height = top + step * len(rows) + 66
    for theme, (bg, ink, muted, colors) in THEMES.items():
        o = [f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 {height}" width="900" height="{height}" role="img" '
             'font-family="-apple-system, BlinkMacSystemFont, Segoe UI, Helvetica, Arial, sans-serif">',
             '<title>Where new PhDs go, by field</title>', f'<rect width="900" height="{height}" fill="{bg}"/>']
        text = lambda x, y, s, size=14, fill=ink, extra="": o.append(f'<text x="{x}" y="{y}" font-size="{size}" fill="{fill}" {extra}>{escape(s)}</text>')
        text(28, 42, "In most fields, few new PhDs have a tenure-track job lined up", 23, ink, 'font-weight="600"')
        text(28, 67, "Out of every 100 new US PhDs in 2025 who reported their plans", 15, muted)
        x = 28
        for (_, name), c in zip(SERIES, colors):
            o.append(f'<rect x="{x}" y="91" width="12" height="12" rx="2" fill="{c}"/>')
            text(x + 18, 102, name); x += 46 + 7.2 * len(name)
        text(x0 - 12, 130, "Tenure-track", 12, muted, 'text-anchor="end"')
        for i, (label, r) in enumerate(rows):
            y = top + i * step
            weight = 'font-weight="700"' if label == "All fields" else ""
            text(28, y + 13, label, 14, ink, weight)
            text(x0 - 12, y + 13, f'{float(r["tenure_track_pct_2025"]):.0f}', 14, ink, 'text-anchor="end" font-weight="700"')
            vals = [float(r[k]) for k, _ in SERIES[:4]]
            vals.append(max(0, 100 - sum(vals)))
            x = x0
            for v, c in zip(vals, colors):
                w = v / 100 * width
                o.append(f'<rect x="{x:.1f}" y="{y}" width="{max(w - 2, 1.5):.1f}" height="{bar}" fill="{c}"/>'); x += w
        y = top + step * len(rows) + 20
        text(28, y, "In the sciences a postdoc often comes first, so a low number here is not the lifetime odds of a faculty job.", 13, muted)
        text(28, y + 21, "Selected fields. Source: NSF Survey of Earned Doctorates, 2025.", 13, muted)
        (HERE / f"chart-{theme}.svg").write_text("\n".join(o + ["</svg>"]) + "\n")


if __name__ == "__main__":
    draw()
