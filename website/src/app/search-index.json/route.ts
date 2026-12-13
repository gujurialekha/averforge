import type { Entry } from "@/lib/search";
import { site } from "@/lib/content";
import { docHref, docPages } from "@/lib/docs";

// The command palette's index: every skill, Blueprint item and docs page. Fetched on the palette's first open.
export const dynamic = "force-static";

export function GET() {
  const entries: Entry[] = [
    ...site.skills.map((s) => ({ type: "Skill" as const, title: s.slug, href: `/skills/${s.slug}/`, meta: s.summary.slice(0, 80) })),
    ...site.items.map((i) => ({ type: "Item" as const, id: i.id, title: i.statement, href: `/blueprint/${i.id}/`, meta: i.skill.replace(/^averforge-/, "") })),
    ...docPages.map((d) => ({ type: "Doc" as const, title: d.slug.length === 2 ? `${d.slug[1]} instructions` : d.title, href: docHref(d.slug),
      meta: d.slug[0] === "skills" ? d.slug[1] : d.group })),
  ];
  return Response.json(entries);
}
