import type { Metadata } from "next";
import Link from "next/link";
import { cn } from "@/lib/utils";
import { notFound } from "next/navigation";
import { ArrowLeft, ArrowRight } from "lucide-react";
import { CopyPage, DocsMenu, Toc } from "@/components/docs/docs-client";
import { DocsNav } from "@/components/docs/docs-nav";
import { ForgeBlock } from "@/components/forge-block";
import { HowItWorks, HowItWorksTranscript } from "@/components/how-it-works";
import story from "@/content/how-it-works.json";
import { Breadcrumbs } from "@/components/page-head";
import { BASE, blob, counts, site, skill } from "@/lib/content";
import { docHref, docPages, findDoc, renderDoc, type TocEntry } from "@/lib/docs";

export const dynamicParams = false;
export const generateStaticParams = () => docPages.map((d) => ({ slug: d.slug }));

type Props = { params: Promise<{ slug?: string[] }> };

export async function generateMetadata({ params }: Props): Promise<Metadata> {
  const d = findDoc((await params).slug);
  if (!d) return {};
  const s = d.slug[0] === "skills" ? skill(d.slug[1]) : undefined;
  return {
    title: d.slug.length === 3 ? `${d.title} (${d.slug[1]})` : d.slug.length === 2 && s ? `${s.slug} instructions` : d.title,
    description: s && d.slug.length === 2 ? s.summary : `${d.title}: Averforge documentation.`,
  };
}

function Install() {
  const coordinator = skill("averforge")!;
  return (
    <>
      <div className="prose">
      <p className="text-lg text-muted-foreground">
        Install the {counts.skills} skills into the coding agent you use. Pick your agent below; each panel has its
        commands, what the safety hook does there, and how the support was checked.
      </p>
      <h2 id="choose-your-agent">Choose your agent</h2>
      </div>
      <ForgeBlock panels={site.install} className="my-6" />
      <div className="prose">
      <h2 id="requirements">Requirements</h2>
      <p>{coordinator.compatibility}</p>
      <h2 id="after-installing">After installing</h2>
      <p>
        Ask for Averforge by name, for example <code>/averforge plan a billing page</code>. It writes a plan and waits
        for your approval before it builds. Each domain skill also works on its own: ask about an API, a migration or
        a deploy and the matching skill applies.
      </p>
      <p>
        Support levels: <strong>Tested live</strong> means the install was run in that agent;{" "}
        <strong>Built from its docs</strong> means it follows the agent&apos;s documentation and hasn&apos;t been run live.
      </p>
      </div>
    </>
  );
}

function HowItWorksPage() {
  return (
    <div className="space-y-12">
      <p className="max-w-[42rem] text-lg text-muted-foreground">{story.example}. The coordinator briefs each skill and collects what it returns; you approve the plan and anything risky; every step leaves evidence.</p>
      <HowItWorks id="how-it-works-art" />
      <section aria-labelledby="transcript" className="space-y-4">
        <h2 id="transcript" className="type-display text-2xl">Transcript</h2>
        <HowItWorksTranscript />
      </section>
    </div>
  );
}

const installToc: TocEntry[] = [
  { id: "choose-your-agent", text: "Choose your agent", depth: 2 },
  { id: "requirements", text: "Requirements", depth: 2 },
  { id: "after-installing", text: "After installing", depth: 2 },
];

