import Link from "next/link";
import { ArrowRight } from "lucide-react";
import { Button } from "@/components/ui/button";
import { ForgeBlock } from "@/components/forge-block";
import { HowItWorks } from "@/components/how-it-works";
import story from "@/content/how-it-works.json";
import { Hallmark } from "@/components/hallmark";
import { SkillRow } from "@/components/rows";
import { Section } from "@/components/section";
import { blob, counts, item, phaseItems, site, skill, skillRow, source, tagLabel } from "@/lib/content";

const SPECIMEN = "API-04"; // one real item, rendered end to end

export default function Home() {
  const specimen = item(SPECIMEN)!;
  const specimenArea = site.items.filter((i) => i.area === specimen.area).length;
  const coordinator = skill("averforge")!;
  const tiers = ["high", "medium", "low"].map((t) => [t, site.skills.filter((s) => s.riskTier === t).length] as const);
  const reviewBy = [...new Set(site.skills.map((s) => s.reviewBy))].sort();
  const latest = site.releases[0];

  return (
    <>
      {/* Hero: the claim and actions on the left, the forge block on the right (L1, asymmetric 7/5). Search is in the header. */}
      <section aria-labelledby="hero-title" className="container-page grid gap-12 pt-12 pb-16 lg:grid-cols-[7fr_5fr] lg:items-center lg:gap-16 lg:pt-20 lg:pb-24">
        <div className="min-w-0 space-y-6">
          <p className="overline">Averforge Blueprint · v{site.version}</p>
          <h1 id="hero-title" className="type-display text-display max-w-[16ch]">
            Plan, build, deploy and run a web app, with safety gates.
          </h1>
          <p className="max-w-[36rem] text-lg text-muted-foreground">
            {counts.skills} Agent Skills for Claude Code, Codex and any agent that reads SKILL.md, built on one{" "}
            {counts.items}-item engineering Blueprint. Every item has an ID, a phase and the sources behind it.
          </p>
          <div className="flex flex-wrap gap-3">
            <Button asChild size="lg"><a href="#install">Install Averforge</a></Button>
            <Button asChild size="lg" variant="secondary"><Link href="/docs/">Read the docs</Link></Button>
          </div>
        </div>
        <div className="min-w-0 space-y-3">
          <ForgeBlock panels={site.install} compact />
          <p className="text-sm text-muted-foreground">
            What happens next: ask for it by name, for example <code className="font-mono text-foreground">/averforge plan a billing page</code>.
            It writes a plan and waits for your approval before it builds.
          </p>
        </div>
      </section>

      {/* Proof line: every hallmark is a computed fact and a link. */}
      <div className="container-page pb-12">
        <ul aria-label="Averforge in numbers" className="flex flex-wrap gap-2">
          <li><Hallmark href="/skills/" variant="large">{counts.skills} skills</Hallmark></li>
          <li><Hallmark href="/blueprint/" variant="large">{counts.items} items</Hallmark></li>
          <li><Hallmark href="/blueprint/#areas" variant="large">{counts.areas} areas</Hallmark></li>
          <li><Hallmark href="/docs/phases/" variant="large">{counts.phases} phases</Hallmark></li>
          <li><Hallmark href="/docs/sources/" variant="large">{counts.sources} sources</Hallmark></li>
          <li><Hallmark href={blob("LICENSE")} variant="large">MIT</Hallmark></li>
        </ul>
      </div>

      <Section n="01" overline="How it works" id="how-it-works" title="How the skills work together"
        action={<Link href="/docs/how-it-works/" className="link inline-flex min-h-10 items-center gap-1 text-sm">Read it as text <ArrowRight aria-hidden="true" className="size-4" /></Link>}>
        <p className="mb-8 max-w-[42rem] text-muted-foreground">
          {story.example}. The coordinator hands each step to the skill that owns it, you approve what matters, and
          every step leaves evidence.
        </p>
        <HowItWorks id="home-how-it-works" />
      </Section>

      <Section n="02" overline="Skills" id="skills" title={`The ${counts.skills} skills`}
        action={<Link href="/skills/" className="link inline-flex min-h-10 items-center gap-1 text-sm">View the directory <ArrowRight aria-hidden="true" className="size-4" /></Link>}>
        <p className="mb-6 max-w-[42rem] text-muted-foreground">
          In the order a project meets them. Each skill works on its own; the coordinator runs them together and
          keeps the plan, the evidence and the approvals in one place.
        </p>
        <ul className="border-b border-border">{site.skills.map((s) => <SkillRow key={s.slug} skill={skillRow(s)} />)}</ul>
      </Section>

      <Section n="03" overline="Phases" id="phases" title="From idea to production">
        <p className="mb-6 max-w-[42rem] text-muted-foreground">
          Every Blueprint item belongs to one of {counts.phases} phases. Each phase ends at a gate: don&apos;t start the
          next one until the gate is met.
        </p>
        <ol className="border-b border-border">
          {site.phases.map((p) => (
            <li key={p.id} className="grid gap-x-6 gap-y-1 border-t border-border py-4 md:grid-cols-[3.5rem_minmax(0,2fr)_minmax(0,3fr)_5rem] md:items-baseline">
              <Hallmark href={`/blueprint/?phase=${p.id}`} label={`Phase ${p.id}: ${p.name}, ${phaseItems(p.id).length} items`} className="justify-self-start">{p.id}</Hallmark>
              <div>
                <h3 className="font-semibold">{p.name}</h3>
                <p className="text-muted-foreground">{p.goal}.</p>
              </div>
              <p className="text-sm text-muted-foreground"><span className="font-medium text-foreground">Gate:</span> {p.gate}.</p>
              <p className="text-sm tabular-nums text-muted-foreground md:text-right">{phaseItems(p.id).length} items</p>
            </li>
          ))}
        </ol>
      </Section>

      <Section n="04" overline="Specimen" id="specimen" title="One item, end to end">
        <article aria-labelledby="specimen-title" className="max-w-[48rem] space-y-6 rounded-lg border border-border p-6 sm:p-8">
          <div className="space-y-3">
            <Hallmark href={`/blueprint/${specimen.id}/`} variant="large">{specimen.id}</Hallmark>
            <h3 id="specimen-title" className="text-2xl font-semibold">{specimen.statement}</h3>
            <p className="flex flex-wrap gap-1.5">
              <Hallmark label={`Requirement: ${tagLabel(specimen.tag)}`}>{tagLabel(specimen.tag)}</Hallmark>
              <Hallmark>{specimen.tier}</Hallmark>
              <Hallmark label={`Phase ${specimen.phase}`}>{specimen.phase}</Hallmark>
            </p>
          </div>
          <dl className="grid gap-x-6 gap-y-3 text-sm sm:grid-cols-[9rem_1fr]">
            <dt className="text-muted-foreground">Depends on</dt>
            <dd className="flex flex-wrap gap-1.5">{specimen.dependsOn.map((d) => <Hallmark key={d} href={`/blueprint/${d}/`}>{d}</Hallmark>)}</dd>
            <dt className="text-muted-foreground">Required by</dt>
            <dd className="flex flex-wrap gap-1.5">
              {specimen.requiredBy.length ? specimen.requiredBy.map((d) => <Hallmark key={d} href={`/blueprint/${d}/`}>{d}</Hallmark>) : "No other item depends on it."}
            </dd>
            <dt className="text-muted-foreground">Sources</dt>
            <dd>
              <ol className="space-y-1">
                {specimen.sources.map((n) => {
                  const s = source(n);
                  return s ? <li key={n}><span className="font-mono text-xs">[{n}]</span> <a className="link" href={s.url} rel="noopener noreferrer">{s.text}</a></li> : null;
                })}
              </ol>
            </dd>
            <dt className="text-muted-foreground">Owned by</dt>
            <dd><Link className="link" href={`/skills/${specimen.skill}/`}>{specimen.skill}</Link></dd>
          </dl>
          <p className="text-sm">
            <Link className="link" href={`/blueprint/?area=${specimen.area}`}>See all {specimenArea} {specimen.area} items</Link>
          </p>
        </article>
      </Section>

      <Section n="05" overline="Areas" id="areas" title="Browse by area">
        <ul className="grid grid-cols-1 gap-x-6 border-t border-border sm:grid-cols-2 lg:grid-cols-3 xl:grid-cols-5">
          {site.areas.map((a) => (
            <li key={a.code} className="border-b border-border">
              <Link href={`/blueprint/?area=${a.code}`} className="flex min-h-14 items-center gap-3 px-2 py-3 transition-[background-color] duration-[var(--duration-quick)] ease-out hover:bg-surface">
                <span className="inline-flex min-w-14 justify-center rounded-xs border border-border-strong px-1.5 font-mono text-xs font-medium">{a.code}</span>
                <span className="min-w-0 flex-1 text-sm">{a.name}</span>
                <span className="text-sm tabular-nums text-muted-foreground">{a.count}</span>
              </Link>
            </li>
          ))}
        </ul>
      </Section>

      <Section n="06" overline="Install" id="install" title="Install for your agent">
        <div className="space-y-4">
          <ForgeBlock panels={site.install} />
          <p className="max-w-[42rem] text-sm text-muted-foreground">
            <span className="font-medium text-foreground">Requirements:</span> {coordinator.compatibility}
          </p>
        </div>
      </Section>

      <Section n="07" overline="Quality" id="quality" title="How quality is kept">
        <div className="grid gap-10 lg:grid-cols-[3fr_2fr]">
          <dl className="divide-y divide-border border-y border-border">
            {[
              ["Sourced", <>Items cite <Link className="link" href="/docs/sources/">{counts.sources} numbered sources</Link>: standards, RFCs and vendor documentation, with dates.</>],
              ["Next review due", <>Every skill names an owner and the date its next review is due ({reviewBy.join(", ")}). The repository&apos;s checks warn once a date has passed.</>],
              ["Review tiers", <>Each skill has a review tier: {tiers.map(([t, n]) => `${n} ${t}`).join(", ")}. A change to a higher-tier skill gets more review.</>],
              ["Checked by scripts", <><code className="font-mono text-sm">kit.py check</code> fails the build when skills, versions, install panels or generated files disagree.</>],
              ["Versioned", <>Every skill and plugin manifest carries the same version, v{site.version}{latest ? `, released ${latest.date}` : ""}.</>],
            ].map(([term, text]) => (
              <div key={term as string} className="grid gap-1 py-4 sm:grid-cols-[11rem_1fr] sm:gap-6">
                <dt className="font-semibold">{term}</dt>
                <dd className="text-muted-foreground">{text}</dd>
              </div>
            ))}
          </dl>
          <aside aria-labelledby="no-claims" className="self-start rounded-lg bg-surface p-6">
            <h3 id="no-claims" className="mb-3 text-base font-semibold">What this site doesn&apos;t claim</h3>
            <ul className="list-disc space-y-1.5 pl-5 text-sm text-muted-foreground">
              <li>No usage statistics, download counts or stars.</li>
              <li>No ratings, scores or &ldquo;popular&rdquo; labels.</li>
              <li>No third-party certification. The checks are the repository&apos;s own, and you can run them.</li>
            </ul>
          </aside>
        </div>
      </Section>

      {latest && (
        <Section n="08" overline="Changes" id="changes" title="Recently released"
          action={<a className="link inline-flex min-h-10 items-center gap-1 text-sm" href={blob("CHANGELOG.md")} rel="noopener noreferrer">Full changelog <ArrowRight aria-hidden="true" className="size-4" /></a>}>
          <div className="grid gap-4 border-t border-border pt-5 sm:grid-cols-[11rem_1fr]">
            <p className="flex items-start gap-2"><Hallmark>v{latest.version}</Hallmark><span className="font-mono text-sm text-muted-foreground">{latest.date}</span></p>
            <ul className="flex flex-wrap gap-x-6 gap-y-1 text-sm">{latest.headings.map((h) => <li key={h}>{h}</li>)}</ul>
          </div>
        </Section>
      )}

      <section aria-labelledby="end-title" className="border-t border-border bg-surface">
        <div className="container-page flex flex-col items-start gap-6 py-16 lg:flex-row lg:items-center lg:justify-between">
          <h2 id="end-title" className="type-display max-w-[24ch] text-3xl">Find the rule before you need it.</h2>
          <div className="flex flex-wrap gap-3">
            <Button asChild size="lg"><a href="#install">Install Averforge</a></Button>
            <Button asChild size="lg" variant="secondary"><Link href="/blueprint/">Browse the Blueprint</Link></Button>
          </div>
        </div>
      </section>
    </>
  );
}

