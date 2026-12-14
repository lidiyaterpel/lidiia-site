# lidiia-site

Source for lidiia.com and lidiia.com/nyc.

- `activities.json` is the source of truth for the list.
- `python3 -I build.py activities.json out` builds the page; copy `out/_site/` into `site/`.
- Netlify publishes the `site/` folder from `main`. Every push goes live.
