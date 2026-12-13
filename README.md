Built static site for a plain Git pull and serve.

This branch holds only the generated files: 60 pages, stylesheet, sitemap, robots and the printable downloads. No build step is needed and no server code is involved. Regenerate with `python3 build.py` on the source branch and copy dist/ over this branch.

Canonical tags and sitemap.xml still name patrovex-site.netlify.app; change SITE in build.py before rebuilding once the final host is fixed.
