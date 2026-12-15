# 15 December: operations guide coverage

Baseline: 60 public routes from `preview-40` (05263ed). This branch adds 20 resource guides and retains all 60 original routes. It is not a release branch.

Topic inventory, not wording or product claims:
- https://novagems.com/information-centre/ lists workforce adoption, scheduling flexibility, guard retention, quality reviews, labour costs and performance feedback. The new Patrovex guides address distinct reader tasks under those themes.
- https://novagems.com/features/ separates recurring schedules, attendance, duties, inspections and reporting. The new guides explain manual operations where there is no verified equivalent feature. They do not promise repeat scheduling, shift claiming, inspections, automated work orders or collection of payments.
- https://novagems.com/blog/ was checked for topic overlap. Existing Patrovex guides for basic scheduling, onboarding, writing incident reports, patrol logs and billing arithmetic stay in place. The new pages tackle specific exceptions, handoffs and reviews rather than restating those guides.

Build check: `python3 build.py && python3 checks/check_site.py --expected 80 --baseline-sitemap /path/to/baseline-sitemap.xml`.

Before planning the next batch, compare its reader tasks against the 80-page sitemap and the existing guides hub. Keep examples hypothetical and operational, not legal, and separate manual guidance from features actually live. Do not create a page only to reach a number.
