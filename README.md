# Qi Chen Research Portfolio

This is the GitHub Pages website repository. The static build uses Python 3.10 or later and no third-party dependencies. It renders ordinary HTML with crawlable detail pages, CSS, and a small script that filters projects.

## Local preview

From the repository root:

```sh
python3 scripts/build.py
python3 scripts/check.py
python3 -m http.server 8766 --bind 127.0.0.1 --directory dist
```

Open http://127.0.0.1:8766/. The generated `dist/index.html` also works directly in a browser.

## Update content

- Edit `content/profile.json` for contact, biography, experience, education, and skills.
- Add or update a record in `content/projects.json`. Use a distinct lowercase hyphenated ID. Set `featured` for home-page selection or `secondary` for additional work. Use the existing category names and supply alt text and attribution for each figure.
- Add publications to `content/publications.json`, with authors in published order. Verify the DOI and linked resources. Projects marked ongoing appear with that status on the research page.
- Put reviewed website assets in `assets/`. The build copies this folder to the public output. The original research folder and local working files belong outside this repository.
- To regenerate the CV after editing content, run `python3 -m pip install reportlab` in a virtual environment, then `python3 scripts/make_cv.py`. Review the PDF before updating the site build.

## GitHub Pages

After the owner approves publication, place this directory's source in the `CHIQiChen/chiqichen.github.io` repository. Set **Settings → Pages → Source** to **GitHub Actions** and run **Deploy research portfolio to GitHub Pages** from the default branch. The workflow uses a manual trigger and publishes only generated `dist/`. The expected URL is https://chiqichen.github.io/.

The local build defaults to this same URL for canonical links, the sitemap, and sharing metadata. Set `PORTFOLIO_URL` when building for another deployment path. Relative internal paths support both user and project sites.

## Figure credits

The NPC dataset overview and MFNet architecture are figures from the cited articles, used under CC BY 4.0 and converted to WebP. See each project page for attribution and links. The ASR, chest X-ray, and EGFR charts visualize reported aggregates. The county chart is an independent reconstruction from the 2025 CHR&R public workbook.
