// Documentation pages: each skill's SKILL.md and references/*.md, plus the phases and sources references,
// rendered from Markdown at build time. Server-side only.
import { readFileSync } from "node:fs";
import path from "node:path";
import { Marked, type Tokens } from "marked";
import { BASE, blob, site } from "@/lib/content";

const ROOT = path.resolve(process.cwd(), "..");

export type DocPage = { slug: string[]; title: string; file?: string; group: string };
export type TocEntry = { id: string; text: string; depth: number };

const title = (file: string, fallback: string) => {
  const h1 = /^#\s+(.+)$/m.exec(readFileSync(path.join(ROOT, file), "utf8"));
  return h1 ? h1[1].replace(/`/g, "").replace(/^\d+\.\s*/, "") : fallback;
};

export const docPages: DocPage[] = [
  { slug: [], title: "Install", group: "Get started" },
  { slug: ["how-it-works"], title: "How it works", group: "Concepts" },
  { slug: ["phases"], title: "Phases and gates", file: "skills/averforge/references/phases.md", group: "Concepts" },
  { slug: ["sources"], title: "Sources", file: "skills/averforge/references/sources.md", group: "Concepts" },
  ...site.skills.flatMap((s) => [
    { slug: ["skills", s.slug], title: s.slug, file: `skills/${s.slug}/SKILL.md`, group: s.slug },
    ...s.references.map((r) => {
      const file = `skills/${s.slug}/references/${r}.md`;
      return { slug: ["skills", s.slug, r], title: title(file, r), file, group: s.slug };
    }),
  ]),
];

export const docHref = (slug: string[]) => `/docs/${slug.map((s) => `${s}/`).join("")}`;
export const findDoc = (slug: string[] = []) => docPages.find((d) => d.slug.join("/") === slug.join("/"));

const itemIds = new Set(site.items.map((i) => i.id));
const known = new Map(docPages.filter((d) => d.file).map((d) => [d.file!, docHref(d.slug)]));

/** A link inside a repository Markdown file: to its docs page when there is one, else to GitHub. */
function resolve(href: string, from: string) {
  if (/^(https?:|mailto:|#)/.test(href)) return href;
  const [target, hash = ""] = href.split("#");
  const repoPath = path.posix.normalize(path.posix.join(path.posix.dirname(from), target));
  const page = known.get(repoPath);
  if (page) return `${BASE}${page}${hash ? `#${hash}` : ""}`;
  return blob(repoPath) + (hash ? `#${hash}` : "");
}

/** Removes every match, repeating until none is left: one pass can leave a match behind ("<!<!---->--> "). */
const stripAll = (text: string, re: RegExp) => {
  let before: string;
  do { before = text; text = text.replace(re, ""); } while (text !== before);
  return text;
};

export const slugify = (text: string) =>
  stripAll(text.toLowerCase(), /<[^>]+>/g).replace(/&[a-z]+;/g, "").replace(/[^a-z0-9]+/g, "-").replace(/^-|-$/g, "");

/** Renders a repository Markdown file (frontmatter stripped) to HTML, with heading IDs and a table of contents. */
export function renderDoc(file: string, body?: string) {
  let md = body ?? readFileSync(path.join(ROOT, file), "utf8");
  // Drop the frontmatter, comments and the file's own title: the page header already shows it.
  md = stripAll(md.replace(/^---\n[\s\S]*?\n---\n/, ""), /<!--[\s\S]*?-->/g).replace(/^\s*# .+\n/, "");
  const toc: TocEntry[] = [];
  const seen = new Map<string, number>();
  const marked = new Marked({ gfm: true });
  marked.use({
    renderer: {
      heading(this: { parser: { parseInline: (t: Tokens.Generic[]) => string } }, { tokens, depth, text }: Tokens.Heading) {
        const html = this.parser.parseInline(tokens);
        let id = slugify(text) || "section";
        const n = seen.get(id) ?? 0;
        seen.set(id, n + 1);
        if (n) id = `${id}-${n}`;
        if (depth === 2 || depth === 3) toc.push({ id, text: text.replace(/[`*_]/g, ""), depth });
        return `<h${depth} id="${id}">${html}</h${depth}>\n`;
      },
      link(this: { parser: { parseInline: (t: Tokens.Generic[]) => string } }, { href, title: t, tokens }: Tokens.Link) {
        const url = resolve(href, file);
        const external = /^https?:/.test(url) && !url.startsWith("https://gujurialekha.github.io/averforge");
        return `<a href="${url}"${t ? ` title="${t}"` : ""}${external ? ' rel="noopener noreferrer"' : ""}>${this.parser.parseInline(tokens)}</a>`;
      },
    },
  });
  // Wide tables scroll inside their own focusable region, never the page (WCAG 1.4.10). Blueprint IDs in table
  // cells link to their item pages and never break at the hyphen.
  const html = (marked.parse(md, { async: false }) as string)
    .replace(/<td>([\s\S]*?)<\/td>/g, (_, cell: string) => cell.includes("<a ") ? `<td>${cell}</td>` : `<td>${cell.replace(/(?<![\w/#-])([A-Z]{2,5}-\d{2,3})(?![\w-])/g,
      (id) => (itemIds.has(id) ? `<a class="id" href="${BASE}/blueprint/${id}/">${id}</a>` : id))}</td>`)
    // Each cell carries its column name, so narrow screens can show rows as labelled cards (globals.css).
    .replace(/<table>([\s\S]*?)<\/table>/g, (_, t: string) => {
      const heads = [...t.matchAll(/<th[^>]*>([\s\S]*?)<\/th>/g)].map((m) => stripAll(m[1], /<[^>]+>/g).replace(/"/g, "&quot;"));
      const rows = t.replace(/<tr>([\s\S]*?)<\/tr>/g, (_r, cells: string) => {
        let n = 0;
        return `<tr>${cells.replace(/<td(?=[\s>])/g, () => `<td data-label="${heads[n++] ?? ""}"`)}</tr>`;
      });
      return `<div class="table-scroll" tabindex="0" role="region" aria-label="Scrollable table"><table>${rows}</table></div>`;
    });
  return { html, toc };
}
