import { SITE_URL, counts, site } from "@/lib/content";
import { docHref, docPages } from "@/lib/docs";

// llms.txt (llmstxt.org): a plain index of the site for agents, with links to the Markdown copies of the docs.
export const dynamic = "force-static";

export function GET() {
  const lines = [
    "# Averforge",
    "",
    `> ${counts.skills} Agent Skills for Claude Code, Codex and any SKILL.md agent, built on one ${counts.items}-item engineering Blueprint (v${site.version}, MIT).`,
    "",
    "## Skills",
    ...site.skills.map((s) => `- [${s.slug}](${SITE_URL}/md/skills/${s.slug}.md): ${s.summary}`),
    "",
    "## Docs",
    ...docPages.filter((d) => d.file && d.slug.length !== 2).map((d) => `- [${d.title}${d.slug[0] === "skills" ? ` (${d.slug[1]})` : ""}](${SITE_URL}/md/${d.slug.join("/")}.md)`),
    "",
    "## Optional",
    `- [Install](${SITE_URL}${docHref([])}): install commands for every supported agent`,
    `- [Blueprint](${SITE_URL}/blueprint/): all ${counts.items} items with phases, tiers and sources`,
    `- [Repository](${site.repository})`,
    "",
  ];
  return new Response(lines.join("\n"), { headers: { "content-type": "text/plain; charset=utf-8" } });
}
