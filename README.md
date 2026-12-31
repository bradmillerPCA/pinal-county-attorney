# Pinal County Attorney's Office website

This repository is a modern static redesign of [https://pinalcountyattorney.org](https://pinalcountyattorney.org). It is plain HTML, CSS, and JavaScript. It does not need WordPress, Beaver Builder, PHP, or a database, and it can be hosted for free on GitHub Pages.

The previous public site was reviewed and its key pages, contact details, press releases, news links, victim-services links, and official images were ported. Facts that could not be retrieved are marked with a visible **TODO** on the relevant page.

## Pages

- `index.html` — Home
- `about-the-office.html` — Mission and values
- `about-brad-miller.html` — County Attorney biography
- `org-chart.html` — Official organization chart
- `victim-services.html` — Victim services overview and Pinal County resource links
- `press-releases.html` and `press/*.html` — Press releases and PDF downloads
- `in-the-news.html` — Media coverage
- `contact.html` — Office contact information and county resources
- `gallery.html` — Photographs from the previous site
- `criminal-statistics.html` — July 1, 2025 snapshot and live dashboard link
- `privacy-policy.html` — Privacy policy
- `404.html` — Not-found page

## Preview locally

From the repository root:

```bash
python3 -m http.server 8080
```

Then open `http://localhost:8080/`.

## Rebuild CSS or HTML (optional)

The published site already includes compiled CSS and generated HTML. Rebuild only if you edit the source:

```bash
npm install
npx tailwindcss -i ./src/input.css -o ./css/site.css --minify
python3 scripts/build_site.py
```

## Deploy to GitHub Pages

GitHub Pages is free for public repositories.

1. Create a GitHub account at [https://github.com/signup](https://github.com/signup) if you do not already have one. Use an office-controlled email address if this will be the official site.
2. Create a new **public** repository. A clear name is `pinal-county-attorney` or `pinalcountyattorney.org`.
3. Upload or push this repository to GitHub. From a computer with Git:

   ```bash
   git remote add github https://github.com/<your-username>/<your-repo>.git
   git push -u github main
   ```

4. On GitHub, open the repository **Settings → Pages**.
5. Under **Build and deployment**, set **Source** to **Deploy from a branch**.
6. Choose branch `main` and folder `/ (root)`, then save.
7. Wait a minute, then open the Pages URL. For a project repository it will look like:

   `https://<your-username>.github.io/<your-repo>/`

This site uses relative paths, so it works from that project subpath. `index.html` is at the repository root, and `.nojekyll` is included so GitHub Pages serves the files as-is.

If you instead create a user site named `<your-username>.github.io`, the same files can be published from the root of that repository and will appear at `https://<your-username>.github.io/`.

## Point pinalcountyattorney.org at GitHub Pages later

Do this only after the GitHub Pages site is live and you are ready to replace the current WordPress site. This repository does **not** include a `CNAME` file yet.

1. In the GitHub repository, go to **Settings → Pages**.
2. Under **Custom domain**, enter `pinalcountyattorney.org` and save. GitHub will then create a `CNAME` file if you add the domain through that settings page.
3. At the DNS provider for `pinalcountyattorney.org`, replace the current website records with GitHub Pages records:
   - Apex/`@` **A** records:
     - `185.199.108.153`
     - `185.199.109.153`
     - `185.199.110.153`
     - `185.199.111.153`
   - Optional apex **AAAA** records:
     - `2606:50c0:8000::153`
     - `2606:50c0:8001::153`
     - `2606:50c0:8002::153`
     - `2606:50c0:8003::153`
   - `www` **CNAME** record pointing to `<your-username>.github.io`
4. After DNS updates, return to **Settings → Pages** and enable **Enforce HTTPS**.
5. Keep the old WordPress site available until you have checked the new pages, PDFs, and contact links on the custom domain.

GitHub's current custom-domain instructions are here: [https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site](https://docs.github.com/en/pages/configuring-a-custom-domain-for-your-github-pages-site)

## Content notes

- Office hours were not published on the previous PCAO website.
- Victim Services phone, email, hours, and address were not published on the previous PCAO website. The Victim Services page keeps the official Pinal County links used by the old site.
- The previous Gallery page contained placeholder event captions. Photographs were kept; event titles still need office review.
- The previous In The News item for the March 30, 2025 San Tan Valley story linked to an unrelated article. This site uses the matching SanTanValley.com article.
- Job openings remain on the Pinal County GovernmentJobs listing used by the previous site.
- Live criminal statistics remain on the Power BI dashboard used by the previous site.

## Licenses

Original site code is MIT licensed. See `LICENSE`. Tailwind CSS is MIT licensed. Source Sans 3 and Source Serif 4 are under the SIL Open Font License 1.1. See `THIRD_PARTY.md`.

Official logos, photographs, and office text remain Pinal County / PCAO materials.
