import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { Hallmark } from "@/components/hallmark";
import { PageHead } from "@/components/page-head";
import { area, areaDoc, blob, item, phase, phaseItems, site, source, tagLabel } from "@/lib/content";

export const dynamicParams = false;
export const generateStaticParams = () => site.items.map((i) => ({ id: i.id }));

type Props = { params: Promise<{ id: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const i = item((await params).id);
  return i ? { title: `${i.id}: ${i.statement}`, description: `${i.statement}. Averforge Blueprint item ${i.id}, phase ${i.phase}, owned by ${i.skill}.` } : {};
}

function Ids({ ids, none }: { ids: string[]; none: string }) {
  if (!ids.length) return <p className="text-muted-foreground">{none}</p>;
  return (
    <ul className="border-b border-border">
      {ids.map((d) => {
        const x = item(d)!;
        return (
          <li key={d} className="grid gap-x-4 border-t border-border py-2.5 sm:grid-cols-[6rem_1fr]">
            <Hallmark href={`/blueprint/${d}/`} className="self-start justify-self-start">{d}</Hallmark>
            <span className="text-sm">{x.statement}</span>
          </li>
        );
      })}
    </ul>
  );
}

export default async function ItemPage({ params }: Props) {
  const i = item((await params).id);
  if (!i) notFound();
  const a = area(i.area)!;
  const p = phase(i.phase)!;
  const siblings = site.items.filter((x) => x.area === i.area);
  const at = siblings.indexOf(i);
  const prev = siblings[at - 1];
  const next = siblings[at + 1];
  const doc = areaDoc(i.area);

  return (
    <div className="container-page pb-20">
      <div className="max-w-[48rem]">
        <PageHead mono trail={[{ href: "/", label: "Home" }, { href: "/blueprint/", label: "Blueprint" }, { href: `/blueprint/?area=${a.code}`, label: a.code }, { label: i.id }]}
          title={<><Hallmark variant="large" className="mb-4 flex w-fit">{i.id}</Hallmark><span className="sr-only">: </span>{i.statement}</>}>
          <p className="flex flex-wrap items-center gap-1.5">
            <Hallmark label={`Requirement: ${tagLabel(i.tag)}`}>{tagLabel(i.tag)}</Hallmark>
            <Hallmark label={i.tier === "ENT" ? "Tier: Enterprise" : "Tier: MVP"}>{i.tier}</Hallmark>
            <Hallmark href={`/blueprint/?phase=${p.id}`} label={`Phase ${p.id}: ${p.name}`}>{p.id} {p.name}</Hallmark>
            <span className="ml-2 text-sm">Owned by <Link className="link" href={`/skills/${i.skill}/`}>{i.skill}</Link></span>
          </p>
          {i.tag !== "M" && (
            <p className="text-sm text-muted-foreground">
              As written in the Blueprint: <code className="font-mono text-foreground">{i.tag}</code>.
              {i.tag.includes("S") && " A situational item becomes mandatory once its trigger applies."}
            </p>
          )}
        </PageHead>

        <div className="space-y-12">
          <section aria-labelledby="detail-title" className="space-y-2">
            <h2 id="detail-title" className="type-display text-2xl">Detail</h2>
            <p className="text-muted-foreground">
              The reasoning, options and current versions for this area are in{" "}
              {doc ? <Link className="link" href={doc}>{a.detailTitle}</Link> : <span>{a.detailTitle}</span>}.
            </p>
          </section>
          <section aria-labelledby="deps-title" className="space-y-3">
            <h2 id="deps-title" className="type-display text-2xl">Depends on</h2>
            <Ids ids={i.dependsOn} none="Nothing: this item can start on its own." />
          </section>
          <section aria-labelledby="req-title" className="space-y-3">
            <h2 id="req-title" className="type-display text-2xl">Required by</h2>
            <Ids ids={i.requiredBy} none="No other item depends on this one." />
          </section>
          <section aria-labelledby="sources-title" className="space-y-3">
            <h2 id="sources-title" className="type-display text-2xl">Sources</h2>
            {i.sources.length ? (
              <ol className="space-y-2">
                {i.sources.map((n) => {
                  const s = source(n);
                  return s ? <li key={n} className="grid grid-cols-[3rem_1fr] text-sm"><span className="font-mono text-muted-foreground">[{n}]</span><a className="link break-words" href={s.url} rel="noopener noreferrer">{s.text}</a></li> : null;
                })}
              </ol>
            ) : <p className="text-muted-foreground">No numbered source for this item.</p>}
          </section>
          <section aria-labelledby="phase-title" className="space-y-2">
            <h2 id="phase-title" className="type-display text-2xl">In phase {p.id}: {p.name}</h2>
            <p>{p.goal}. <span className="text-muted-foreground">Gate to exit: {p.gate}.</span></p>
            <p className="text-sm"><Link className="link" href={`/blueprint/?phase=${p.id}`}>All {phaseItems(p.id).length} items in {p.id}</Link> · <Link className="link" href="/docs/phases/">Phases and gates</Link></p>
          </section>
          <p className="text-sm text-muted-foreground">
            Source: <a className="link" href={blob("averforge-blueprint.md")} rel="noopener noreferrer">averforge-blueprint.md</a>, section 1.
          </p>
        </div>

        <nav aria-label={`Previous and next ${a.code} item`} className="mt-16 flex justify-between gap-4 border-t border-border pt-6 text-sm">
          {prev ? <Link className="inline-flex min-h-10 items-center gap-2 font-mono hover:text-primary" href={`/blueprint/${prev.id}/`}><ArrowLeft aria-hidden="true" className="size-4" /> {prev.id}</Link> : <span />}
          {next && <Link className="inline-flex min-h-10 items-center gap-2 font-mono hover:text-primary" href={`/blueprint/${next.id}/`}>{next.id} <ArrowRight aria-hidden="true" className="size-4" /></Link>}
        </nav>
      </div>
    </div>
  );
}
