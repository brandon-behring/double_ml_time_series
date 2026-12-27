# double-ml-time-series-web — AI authoring guide

Web companion to the Double Machine Learning for Time Series manuscript. Built with `@brandon_m_behring/book-scaffold-astro` (academic style, from npm; `package.json` holds the version range).

**Project context:**

This is a `web/` subdirectory inside the LaTeX repo at `~/Claude/double_ml_time_series/`. The LaTeX manuscript (`main.tex` + `chapters/*.tex`) is canonical; this Astro consumer is a parallel port. See the parent `CLAUDE.md` for the methodology rules of the host repo.

The pilot that started this port was GitHub issue [#1](https://github.com/brandon-behring/double_ml_time_series/issues/1); it closed on 2026-05-27.

**Where things live:**

- Chapters: `src/content/chapters/*.mdx` — frontmatter follows the academic schema
- Bibliography: pointed at `../bibliography.bib` via `BOOK_BIB_PATH` override in `package.json` (single source of truth; LaTeX and Astro read the same file)
- Cross-references: ids on `<Theorem>` / `<Figure>` → `src/data/labels.json` via `npm run build:labels`
- KaTeX macros: the `katexMacros` key in `astro.config.mjs` (consumer-side; merged on top of the scaffold's own macros)
- Upstream issue log: `UPSTREAM_ISSUES.md` (running log of friction surfaced during the port + scaffold PRs)
- Scaffold version: held at `~4.26.2` (patch releases only). `UPSTREAM_ISSUES.md` says why, and what a move to 4.27 or later needs (`numberStyle: 'per-kind'`, #103); read it before a bump.

**Upstream-first protocol:** when porting LaTeX friction surfaces (missing macro, schema mismatch, component gap), pause the port, file the issue at `brandon-behring/book-scaffold-astro` with label `consumer:double-ml-time-series` + `kind:<enhancement|api-friction|bug>`, implement the PR upstream, bump scaffold version, update `package.json`, log in `UPSTREAM_ISSUES.md`, then resume. See `~/.claude/projects/-home-brandon-behring-Claude-double-ml-time-series/memory/book_scaffold_strategy.md`.

**Toolkit reference:** [PACKAGE_DESIGN.md](https://github.com/brandon-behring/book-scaffold-astro/blob/v3.0/PACKAGE_DESIGN.md) — single source of truth for the API.
