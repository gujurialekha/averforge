"use client";

import { useEffect, useMemo, useState } from "react";
import { ChevronDown, SlidersHorizontal, X } from "lucide-react";
import { Button } from "@/components/ui/button";
import { Checkbox } from "@/components/ui/checkbox";
import { Input } from "@/components/ui/input";
import { Sheet, SheetContent, SheetDescription, SheetFooter, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { ItemRow, SkillRow } from "@/components/rows";
import type { ItemRowData, SkillRowData } from "@/lib/rows";
import { cn } from "@/lib/utils";

// The directory (design.md 15.2): search plus facets over the skills and the Blueprint items. State lives in the
// URL query (?area=API&phase=P2&q=idempotency) so a filtered view can be pasted into a ticket.
type Facet = "type" | "skill" | "area" | "phase" | "tier" | "tag" | "risk";
type State = Record<Facet, string[]> & { q: string; sort: string };
export type Option = { value: string; label: string };
export type Facets = Record<Exclude<Facet, "type">, Option[]>;

const ITEM_ONLY: Facet[] = ["phase", "tier", "tag", "skill"];
const LONG = 8; // facets with more options than this fold away
const FACETS: Facet[] = ["type", "skill", "area", "phase", "tier", "tag", "risk"];
const LEGEND: Record<Facet, string> = {
  type: "Type", skill: "Skill", area: "Area", phase: "Phase", tier: "Tier", tag: "Requirement", risk: "Review tier (skills)",
};
const empty = (): State => ({ type: [], skill: [], area: [], phase: [], tier: [], tag: [], risk: [], q: "", sort: "lifecycle" });

function fromUrl(search: string): State {
  const p = new URLSearchParams(search);
  const s = empty();
  for (const f of FACETS) s[f] = p.getAll(f).flatMap((v) => v.split(",")).filter(Boolean);
  s.q = p.get("q") ?? "";
  s.sort = p.get("sort") ?? "lifecycle";
  return s;
}

function toUrl(s: State) {
  const p = new URLSearchParams();
  for (const f of FACETS) if (s[f].length) p.set(f, s[f].join(","));
  if (s.q) p.set("q", s.q);
  if (s.sort !== "lifecycle") p.set("sort", s.sort);
  const q = p.toString();
  return q ? `?${q}` : location.pathname;
}

const words = (q: string) => q.toLowerCase().split(/\s+/).filter(Boolean);
const hit = (text: string, w: string[]) => w.every((x) => text.includes(x));

function matchItem(i: ItemRowData, s: State, skip?: Facet) {
  const ok = (f: Facet, v: string) => skip === f || !s[f].length || s[f].includes(v);
  return ok("skill", i.skill) && ok("area", i.area) && ok("phase", i.phase) && ok("tier", i.tier) && ok("tag", i.tagLabel)
    && (skip === "risk" || !s.risk.length) && hit(`${i.id} ${i.statement} ${i.skill}`.toLowerCase(), words(s.q));
}

function matchSkill(k: SkillRowData, s: State, skip?: Facet) {
  const ok = (f: Facet, v: string[]) => skip === f || !s[f].length || v.some((x) => s[f].includes(x));
  return ok("skill", [k.slug]) && ok("area", k.areas.map((a) => a.code)) && ok("risk", [k.riskTier])
    && (skip === "phase" || !s.phase.length) && (skip === "tier" || !s.tier.length) && (skip === "tag" || !s.tag.length)
    && hit(`${k.slug} ${k.summary}`.toLowerCase(), words(s.q));
}

export function Directory({ skills, items, facets, defaultType }: {
  skills: SkillRowData[]; items: ItemRowData[]; facets: Facets; defaultType: "skill" | "item";
}) {
  const [folds, setFolds] = useState<Partial<Record<Facet, boolean>>>({});
  const [s, setS] = useState<State>(empty);
  const [sheet, setSheet] = useState(false);

  useEffect(() => {
    const read = () => setS(fromUrl(location.search));
    read();
    addEventListener("popstate", read);
    return () => removeEventListener("popstate", read);
  }, []);

  function update(next: State) {
    setS(next);
    history.replaceState(null, "", toUrl(next));
  }
  const toggle = (f: Facet, v: string) => update({ ...s, [f]: s[f].includes(v) ? s[f].filter((x) => x !== v) : [...s[f], v] });

  const types = s.type.length ? s.type : [defaultType];
  const run = (st: State, skip?: Facet) => {
    const t = st.type.length ? st.type : [defaultType];
    return {
      skills: t.includes("skill") ? skills.filter((k) => matchSkill(k, st, skip)) : [],
      items: t.includes("item") ? items.filter((i) => matchItem(i, st, skip)) : [],
    };
  };
  const result = useMemo(() => {
    const r = run(s);
    const order = (i: ItemRowData) => (s.sort === "id" ? i.id : s.sort === "area" ? `${i.area} ${i.id}` : `${i.phase} ${i.id}`);
    r.items = [...r.items].sort((a, b) => order(a).localeCompare(order(b), "en", { numeric: true }));
    return r;
  }, [s, skills, items, defaultType]);
  const total = result.skills.length + result.items.length;

  const active = FACETS.flatMap((f) => s[f].map((v) => ({ f, v })));
  const label = (f: Facet, v: string) =>
    f === "type" ? (v === "skill" ? "Skills" : "Blueprint items") : facets[f as Exclude<Facet, "type">].find((o) => o.value === v)?.label ?? v;

  // When nothing matches, name the one filter whose removal brings back the most results.
  const hint = useMemo(() => {
    if (total) return null;
    let best: { f: Facet; v: string; n: number } | null = null;
    for (const a of active) {
      const st = { ...s, [a.f]: s[a.f].filter((x) => x !== a.v) };
      const r = run(st);
      const n = r.skills.length + r.items.length;
      if (n && (!best || n > best.n)) best = { ...a, n };
    }
    return best;
  }, [total, s]);

  const count = (f: Facet, v: string) => {
    const r = run({ ...s, [f]: [v] }, undefined);
    return f === "type" ? (v === "skill" ? r.skills.length : r.items.length) : r.skills.length + r.items.length;
  };

  const groups: { f: Facet; options: Option[] }[] = [
    { f: "type", options: [{ value: "skill", label: "Skills" }, { value: "item", label: "Blueprint items" }] },
    // Phase, tier, requirement and skill describe Blueprint items, so they show only while items are listed; the review
    // tier describes skills. With skills alone, only Area and Review tier remain.
    ...(["phase", "tier", "tag", "skill", "area", "risk"] as const)
      .filter((f) => (ITEM_ONLY.includes(f) ? types.includes("item") : f === "risk" ? types.includes("skill") : true))
      .map((f) => ({ f, options: facets[f] })),
  ];

  const filters = (
    <div className="space-y-6">
      <p className="text-xs text-muted-foreground">Each number is how many results that choice gives.</p>
      {groups.map(({ f, options }) => {
        const fieldset = (
          <fieldset className="space-y-1">
            <legend className={options.length > LONG ? "sr-only" : "overline mb-2"}>{LEGEND[f]}</legend>
            {options.map((o) => {
              const id = `f-${f}-${o.value}`;
              const checked = f === "type" ? types.includes(o.value) && (s.type.length > 0 || o.value === defaultType) : s[f].includes(o.value);
              return (
                <div key={o.value} className="flex min-h-8 items-center gap-2.5 pointer-coarse:min-h-11">
                  <Checkbox id={id} checked={checked} onCheckedChange={() => {
                    if (f === "type") {
                      const cur = s.type.length ? s.type : [defaultType];
                      const next = cur.includes(o.value) ? cur.filter((x) => x !== o.value) : [...cur, o.value];
                      update({ ...s, type: next.length === 1 && next[0] === defaultType ? [] : next });
                    } else toggle(f, o.value);
                  }} />
                  <label htmlFor={id} className="flex flex-1 cursor-pointer items-baseline justify-between gap-2 text-sm">
                    <span>{o.label}</span>
                    <span className="text-xs tabular-nums text-muted-foreground">{count(f, o.value)}</span>
                  </label>
                </div>
              );
            })}
          </fieldset>
        );
        // Long lists (skills, areas) fold away so the rail stays short; they open when one of their values is on.
        return options.length > LONG ? (
          <details key={f} className="group" open={folds[f] ?? s[f].length > 0} onToggle={(e) => { const open = e.currentTarget.open; setFolds((x) => ({ ...x, [f]: open })); }}>
            <summary className="overline flex min-h-6 cursor-pointer items-center justify-between">
              {LEGEND[f]}
              <span className="flex items-center gap-1.5 tabular-nums">
                {s[f].length ? `${s[f].length} on` : options.length}
                <ChevronDown aria-hidden="true" className="size-4 transition-transform group-open:rotate-180 motion-reduce:transition-none" />
              </span>
            </summary>
            <div className="pt-2">{fieldset}</div>
          </details>
        ) : <div key={f}>{fieldset}</div>;
      })}
      <details className="text-sm">
        <summary className="min-h-6 cursor-pointer py-0.5 text-muted-foreground hover:text-foreground">Why no language or framework filter?</summary>
        <p className="mt-2 text-muted-foreground">
          The skills are stack-agnostic: nothing in them is tagged by language, framework or platform, and every skill
          states the same agent compatibility. A filter appears here only when the data behind it exists.
        </p>
      </details>
    </div>
  );

  return (
    <div className="grid gap-8 lg:grid-cols-[var(--sidebar-width)_1fr] lg:gap-10">
      <aside aria-label="Filters" className="hidden lg:block">
        {/* Scrolls with the page: a sticky rail taller than the window cut its own list off. */}
        <div className="pr-2 pb-6">{filters}</div>
      </aside>
      <div className="min-w-0">
        <div className="flex flex-col gap-3 sm:flex-row sm:items-end">
          <div className="flex-1 space-y-1.5">
            <label htmlFor="directory-q" className="text-sm font-medium">Search</label>
            <Input id="directory-q" type="search" value={s.q} placeholder="ID, word or skill, for example idempotency"
              onChange={(e) => update({ ...s, q: e.target.value })} />
          </div>
          <div className="space-y-1.5">
            <label htmlFor="directory-sort" className="text-sm font-medium">Sort</label>
            <select id="directory-sort" value={s.sort} onChange={(e) => update({ ...s, sort: e.target.value })}
              className="block h-10 rounded-md border border-input bg-surface-elevated px-3 text-sm pointer-coarse:h-11">
              <option value="lifecycle">Lifecycle (phase, then ID)</option>
              <option value="id">ID</option>
              <option value="area">Area</option>
            </select>
          </div>
          <Sheet open={sheet} onOpenChange={setSheet}>
            <SheetTrigger asChild>
              <Button variant="secondary" className="lg:hidden">
                <SlidersHorizontal aria-hidden="true" strokeWidth={1.5} /> Filters{active.length ? ` (${active.length})` : ""}
              </Button>
            </SheetTrigger>
            <SheetContent side="bottom" className="max-h-[85dvh] gap-0 rounded-t-lg p-0">
              <SheetTitle className="overline flex h-14 items-center border-b border-border px-5">Filters</SheetTitle>
              <SheetDescription className="sr-only">Narrow the results; they update as you choose.</SheetDescription>
              <div className="overflow-y-auto px-5 py-5">{filters}</div>
              <SheetFooter className="border-t border-border p-4">
                <Button onClick={() => setSheet(false)}>Show {total} results</Button>
              </SheetFooter>
            </SheetContent>
          </Sheet>
        </div>

        <div className="mt-4 flex min-h-10 flex-wrap items-center gap-2 text-sm">
          <p role="status" aria-live="polite" className="font-medium tabular-nums">{total} {total === 1 ? "result" : "results"}</p>
          {active.map(({ f, v }) => (
            <button key={`${f}-${v}`} type="button" onClick={() => toggle(f, v)}
              className="inline-flex min-h-8 items-center gap-1 rounded-xs border border-border-strong px-2 text-xs hover:border-primary"
              aria-label={`Remove filter ${LEGEND[f]}: ${label(f, v)}`}>
              {LEGEND[f]}: {label(f, v)} <X aria-hidden="true" className="size-3.5" />
            </button>
          ))}
          {(active.length > 0 || s.q) && (
            <button type="button" className="link min-h-8 text-sm" onClick={() => update({ ...empty(), sort: s.sort })}>Clear all</button>
          )}
        </div>

        {total === 0 ? (
          <div className="mt-6 rounded-lg border border-border p-6">
            <p className="font-medium">Nothing matches {s.q ? <>&lsquo;{s.q}&rsquo; with </> : null}these filters.</p>
            <p className="mt-1 text-sm text-muted-foreground">
              {hint ? <>Removing <button type="button" className="link" onClick={() => toggle(hint.f, hint.v)}>{LEGEND[hint.f]}: {label(hint.f, hint.v)}</button> shows {hint.n} {hint.n === 1 ? "result" : "results"}.</>
                : "Try fewer words, or search by ID (API-04) or area (SEC)."}
            </p>
            <Button variant="secondary" className="mt-4" onClick={() => update({ ...empty(), sort: s.sort })}>Clear all filters</Button>
          </div>
        ) : (
          <div className="mt-2 space-y-10">
            {result.skills.length > 0 && (
              <section aria-label="Skills">
                {types.length > 1 && <h2 className="overline mb-2">Skills · {result.skills.length}</h2>}
                <ul className="border-b border-border">{result.skills.map((k) => <SkillRow key={k.slug} skill={k} />)}</ul>
              </section>
            )}
            {result.items.length > 0 && (
              <section aria-label="Blueprint items">
                {types.length > 1 && <h2 className="overline mb-2">Blueprint items · {result.items.length}</h2>}
                <ul className={cn("border-b border-border")}>{result.items.map((i) => <ItemRow key={i.id} item={i} />)}</ul>
              </section>
            )}
            {result.items.length > 40 && <p><a className="link text-sm" href="#content">Back to top</a></p>}
          </div>
        )}
      </div>
    </div>
  );
}
