# Twice-weekly blog job (Tuesdays and Thursdays, live by 07:00 São Paulo)

This repo holds both Rapid Reforest sites. Netlify publishes them automatically on every push to `main`:
- `en/` → rapidreforest.com (Netlify project peppy-dusk-155c65)
- `pt/` → rapidreforest.com.br (Netlify project stupendous-genie-e03761)

**Keep this repo public.** The Rapid Reforest Netlify team is on a plan that only builds commits from its one verified Git contributor on *private* repos. Commits made by Claude (author `Claude <noreply@anthropic.com>`) were blocked with "Unrecognized Git contributor" while the repo was private (8 Dec 2026), so the post never went live. The repo was made public on 8 Dec 2026 to fix this. If it is ever made private again, scheduled posts will stop deploying unless the team upgrades to Pro.

Generator: `python3 build.py en` and `python3 build.py pt`, then `cp en_redirects en/_redirects` and `cp pt_redirects pt/_redirects`. Requires Python 3 + Pillow.

## Each run: one topic, published as an EN + PT pair

1. **Pick the topic.** First item in `blog_queue.json` with `"status": "todo"`. If the queue is empty, research new low-competition Atlantic Forest / wildlife / reforestation topics (Google Keyword Planner if a browser is available, otherwise web research), add 6 to the queue, and use the first.
2. **Research facts.** Use authoritative sources (ICMBio, IUCN, INPE, SOS Mata Atlântica, universities, peer-reviewed papers, government sites). Every number in the article must come from a cited source. 3–5 sources per article. No invented facts.
3. **Photos (open-licensed only).** Find 1 hero + 1–2 inline photos on Wikimedia Commons (use web search / the Commons file page to confirm the license). Accept only CC0, Public Domain, CC BY or CC BY-SA. Hotlink the `upload.wikimedia.org` thumbnail (≈1280px wide for the hero, 960px inline) — the build server cannot download from Wikimedia. Record each photo in the post's `credits` list: `{"what": "Hero photo: jaguar", "author": "Author Name", "license": "CC BY-SA 4.0", "url": "<Commons file page>"}`. Inline `<img>` tags pointing to remote URLs must include `width`, `height`, `alt`, and `loading="lazy"`. Never use photos of identifiable people. A project photo from `img/` is fine as an extra figure.
4. **Write the articles.** Portuguese first (bigger audience), then an English version written naturally for US/UK readers (not a literal translation). Follow the structure of the existing posts in `blog/en/` and `blog/pt/`:
   - `post-summary` facts box, intro, 5–8 `h2` sections, one `fact` box, one `post-fig` figure, internal links (at least: the Rapid Reforest project page, one other blog post, and teachers/professores or the tree calculator), the `post-cta` box, and a `faq` with 5 `<details>` Q&As. ~1,000–1,300 words.
   - Body files: `blog/pt/<pt-slug>.html` and `blog/en/<en-slug>.html`.
   - Metadata: add a post object at the **top** of `posts` in `blog_pt.json` and `blog_en.json` (newest first) with slug, `alt` (the other language's slug), title (≤60 characters, no "| Rapid Reforest"), desc (120–155 characters), h1, lede, hero (URL or local file), hero_alt, date (YYYY-MM-DD), date_label (pt: "9 de dezembro de 2026"; en: "December 9, 2026"), excerpt, sources, credits.
   - Plain, friendly language for a general audience (students, teachers, nature fans). Project facts that may be used: Mamanguape, Paraíba; 80,000 native trees; corridors for the blond capuchin (macaco-prego-dourado / Sapajus flavius); partners SEMAS-PB and Indigenous, Quilombola and local communities.
5. **Build and check.** Build both languages. Check: titles ≤60 chars, descriptions 120–155, one h1, FAQ + Article + BreadcrumbList JSON-LD present, hreflang pair present, no broken internal links (every `href="x.html"` exists in the output folder), images have alt text.
6. **Publish.** Commit with a message like `Blog: onça-pintada / jaguar` and push to `main`. Netlify deploys both sites (each deploy uses Netlify credits; keep it to one push per run).
7. **Verify live.** After ~2 minutes, fetch both new URLs (https://www.rapidreforest.com.br/<pt-slug> and https://www.rapidreforest.com/<en-slug>) and confirm HTTP 200 and the right title. If a browser is available, request indexing for both URLs in Google Search Console (account tomio@rapidreforest.com).
8. **Record.** Set the topic's status to `published` with the date in `blog_queue.json` (commit and push with the post), and append a line to the project doc `claude/blog-keyword-research.md` (Blog status section).
9. **Notify.** Finish with a short summary for the owner: the two titles, both live links, target keywords, and anything that needs attention.

If anything blocks publishing (build error, push rejected, site not live), do not retry repeatedly — report clearly what happened in the final summary.
