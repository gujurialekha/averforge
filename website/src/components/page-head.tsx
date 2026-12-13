import Link from "next/link";
import type { ReactNode } from "react";

// Breadcrumbs (design.md 12.20) and the page title block shared by the inner pages.
export function Breadcrumbs({ trail }: { trail: { href?: string; label: string }[] }) {
  return (
    <nav aria-label="Breadcrumb" className="text-sm text-muted-foreground">
      <ol className="flex flex-wrap items-center">
        {trail.map((t, i) => (
          <li key={i} className="flex items-center">
            {i > 0 && <span aria-hidden="true" className="px-2">/</span>}
            {t.href ? <Link href={t.href} className="inline-flex min-h-6 items-center hover:text-foreground hover:underline">{t.label}</Link>
              : <span aria-current="page" className="text-foreground">{t.label}</span>}
          </li>
        ))}
      </ol>
    </nav>
  );
}

export function PageHead({ trail, title, lead, children, mono = false }: {
  trail: { href?: string; label: string }[]; title: ReactNode; lead?: ReactNode; children?: ReactNode; mono?: boolean;
}) {
  return (
    <div className="space-y-4 pt-8 pb-8 lg:pt-12">
      <Breadcrumbs trail={trail} />
      <h1 className={mono ? "type-display text-3xl" : "type-display text-4xl"}>{title}</h1>
      {lead && <p className="max-w-[42rem] text-lg text-muted-foreground">{lead}</p>}
      {children}
    </div>
  );
}
