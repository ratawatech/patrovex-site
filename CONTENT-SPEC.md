# Patrovex content spec for the overnight batches

Every page in this batch is a single JSON file in `content/`. Nothing else in the
repo needs to change: the hub card, the guides menu entry and the sitemap entry are
all generated from the file. Read this page fully before writing, then run the
checker described at the end on every file before you hand it over.

## File and route

- One page per file: `content/<slug>.json`, where `<slug>` matches the route.
- `path` must be `/resources/<slug>/`: lowercase letters, digits and hyphens only,
  with the trailing slash. Example: `/resources/night-shift-coverage-plan/`.
- Do not create `/industries/` or `/operations/` pages in this batch.

## Required fields

| field | rule |
| --- | --- |
| `path` | `/resources/<slug>/`, matching the file name |
| `group` | exactly one of `scheduling`, `payroll`, `reporting-ops` |
| `title` | up to 70 characters, ends `\| Patrovex`, unique across the site |
| `description` | 110 to 180 characters, plain sentence, no quotes, unique across the site |
| `h1` | the page heading, sentence case, unique, not a copy of `title` |
| `lede` | one to three sentences under the heading: what the reader gets |
| `blocks` | at least four sections, 500 to 1300 words of prose in total |

Optional editorial fields, never rendered on the page: `claims` (list), `sources`
(list of `https://` URLs), `excluded` (list). Use them to record what you checked
and what you deliberately left out.

## Blocks

Each entry is an object. Allowed keys:

- `h2`: the section heading. Every section needs one.
- `p`: a paragraph, or a list of paragraphs.
- `bullets`: a list of short points.
- `note`: a single highlighted line.
- `cards`: only if you are adding a link grid; ask first, it is rarely needed.
- `kind`: `"band"` for the closing call-to-action section, at most one per page.
- `cta`: `true` on the closing band.

HTML inside `p` and `bullets` is limited to `a`, `strong`, `em`, `code`, `br`,
`span`, `ul`, `ol`, `li`, `p` and simple tables. Attributes: `href`, `rel`,
`target`, `style`, `class`, `scope`, `colspan`, `rowspan`. Links must be either
`https://` or an internal path beginning `/`.

## Internal linking

- Three or more links to existing pages per article, each with descriptive text.
  Never "click here" or a bare URL.
- Every internal link must already exist. The full list of live routes is in
  `checks/link-targets.txt`. The checker rejects a link to anything else.
- Prefer linking to the page a reader would want next, not to the home page.

## Voice

Match the existing guides; read two before writing: `content/guard-shift-handover.json`
and `content/client-daily-report.json`.

- Short sentences. Concrete nouns. Second person: "you", "the guard", "the office".
- Describe the job as it is done, then what the record shows. No adjectives doing
  the work of a fact.
- British spellings with Indian usage, as the rest of the site uses.
- No em dashes or en dashes anywhere. Use a comma or a full stop.
- Straight quotes only, never curly quotes.
- Do not write about "we" as a company that has helped clients. The pages are
  written for the reader running the operation.

## Rejected on sight

The checker fails a file that does any of these, and so will I:

- AI-tell vocabulary: delve, leverage, seamless, robust, comprehensive, holistic,
  streamline, elevate, foster, empower, craft, underscore, showcase, groundbreaking,
  renowned, boasts, pivotal, vibrant, crucial, intricate, garner, profound,
  revolutionary, cutting-edge, state-of-the-art, best-in-class, world-class,
  industry-leading, game-changing, unparalleled, synergy, paradigm, ecosystem,
  utilize.
- Any statistic, percentage, price, currency amount, "per user" style pricing, or
  claim about team size, customer count or client history.
- Guarantees, warranties, "proven track record", "industry standard".
- Named clients or real people. Hypothetical roles only: "a guard", "the site manager".
- Product claims that are not on the live site. Check `/features/` and `/faq/`
  before asserting what the app does, and say plainly what it does not do.
- Legal advice or retention periods stated as fact. Point at the contract, the
  insurer, or the local rule instead.
- Thin pages: under 500 words of prose, or sections that restate each other.

## Before you hand a batch over

```
python3 checks/check_batch.py --dir path/to/your-json-folder
python3 build.py
python3 checks/check_site.py --expected <161 + your page count> --baseline-sitemap checks/baseline-161.xml
```

The first command is the content gate. The other two prove the site still builds
with your pages in it.

## Branch and commit rules

- Branch off `review-161-routes-2026-12-15`. Name it `batch-<cluster>-<yyyymmdd>`.
- Begin every commit message with `[CF-Pages-Skip]` so Cloudflare does not build a
  public preview. This is not optional.
- Touch only your own files in `content/`. Do not edit `build.py`,
  `content/resources.json`, `checks/`, or another batch's pages.
- Never push `main`, `gh-pages`, `preview-40` or `review-161-routes-2026-12-15`.
- No deployment, no hosting change, no settings change.
