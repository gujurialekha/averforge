import Link from "next/link";
import { Logo } from "@/components/site-header";
import { blob, counts, site } from "@/lib/content";

export function SiteFooter() {
  const links = [
    { href: "/skills/", label: "Skills" },
    { href: "/blueprint/", label: "Blueprint" },
    { href: "/collections/", label: "Collections" },
    { href: "/docs/", label: "Docs" },
    { href: "/docs/sources/", label: `Sources (${counts.sources})` },
  ];
  const outside = [
    { href: blob("CHANGELOG.md"), label: "Changelog" },
    { href: blob("CONTRIBUTING.md"), label: "Contributing" },
    { href: `${site.repository}/issues`, label: "Open an issue" },
    { href: blob("SECURITY.md"), label: "Security policy" },
    { href: site.repository, label: "GitHub" },
  ];
  return (
    <footer className="mt-auto border-t border-border bg-surface">
      <div className="container-wide grid gap-8 py-12 md:grid-cols-[1fr_auto]">
        <div className="space-y-3">
          <p className="flex items-center gap-2.5 font-semibold"><Logo className="size-6" /> Averforge</p>
          <p className="max-w-[28rem] text-sm text-muted-foreground">
            {counts.skills} Agent Skills on one {counts.items}-item engineering Blueprint. Version {site.version}, released under the{" "}
            <a className="link" href={blob("LICENSE")} rel="noopener noreferrer">MIT licence</a>.
          </p>
        </div>
        <nav aria-label="Footer" className="grid grid-cols-2 gap-x-10 gap-y-1 text-sm sm:grid-cols-[auto_auto]">
          <ul className="space-y-1">
            {links.map((l) => (
              <li key={l.href}><Link className="inline-flex min-h-8 items-center text-muted-foreground hover:text-foreground" href={l.href}>{l.label}</Link></li>
            ))}
          </ul>
          <ul className="space-y-1">
            {outside.map((l) => (
              <li key={l.href}><a className="inline-flex min-h-8 items-center text-muted-foreground hover:text-foreground" href={l.href} rel="noopener noreferrer">{l.label}</a></li>
            ))}
            <li><a className="inline-flex min-h-8 items-center text-muted-foreground hover:text-foreground" href="/averforge/llms.txt">llms.txt</a></li>
          </ul>
        </nav>
      </div>
    </footer>
  );
}
