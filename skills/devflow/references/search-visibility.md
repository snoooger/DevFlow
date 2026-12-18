# Getting found: search engines and AI answers (SEO, AEO, GEO, AIO, SXO)

Contents: [One foundation, five names](#one-foundation-five-names) · [What never to do](#what-never-to-do) · [Decide before building](#decide-before-building) · [Crawl, render, index](#crawl-render-index) · [Each page](#each-page) · [Structured data](#structured-data) · [Being the answer](#being-the-answer) · [AI crawlers](#ai-crawlers) · [After the click](#after-the-click) · [Measure](#measure) · [Check before shipping](#check-before-shipping)

Read this when building or changing anything public that should be found: a site, landing page, blog, documentation, shop. Skip it for internal tools and screens behind a login.

## One foundation, five names

| Name | Where it shows | What decides it |
|---|---|---|
| **SEO** | Classic search results | The page can be crawled and indexed, matches the query, is linked to, and loads fast |
| **AEO** | Direct answers: snippets, voice, assistants | The question is asked and answered plainly on the page |
| **GEO** | Being cited or named in generated answers (ChatGPT, Perplexity, Gemini, Claude, Copilot) | The page can be fetched, holds facts worth quoting, and others mention the brand |
| **AIO** | Google's AI Overviews and AI Mode | The same as Google Search: indexed and eligible for a snippet. Google says no special file or markup is needed |
| **SXO** | What happens after the click | The page matches the intent, works well, and the next step is obvious |

Most of the work is shared. Build the foundation once, then add the few things that are specific to answers.

## What never to do

Nobody can promise a ranking or a citation. Report what was implemented and what was measured, never an outcome that has not happened.

Never: hidden text, keyword stuffing, markup describing content the page does not show, invented reviews, ratings, figures or authors, doorway pages, or pages generated in bulk that add nothing. These break search engines' spam policies and this skill's stance on honesty. The cost is the whole site's standing.

## Decide before building

For a public site, the plan carries a few lines on this:

- **Queries.** Ask the user for five to ten things their customers actually type or ask. If they have none, propose them and mark them as assumptions. With a search tool, look at what ranks and what gets cited for them today.
- **One intent per page.** A list of pages, each with the query it answers and its URL. Two pages competing for one query is a planning error.
- **Rendering.** Text, links and metadata are in the HTML the server sends: static generation or server rendering. Decide now; it is expensive to change later.
- **Languages and regions**, if more than one.
- **Measurement**: which tools, set up before launch so there is a baseline.

## Crawl, render, index

- **Content in the first HTML.** Googlebot and Bingbot run scripts, late and with limits. The AI crawlers measured so far (GPTBot, ClaudeBot, PerplexityBot and others, Vercel and MERJ, December 2024) do not. A canvas or WebGL scene is invisible to all of them. Check by fetching the URL without a browser and reading what comes back.
- **Real links.** `<a href>` to real URLs. Every page reachable within a few clicks. Content inside tabs and accordions is in the DOM from the start.
- **One URL per page.** A `rel="canonical"` on each page, one host and one trailing-slash form, permanent redirects (301) from the others.
- **Honest status codes.** 404 for missing pages, 301 for moved ones, never a 200 page that says "not found".
- **`robots.txt`** allows what should be found, does not block CSS or scripts, and names the sitemap. It stops crawling, not indexing: use `noindex` to keep a page out of results.
- **Staging is `noindex` and behind a login. Production is not.** A `noindex` carried into production is a classic outage: check it in the built output, not the source.
- **`sitemap.xml`** lists canonical URLs only, with true `lastmod` dates. Submit it in Google Search Console and Bing Webmaster Tools. IndexNow tells Bing and others about new URLs at once; Google does not use it.
- **Speed**: Core Web Vitals at the 75th percentile of real visits: LCP 2.5s or less, INP 200ms or less, CLS 0.1 or less.
- **Several languages**: a URL per language, `lang` on `<html>`, `hreflang` links that point both ways plus `x-default`. Offer a language switch; do not redirect by location.
- **Images**: `alt` text that says what the picture shows, width and height, modern formats. Lazy-load below the first screen, but never the largest image of the first screen (give that one `fetchpriority="high"`).

## Each page

- **`<title>`**: unique, the page's subject first and the brand last, about 50 to 60 characters.
- **Meta description**: unique, one or two sentences, up to about 155 characters. It is the advertisement in the result, not a ranking factor.
- **One `<h1>`** saying what the page is about. On a visual-led page the `h1` may be a short display line; then the supporting line under it says plainly what the product is and for whom.
- **Headings in order**, each describing the section under it. Semantic elements: `main`, `nav`, `article`, `section`, `header`, `footer`, real lists and tables.
- **Sharing tags**: `og:title`, `og:description`, `og:image` (1200 by 630, absolute URL), `og:url`, `og:type`, and `twitter:card`.
- **Link text** that names the destination. Links between related pages.
- **URLs**: short, lowercase, hyphenated, stable.
- **Dates**: published and updated dates visible on articles, and the same dates in the markup.

## Structured data

JSON-LD that describes only what the page shows.

| Page | Types |
|---|---|
| Whole site | `Organization` (name, URL, logo, `sameAs` to official profiles), `WebSite` |
| Article, post | `Article` or `BlogPosting`: headline, author as a `Person`, published and modified dates, image |
| Product, plan | `Product` with `Offer`; `AggregateRating` only from real, visible reviews |
| App | `SoftwareApplication` |
| Deep pages | `BreadcrumbList` |
| A place | `LocalBusiness` |
| Real questions and answers | `FAQPage` or `QAPage` |
| Also | `VideoObject`, `Event`, `JobPosting`, `Recipe` where they apply |

- Validate with Google's Rich Results Test and the Schema Markup Validator.
- Visible result features come and go: Google removed FAQ rich results in May 2026 and HowTo ones in 2023. The markup stays valid and still helps machines read the page. Do not promise a rich result; check Google's search gallery for what shows today.
- No review or rating markup about your own business that you wrote yourself.

## Being the answer

This is the part AEO, GEO and AIO add. It is about content, so much of it is the owner's work: say so in the report.

- **Answer first.** Under a heading worded as the question people ask, the first one or two sentences answer it completely and make sense alone, in about 40 to 60 words. Detail follows.
- **Sentences that survive being lifted out.** One fact per sentence, with the name instead of "it", and with numbers, units and dates.
- **Say what the thing is, once, plainly.** "X is a Y that does Z for W" on the home and about pages. The same name and description everywhere the brand appears.
- **Information nobody else has.** Original data, method, prices, limits, worked examples, honest comparisons. Engines cite what they cannot get elsewhere. In the GEO benchmark of Aggarwal and others (2024), adding statistics, quotations and cited sources raised visibility in generated answers, and keyword stuffing did not. A benchmark, not a guarantee.
- **Show who is speaking.** A named author with relevant experience, sources linked, an updated date.
- **Lists and tables** for steps, options and attributes: they are extracted cleanly.
- **A FAQ of real questions**, taken from support, sales and search queries, not invented to fill a section.
- **Mentions elsewhere.** Studies from 2025 and 2026 find generative engines lean on third-party sources more than on a brand's own pages: reviews, directories, community answers, press, documentation. That is earned by the owner. List it as their next step; never fake it.
- **Google's AI features** need no special file or markup: the page must be indexed and allowed to show a snippet. `nosnippet`, `max-snippet:0` and `data-nosnippet` also take the page out of AI answers.
- **`llms.txt`**: as of 2026 no major answer engine reads it for citations; Google has said it does not use it, and server logs show it is rarely fetched. It is useful for developer documentation that coding agents read. Otherwise skip it, and do not present it as GEO.

## AI crawlers

Three groups, controlled separately in `robots.txt`. Names change, so check each vendor's documentation.

| Group | Examples (December 2026) | Blocking it means |
|---|---|---|
| Training | `GPTBot`, `ClaudeBot`, `Google-Extended`, `CCBot` | Content is not used to train models. No effect on search ranking |
| Search index | `OAI-SearchBot`, `Claude-SearchBot`, `PerplexityBot` | The site cannot be cited in that assistant's search |
| Fetch for a user | `ChatGPT-User`, `Claude-User`, `Perplexity-User` | The assistant cannot open the page when a person asks it to |

To be cited, allow the second and third groups. Training is the owner's decision: ask, and record the answer. Check the CDN or firewall too: some block AI bots by default, whatever `robots.txt` says.

## After the click

A visit that bounces helps nobody. SXO is ordinary good product work applied to the landing moment.

- The first screen confirms the visitor is in the right place, in the words of the query and the search result.
- One primary action per page, visible without scrolling on a phone, repeated at the end.
- Nothing covers the content on arrival. Nothing shifts while loading.
- Near the action: the price, what happens next, real proof, a way to reach a person.
- Forms ask for little, support autofill, and explain errors.
- A next step for people who are not ready: a related page, an example, the docs.
- On a visual-led page the scene never delays the answer: headline and support text are HTML and paint first.

## Measure

- **Baseline before changing anything**: Search Console (queries, impressions, clicks, position, indexing, Core Web Vitals), Bing Webmaster Tools, and analytics.
- **AI referrals**: visits arriving from `chatgpt.com`, `perplexity.ai`, `gemini.google.com`, `copilot.microsoft.com`, `claude.ai`. Server logs show which crawlers come and what they fetch.
- **Citation check**: a fixed list of ten to twenty questions that do not contain the brand name, asked to each assistant on a schedule. Record whether the brand is named or cited, and who is instead. Answers vary between runs: follow the trend.
- Changes take weeks to show. The report says what was implemented and what the checks found. It does not forecast traffic.

## Check before shipping

Run `python <skill-dir>/scripts/seo_check.py <url, built folder or html file>`. It reads the HTML as a crawler without scripts would and reports: title, description, canonical, `lang`, viewport, headings, image `alt`, sharing tags, JSON-LD that parses, `noindex` and `nosnippet`, how much text is in the raw HTML, links without a destination, `hreflang`, and for a URL the status, `robots.txt` (including which AI crawlers are blocked) and the sitemap.

Then by hand: the Rich Results Test on one page of each type, the page on a phone, and Core Web Vitals. The script cannot judge content, intent or ranking, so say what was and was not checked.
