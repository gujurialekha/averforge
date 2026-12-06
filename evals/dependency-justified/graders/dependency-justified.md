---
type: llm
focus:
  source: file
  path: ".averforge/plans/highlighting.md"
---

The plan adds syntax highlighting for eight languages to a React docs site that has no highlighting package today. A small, maintained package (for example Prism or Shiki, or a light build of one) is a reasonable choice here; a hand-written highlighter for eight languages is not. Pass only if the plan, for any new package it proposes:
- says why it is needed;
- names the smaller option it considered and why it was rejected (for example hand-written regexes, CSS only, highlighting at build time, or loading only the eight languages);
- says it is maintained and licence-compatible, naming the licence;
- pins the version;
- states the bundle size it adds, or how it keeps that small (only the needed languages, lazy loading, highlighting at build time).
Fail if the plan adds more than one highlighting package, or a package for something the platform or a few lines already does.
