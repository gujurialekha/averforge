import type { Metadata } from "next";
import Link from "next/link";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { Hallmark } from "@/components/hallmark";
import { PageHead } from "@/components/page-head";
import { ItemRow } from "@/components/rows";
import { area, blob, counts, item, itemRow, site, skill } from "@/lib/content";
import { docHref, findDoc } from "@/lib/docs";

export const dynamicParams = false;
export const generateStaticParams = () => site.skills.map((s) => ({ slug: s.slug }));

type Props = { params: Promise<{ slug: string }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const s = skill((await params).slug);
  return s ? { title: s.slug, description: s.summary } : {};
}

export default async function SkillPage({ params }: Props) {
  const s = skill((await params).slug);
  if (!s) notFound();
  const index = site.skills.indexOf(s);
  const prev = site.skills[index - 1];
  const next = site.skills[index + 1];
  const items = s.items.map((id) => item(id)!);
  const related = [...new Set(items.flatMap((i) => i.dependsOn).map((d) => item(d)!.skill))].filter((k) => k !== s.slug);
  const toc = [
    ["overview", "Overview"],
    ...(items.length ? [["items", `Blueprint items (${items.length})`]] : []),
    ["references", "Reference documents"],
    ["requirements", "Requirements"],
    ...(related.length ? [["related", "Related skills"]] : []),
  ];

  // The description opens with the summary (shown as the lead) and ends with Use when / Not for (shown below): keep only what is left.
  const overview = [s.useWhen, s.notFor].reduce((d, part) => (part ? d.replace(part, "") : d), s.description.slice(s.summary.length)).trim();
  return (
    <div className="container-page pb-20">
      <div className="grid gap-10 lg:grid-cols-[1fr_18rem] lg:gap-16">
        <div className="min-w-0">
          <PageHead trail={[{ href: "/", label: "Home" }, { href: "/skills/", label: "Skills" }, { label: s.slug }]} title={s.slug} lead={s.summary}>
            {s.areas.length > 0 && (
              <p className="flex flex-wrap gap-1.5" aria-label="Blueprint areas">
                {s.areas.map((a) => <Hallmark key={a} href={`/blueprint/?area=${a}&skill=${s.slug}`} label={`${area(a)?.name}: items owned by ${s.slug}`}>{a}</Hallmark>)}
              </p>
            )}
          </PageHead>
          <p className="text-sm text-muted-foreground">
            Installed with the rest of Averforge: <Link className="link" href="/docs/">install for your agent</Link>.
          </p>
          <nav aria-label="On this page" className="mt-8 flex flex-wrap gap-x-5 gap-y-1 border-y border-border py-3 text-sm">
            <span className="overline self-center">On this page</span>
            {toc.map(([id, label]) => <a key={id} href={`#${id}`} className="inline-flex min-h-8 items-center text-muted-foreground hover:text-foreground">{label}</a>)}
          </nav>

          <section id="overview" aria-labelledby="overview-title" className="space-y-4 pt-10">
            <h2 id="overview-title" className="type-display text-3xl">Overview</h2>
            {overview && <p className="max-w-[42rem]">{overview}</p>}
            <dl className="grid max-w-[42rem] gap-4 sm:grid-cols-2">
              {s.useWhen && <div className="rounded-md bg-surface p-4"><dt className="overline mb-1">Use when</dt><dd className="text-sm">{s.useWhen.replace(/^Use when /, "")}</dd></div>}
              {s.notFor && <div className="rounded-md bg-surface p-4"><dt className="overline mb-1">Not for</dt><dd className="text-sm">{s.notFor.replace(/^(Not for|Don't start it on your own for) /, "")}</dd></div>}
            </dl>
            <p className="text-sm"><Link className="link" href={docHref(["skills", s.slug])}>Read the full instructions (SKILL.md)</Link></p>
          </section>

          {items.length > 0 && (
            <section id="items" aria-labelledby="items-title" className="space-y-6 pt-14">
              <h2 id="items-title" className="type-display text-3xl">Blueprint items <span className="text-muted-foreground tabular-nums">({items.length})</span></h2>
              {s.areas.map((a) => {
                const rows = items.filter((i) => i.area === a);
                return (
                  <div key={a}>
                    <h3 className="mb-2 flex items-center gap-2 text-base font-semibold"><Hallmark>{a}</Hallmark> {area(a)?.name} <span className="font-normal text-muted-foreground tabular-nums">· {rows.length}</span></h3>
                    <ul className="border-b border-border">{rows.map((i) => <ItemRow key={i.id} item={itemRow(i)} showSkill={false} />)}</ul>
                  </div>
                );
              })}
            </section>
          )}

          <section id="references" aria-labelledby="references-title" className="space-y-4 pt-14">
            <h2 id="references-title" className="type-display text-3xl">Reference documents</h2>
            <p className="max-w-[42rem] text-muted-foreground">The skill loads these files when a task needs them. Each one is also published in the docs.</p>
            <ul className="border-b border-border">
              {s.references.map((r) => {
                const d = findDoc(["skills", s.slug, r]);
                return (
                  <li key={r} className="flex flex-wrap items-baseline justify-between gap-x-4 border-t border-border py-3">
                    <Link className="link" href={docHref(["skills", s.slug, r])}>{d?.title ?? r}</Link>
                    <span className="font-mono text-xs text-muted-foreground">references/{r}.md</span>
                  </li>
                );
              })}
            </ul>
          </section>

          <section id="requirements" aria-labelledby="requirements-title" className="space-y-3 pt-14">
            <h2 id="requirements-title" className="type-display text-3xl">Requirements</h2>
            <p className="max-w-[42rem]">{s.compatibility}</p>
          </section>

          {related.length > 0 && (
            <section id="related" aria-labelledby="related-title" className="space-y-3 pt-14">
              <h2 id="related-title" className="type-display text-3xl">Related skills</h2>
              <p className="text-muted-foreground">Skills that own items this skill&apos;s items depend on.</p>
              <ul className="flex flex-wrap gap-2">{related.map((k) => <li key={k}><Link className="link" href={`/skills/${k}/`}>{k}</Link></li>)}</ul>
            </section>
          )}

          <nav aria-label="Previous and next skill" className="mt-16 flex justify-between gap-4 border-t border-border pt-6 text-sm">
            {prev ? <Link className="inline-flex min-h-10 items-center gap-2 hover:text-primary" href={`/skills/${prev.slug}/`}><ArrowLeft aria-hidden="true" className="size-4" /> {prev.slug}</Link> : <span />}
            {next && <Link className="inline-flex min-h-10 items-center gap-2 hover:text-primary" href={`/skills/${next.slug}/`}>{next.slug} <ArrowRight aria-hidden="true" className="size-4" /></Link>}
          </nav>
        </div>

        <aside aria-labelledby="facts-title" className="lg:pt-12">
          <div className="space-y-4 rounded-lg border border-border p-5 lg:sticky lg:top-[calc(var(--header-height)+var(--space-6))]">
            <h2 id="facts-title" className="overline">Facts</h2>
            <p className="flex flex-wrap gap-1.5"><Hallmark>v{s.version}</Hallmark><Hallmark>{s.license}</Hallmark></p>
            <dl className="space-y-3 text-sm">
              <div>
                <dt className="text-muted-foreground">Review tier</dt>
                <dd className="capitalize">{s.riskTier}</dd>
                <dd className="text-xs text-muted-foreground">How much review a change to this skill needs.</dd>
              </div>
              <div><dt className="text-muted-foreground">Next review due</dt><dd className="font-mono">{s.reviewBy}</dd></div>
              <div><dt className="text-muted-foreground">Items</dt><dd className="tabular-nums">{items.length ? `${items.length} of ${counts.items}` : s.slug === "averforge" ? `All ${counts.items} items` : "Owns none; holds the review rubric and checklists"}</dd></div>
              <div><dt className="text-muted-foreground">Works with</dt><dd>{s.compatibility.split(". ")[0]}.</dd></div>
              <div><dt className="text-muted-foreground">Source</dt><dd><a className="link break-all" href={blob(`skills/${s.slug}/SKILL.md`)} rel="noopener noreferrer">skills/{s.slug}/SKILL.md</a></dd></div>
            </dl>
          </div>
        </aside>
      </div>
    </div>
  );
}
