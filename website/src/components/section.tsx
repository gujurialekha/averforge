import type { ReactNode } from "react";

// A numbered home section: mono rail (number + overline) on the left, content on the right (design.md 15.1).
export function Section({ n, overline, title, id, action, children }: {
  n: string; overline: string; title: string; id: string; action?: ReactNode; children: ReactNode;
}) {
  return (
    <section aria-labelledby={`${id}-title`} id={id} className="border-t border-border py-[var(--space-section)]">
      <div className="container-page grid gap-6 lg:grid-cols-[12rem_1fr] lg:gap-10">
        <p className="overline flex gap-3 lg:flex-col lg:gap-1">
          <span className="text-foreground">{n}</span>
          <span>{overline}</span>
        </p>
        <div className="min-w-0">
          <div className="mb-8 flex flex-wrap items-end justify-between gap-4">
            <h2 id={`${id}-title`} className="type-display max-w-[40rem] text-3xl">{title}</h2>
            {action}
          </div>
          {children}
        </div>
      </div>
    </section>
  );
}
