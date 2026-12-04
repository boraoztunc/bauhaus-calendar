# bauhaus calendar

A free printable wall calendar made from Bauhaus archive photographs, rebuilt every year.
First released on 4 December 2026, the 100th anniversary of the Bauhaus building in Dessau.

**Download:** [bauhaus.nirmata.studio](https://bauhaus.nirmata.studio) or the [latest release](https://github.com/boraoztunc/bauhaus-calendar/releases/latest).

| File | What it is |
| --- | --- |
| `Bauhaus-Calendar-<year>-A3.pdf` | The full calendar, 19 A3 pages: cover, welcome message, intro, 12 months, pledge, notes, back cover |
| `Bauhaus-Calendar-<year>-A4-Home-Print.pdf` | The same pages on A4 with a 5 mm border and trim marks, plus a print guide and the planner |
| `Bauhaus-Year-Planner-<year>-A3.pdf` / `-A4.pdf` | The whole year on one page, in Bauhaus primary colours |

Each month marks Bauhaus birthdays and milestones. The list lives in
[`generator/data/bauhaus-dates.json`](generator/data/bauhaus-dates.json).

## Make next year's edition

```bash
pip install -r requirements.txt
python generator/build.py --year 2028
```

This takes about 15 seconds and writes:

- `dist/2028/`: the four PDFs, plus a 5-slide Instagram carousel and caption in `social/`
- `site/assets/2028/`: web previews for the site

Then:

1. Set `const YEAR = 2028;` at the top of `site/app.js`.
2. Commit and push, then deploy the site: `npx wrangler pages deploy site --project-name bauhaus-calendar`.
3. Create a release tagged `v2028` and attach the four PDFs from `dist/2028/`.

```bash
gh release create v2028 dist/2028/*.pdf --title "bauhaus 2028" --notes "The 2028 edition."
```

## How it works

The 2025 print file (`generator/template/Bauhaus-Print-2025.pdf`) is the master design. All its text is outlined,
so the generator works with the vector paths directly:

- **Month grids** (`grid.py`): reads every day number from the 2025 pages, then sets them out for the new
  year in the same outlined typeface, Monday first. Spillover days stay grey, and six-week months get the short
  extra row from the original design.
- **Year digits** (`pages.py`): swaps the year on the cover, using the calendar's own digits, and on the closing
  page.
- **Corrections** (`pages.py`): fixes the Gropius footnote and the pledge wording from the 2025 edition.
- **Dates** (`pages.py`): adds the Bauhaus birthdays and milestones to the month cells.
- **Back cover** (`backcover.py`): the building today (`generator/assets/back-cover.jpg`) with an info box matching the front cover.
- **Planner, A4 edition, social, previews**: `planner.py`, `homeprint.py`, `social.py`.

The 2025 file and an Illustrator source live in the original project folder. If the design changes, export a new
print PDF over the template and check that `glyph_library()` still finds every day number.

## Site

`site/` is plain HTML, CSS and JS with no build step. Cloudflare Pages (project `bauhaus-calendar`) serves it at
`bauhaus.nirmata.studio`. Deploy with `npx wrangler pages deploy site --project-name bauhaus-calendar`. Download buttons point at the release assets for `YEAR`.

Preview locally with `python3 -m http.server -d site`.

## Credits

Design: [Nirmata](https://nirmata.studio). Photographs from the Bauhaus archive, credited on each calendar page.
Code is MIT licensed. See [LICENSE](LICENSE).