export default async function DocPage({ params }: Props) {
  const slug = (await params).slug ?? [];
  const d = findDoc(slug);
  if (!d) notFound();
  const i = docPages.indexOf(d);
  const prev = docPages[i - 1];
  const next = docPages[i + 1];
  const s = d.slug[0] === "skills" ? skill(d.slug[1]) : undefined;
  const doc = d.file ? renderDoc(d.file, s && d.slug.length === 2 ? s.body : undefined) : null;
  const toc = doc ? doc.toc : d.slug[0] === "how-it-works" ? [] : installToc;
  const rail = toc.length >= 3; // a one- or two-link rail only narrows the reading column
  const trail = [
    { href: "/docs/", label: "Docs" },
    ...(d.slug[0] === "skills" ? [{ href: `/skills/${d.slug[1]}/`, label: d.slug[1] }] : []),
    { label: d.slug.length === 2 && s ? "Instructions" : d.title },
  ];
  const title = d.slug.length === 2 && s ? `${s.slug}` : d.title;

  return (
    <div className={cn("container-wide grid gap-10 pb-20 lg:grid-cols-[var(--sidebar-width)_minmax(0,1fr)]", rail && "xl:grid-cols-[var(--sidebar-width)_minmax(0,1fr)_var(--toc-width)]")}>
      <aside aria-label="Docs navigation" className="hidden lg:block">
        <div className="sticky top-[calc(var(--header-height)+var(--space-6))] max-h-[calc(100dvh-var(--header-height)-var(--space-12))] overflow-y-auto pt-8 pb-6">
          <DocsNav current={d.slug.join("/")} />
        </div>
      </aside>
      <article className="min-w-0 pt-8 lg:pt-12">
        <div className="mb-6 flex flex-wrap items-center justify-between gap-3">
          <Breadcrumbs trail={trail} />
          <DocsMenu><DocsNav current={d.slug.join("/")} /></DocsMenu>
        </div>
        <header className="mb-8 flex flex-wrap items-end justify-between gap-4 border-b border-border pb-6">
          <div className="space-y-2">
            <h1 className="type-display text-4xl">{title}</h1>
            {d.slug.length === 2 && s && <p className="text-muted-foreground">Instructions the agent follows (SKILL.md, v{s.version})</p>}
            {d.slug.length === 3 && <p className="font-mono text-xs text-muted-foreground">{d.file}</p>}
          </div>
          {d.file && <CopyPage md={`${BASE}/md/${d.slug.join("/")}.md`} source={blob(d.file)} />}
        </header>
        {rail && <details className="mb-8 rounded-md border border-border xl:hidden">
          <summary className="flex min-h-11 cursor-pointer items-center px-4 text-sm font-medium">On this page</summary>
          <div className="pb-3"><Toc entries={toc} /></div>
        </details>}
        {doc ? <div className="prose" dangerouslySetInnerHTML={{ __html: doc.html }} /> : d.slug[0] === "how-it-works" ? <HowItWorksPage /> : <Install />}
        <div className="mt-12 flex flex-wrap items-center justify-between gap-4 border-t border-border pt-6 text-sm">
          {d.file ? <a className="link" href={blob(d.file).replace("/blob/", "/edit/")} rel="noopener noreferrer">Edit this page on GitHub</a> : <span />}
        </div>
        <nav aria-label="Previous and next page" className="mt-4 grid gap-3 sm:grid-cols-2">
          {prev ? (
            <Link href={docHref(prev.slug)} className="flex min-h-14 flex-col justify-center rounded-md border border-border px-4 py-2 hover:border-border-strong">
              <span className="flex items-center gap-1 text-xs text-muted-foreground"><ArrowLeft aria-hidden="true" className="size-3.5" /> Previous</span>
              <span className="text-sm font-medium">{prev.slug.length === 2 ? `${prev.slug[1]} instructions` : prev.title}</span>
            </Link>
          ) : <span />}
          {next && (
            <Link href={docHref(next.slug)} className="flex min-h-14 flex-col items-end justify-center rounded-md border border-border px-4 py-2 text-right hover:border-border-strong">
              <span className="flex items-center gap-1 text-xs text-muted-foreground">Next <ArrowRight aria-hidden="true" className="size-3.5" /></span>
              <span className="text-sm font-medium">{next.slug.length === 2 ? `${next.slug[1]} instructions` : next.title}</span>
            </Link>
          )}
        </nav>
      </article>
      {rail && <aside aria-label="Table of contents" className="hidden xl:block">
        <div className="sticky top-[calc(var(--header-height)+var(--space-6))] max-h-[calc(100dvh-var(--header-height)-var(--space-12))] overflow-y-auto pt-12 pb-6">
          <Toc entries={toc} />
        </div>
      </aside>}
    </div>
  );
}
