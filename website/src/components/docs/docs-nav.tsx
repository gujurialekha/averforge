import Link from "next/link";
import { docHref, docPages } from "@/lib/docs";
import { cn } from "@/lib/utils";

// Docs sidebar (design.md 12.9): groups, the current page marked with an accent bar, skills as native disclosures.
export function DocsNav({ current }: { current: string }) {
  const link = (slug: string[], title: string, mono = false) => {
    const here = slug.join("/") === current;
    return (
      <Link href={docHref(slug)} aria-current={here ? "page" : undefined}
        className={cn("flex min-h-8 items-center border-l-2 border-transparent py-1 pr-2 pl-3 text-sm text-muted-foreground hover:text-foreground pointer-coarse:min-h-11",
          here && "border-primary font-semibold text-foreground", mono && "font-mono text-xs")}>
        {title}
      </Link>
    );
  };
  const skills = [...new Set(docPages.filter((d) => d.slug[0] === "skills").map((d) => d.slug[1]))];
  return (
    <nav aria-label="Documentation" className="space-y-6 text-sm">
      <div>
        <p className="overline mb-2 px-3">Get started</p>
        <ul>{docPages.filter((d) => d.group === "Get started").map((d) => <li key={d.title}>{link(d.slug, d.title)}</li>)}</ul>
      </div>
      <div>
        <p className="overline mb-2 px-3">Concepts</p>
        <ul>{docPages.filter((d) => d.group === "Concepts").map((d) => <li key={d.title}>{link(d.slug, d.title)}</li>)}</ul>
      </div>
      <div>
        <p className="overline mb-2 px-3">Skills ({skills.length})</p>
        <ul className="space-y-0.5">
          {skills.map((s) => {
            const pages = docPages.filter((d) => d.slug[0] === "skills" && d.slug[1] === s);
            const open = current === `skills/${s}` || current.startsWith(`skills/${s}/`);
            return (
              <li key={s}>
                <details open={open} className="group">
                  <summary className="flex min-h-8 cursor-pointer items-center px-3 py-1 text-sm hover:text-foreground pointer-coarse:min-h-11">{s}</summary>
                  <ul className="ml-3 border-l border-border">
                    {pages.map((d) => <li key={d.slug.join("/")}>{link(d.slug, d.slug.length === 2 ? "Instructions (SKILL.md)" : d.title)}</li>)}
                  </ul>
                </details>
              </li>
            );
          })}
        </ul>
      </div>
    </nav>
  );
}
