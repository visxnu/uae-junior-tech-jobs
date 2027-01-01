"""Draw the README charts as SVG files, straight from the same SQL answers as the findings.

build.py runs this. Each chart has a light and a dark version, because GitHub has both.
"""
from html import escape

FONT = 'system-ui,-apple-system,"Segoe UI",Helvetica,Arial,sans-serif'
THEMES = {
    "light": {"ink": "#1f2328", "soft": "#59636e", "bar": "#2a78d6", "quiet": "#afb8c1"},
    "dark": {"ink": "#f0f6fc", "soft": "#9198a1", "bar": "#4493f8", "quiet": "#59636e"},
}
WIDTH, LABEL_WIDTH, ROW, BAR, TOP = 760, 220, 34, 20, 76


def bar_chart(title, subtitle, rows, theme, highlight=None):
    """Horizontal bars from (label, number) rows. With `highlight`, the other bars are grey."""
    colours = THEMES[theme]
    longest = max(number for _, number in rows)
    scale = (WIDTH - LABEL_WIDTH - 50) / longest
    height = TOP + ROW * len(rows)
    description = ", ".join(f"{label}: {number}" for label, number in rows)
    parts = [
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {height}" '
        f'width="{WIDTH}" height="{height}" font-family="{escape(FONT)}" role="img">',
        f"<title>{escape(title)}</title><desc>{escape(description)}</desc>",
        f'<text x="0" y="24" font-size="20" font-weight="600" fill="{colours["ink"]}">{escape(title)}</text>',
        f'<text x="0" y="48" font-size="15" fill="{colours["soft"]}">{escape(subtitle)}</text>',
    ]
    for n, (label, number) in enumerate(rows):
        y = TOP + n * ROW
        end = LABEL_WIDTH + number * scale
        colour = colours["bar"] if highlight in (None, label) else colours["quiet"]
        # Rounded only at the end of the bar, so every bar starts on the same straight line.
        parts.append(
            f'<path d="M{LABEL_WIDTH} {y}H{end - 4:.1f}a4 4 0 0 1 4 4v{BAR - 8}a4 4 0 0 1-4 4H{LABEL_WIDTH}z" fill="{colour}"/>'
            f'<text x="{LABEL_WIDTH - 12}" y="{y + 15}" font-size="15" text-anchor="end" fill="{colours["ink"]}">{escape(label)}</text>'
            f'<text x="{end + 8:.1f}" y="{y + 15}" font-size="15" fill="{colours["ink"]}">{number}</text>')
    return "\n".join(parts) + "\n</svg>\n"


def draw_all(db, queries):
    """Return {file name: SVG text} for every chart."""
    total = db.execute("SELECT COUNT(*) FROM ads").fetchone()[0]
    skills = [(skill, ads) for skill, ads, _ in db.execute(queries["Most requested skills"])][:10]
    degrees = db.execute(queries["Do they ask for a bachelor's degree?"]).fetchall()
    checked = sum(ads for _, ads in degrees)
    asked = dict(degrees).get("Asked for", 0)

    files = {}
    for theme in THEMES:
        files[f"skills-{theme}.svg"] = bar_chart(
            f"{skills[0][0]} is the skill named most often",
            f"Number of ads that name each skill, out of {total}", skills, theme)
        files[f"degree-{theme}.svg"] = bar_chart(
            f"{asked} of {checked} ads insist on a bachelor's degree",
            "What the ad says about a bachelor's degree, in ads added since 31 December 2026",
            degrees, theme, highlight="Asked for")
    return files
