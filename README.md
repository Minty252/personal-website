# hofmannmoritz.com

One page: e-commerce portfolio (tabs per project, screenshot in a browser frame) and the wedding website offer, German at `/`,
English at `/en/`. Static files on GitHub Pages, behind Cloudflare.

- Edit texts in `build.py`, then `python3 build.py` writes `index.html`, `en/index.html`,
  imprint and privacy policy (DE + EN). Commit the generated files too.
- The wedding section is `src/hochzeit-de.html` / `src/hochzeit-en.html`, the markup of
  fastpal.com/hochzeit from 2026-10-24, styled by `assets/hochzeit.css` (copied unchanged
  from fastpal-next `apps/web/app/hochzeit/hochzeit.css`).
- The wedding form posts to `https://fastpal.com/api/anfrage` (Resend mail to Moritz);
  that route allows this origin (CORS).
- Fonts are self-hosted in `assets/fonts` (no requests to Google). Mail addresses are only
  in the HTML as reversed base64 and filled in by `assets/site.js`.
- `id/` keeps the redirect for hofmannmoritz.id.
- Domains: Cloudflare workers, script `~/.claude/scripts/cloudflare/hofmannmoritz-redirect.py`.

## Preview: immobilienpreise-kiel.de

`vorschau/immobilienpreise-kiel/` is a preview of a price page for Starke.Immobilien (Kiel),
not linked from the site and marked `noindex`. `python3 src/kiel/build_kiel.py` writes the
overview and one page per Stadtteil from the data at the top of that script; styles are in
`src/kiel/kiel.css`. All figures are copied from the Immobilienmarktbericht 2026 of the
Gutachterausschuss Kiel (Berichtsjahr 2025) and its half-year note for 2026. The report allows
non-commercial excerpts with source and a specimen copy; before the page goes live on her own
domain the Gutachterausschuss has to agree in writing. The newsletter form does nothing yet.
Look: colours and Helvetica of starke.immobilien, headings in Archivo (self-hosted in
`src/kiel/fonts`). `src/kiel/img` holds her logo and one photo from her office shoot, both
copied from starke.immobilien; the photo's rights lie with the photographer, so it needs her
OK before anything goes live. The tile map is schematic: `TILE_POS` in the build script places
each Stadtteil by hand. One inline script (`MAP_JS`) drives the Stadtteil select, the map and
the newsletter stub.
