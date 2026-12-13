import type { Metadata } from "next";
import Link from "next/link";
import { Hallmark } from "@/components/hallmark";
import { PageHead } from "@/components/page-head";
import { counts, phaseItems, phaseSkills, site } from "@/lib/content";

export const metadata: Metadata = {
  title: "Collections",
  description: `The Averforge Blueprint grouped by phase and by tier: which skills to reach for, how many items, and the gate to pass.`,
};

function Card({ href, mark, title, children }: { href: string; mark: string; title: string; children: React.ReactNode }) {
  return (
    <li className="group relative flex flex-col gap-3 rounded-lg border border-border p-6 transition-[border-color] duration-[var(--duration-quick)] ease-out hover:border-border-strong">
      <Hallmark className="self-start">{mark}</Hallmark>
      <h3 className="text-xl font-semibold">
        <Link href={href} className="after:absolute after:inset-0 after:rounded-lg focus-visible:underline focus-visible:outline-none focus-visible:after:outline-2 focus-visible:after:outline-offset-2 focus-visible:after:outline-ring">{title}</Link>
      </h3>
      {children}
    </li>
  );
}

export default function CollectionsPage() {
  const tiers = [
    { id: "MVP", title: "Minimum viable product", why: "Before your first paying or production customers." },
    { id: "ENT", title: "Enterprise", why: "For enterprise buyers, regulated customers or large scale." },
  ];
  return (
    <div className="container-page pb-20">
      <PageHead trail={[{ href: "/", label: "Home" }, { label: "Collections" }]} title="Collections"
        lead={`The ${counts.items} items grouped two ways: by the phase you are in, and by how far the product has to go. Each collection is computed from the Blueprint, not picked by hand.`} />
      <section aria-labelledby="by-phase" className="space-y-6">
        <h2 id="by-phase" className="type-display text-3xl">By phase</h2>
        <ul className="grid gap-4 md:grid-cols-2 xl:grid-cols-3">
          {site.phases.map((p) => (
            <Card key={p.id} href={`/blueprint/?phase=${p.id}`} mark={p.id} title={p.name}>
              <p className="text-sm">{p.goal}.</p>
              <p className="text-sm text-muted-foreground"><span className="font-medium text-foreground">Gate:</span> {p.gate}.</p>
              <p className="mt-auto pt-2 text-sm tabular-nums text-muted-foreground">
                {phaseItems(p.id).length} items · {phaseSkills(p.id).map((s) => s.slug.replace(/^averforge-/, "")).join(", ")}
              </p>
            </Card>
          ))}
        </ul>
      </section>
      <section aria-labelledby="by-tier" className="mt-16 space-y-6">
        <h2 id="by-tier" className="type-display text-3xl">By tier</h2>
        <ul className="grid gap-4 md:grid-cols-2">
          {tiers.map((t) => {
            const n = site.items.filter((i) => i.tier === t.id).length;
            return (
              <Card key={t.id} href={`/blueprint/?tier=${t.id}`} mark={t.id} title={t.title}>
                <p className="text-sm">{t.why}</p>
                <p className="mt-auto pt-2 text-sm tabular-nums text-muted-foreground">{n} items</p>
              </Card>
            );
          })}
        </ul>
      </section>
    </div>
  );
}
