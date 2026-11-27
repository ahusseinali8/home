Finance careers review — November 27, 2026

Production source copied from:
/Users/aness/Desktop/factors/anesshusseinali-website
Original remote: https://github.com/ahusseinali8/home.git
Original branch: gh-pages
Baseline source commit: d00637be

Prepared in an isolated checkout. Publication uses the existing gh-pages branch.

Build:
  python3 scripts/build-careers.py
Check:
  python3 scripts/check-careers.py
Preview from the site root:
  python3 -m http.server 8766 --bind 127.0.0.1
Open http://127.0.0.1:8766/careers/

Edit content and employer data in data/careers.json. Rebuild after edits.
The HTML is the deployable output; it does not require Python on the host.
The site preserves the existing GitHub Pages CNAME and .nojekyll setup.

Do not deploy the separately supplied offline-preview directory: it rewrites
links for local file viewing and intentionally carries noindex metadata.

Before publication:
- Review the authored copy, salary evidence and four city guides.
- Check the current source branch for concurrent edits and merge only this work.
- Rerun the checks after any merge.
- Publish through the existing GitHub Pages branch only after user review.

After publication:
- Confirm all 20 sitemap URLs return HTTP 200 and their own canonical URL.
- Confirm sitemap.xml and robots.txt are live and not blocked.
- In the existing Search Console property https://anesshusseinali.com/,
  submit sitemap.xml (there were no submitted sitemaps at the review).
- Inspect the careers hub and four city pages and request indexing.
- Check Page indexing and Google-selected canonicals after processing.
- Record non-brand clicks/impressions by /careers/ page and query over time.

Google can discover these static HTML links without running JavaScript.
FAQs are native accessible details elements. No FAQ rich-result promise or
JobPosting markup is used. The directory is not a vacancy feed.
Search Console provides search traffic; no new Analytics tracking was installed.
No personal account IDs, analytics exports or credentials are in this source.

Employer expansion: 119 unique employers, 50 banks/advisory firms, 20 investment managers,
50 hedge-fund/systematic employers. Collections share parent employers where appropriate.
US nationwide filtering is separate from verified New York City offices.
