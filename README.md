# Cash For Cars Eire

Website for Cash For Cars Eire: we buy cars across the Republic of Ireland. Plain static files, so it can be served from the root of any static host (GitHub Pages, Vercel, Cloudflare).

- Pages live in their own folders (`/how-it-works/`, `/areas/`, ...), built by `src/build.py` from the partials in `src/`, `assets/style.css` and `assets/site.js`.
- After editing a partial or `build.py`, run `python3 src/build.py` and commit the output.
- Phone, WhatsApp, email and the Web3Forms key are set in the `CONFIG` block at the top of `assets/site.js`. Anything left blank is hidden on the site.
- The site uses root-relative links (`/assets/...`), so preview it with `python3 -m http.server` run from this folder.

Website by [AlmLab](https://almlabmarketing.com/).
