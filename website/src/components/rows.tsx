import Link from "next/link";
import { ChevronRight } from "lucide-react";
import { Hallmark, ReviewTierHallmark } from "@/components/hallmark";
import type { ItemRowData, SkillRowData } from "@/lib/rows";
import { cn } from "@/lib/utils";

// Ruled index rows (design.md 12.6): a table of contents, not a card grid. The whole row is one link.
export function SkillRow({ skill: s }: { skill: SkillRowData }) {
  const coordinator = s.slug === "averforge";
  return (
    <li className={cn("group relative border-t border-border transition-[background-color] duration-[var(--duration-quick)] ease-out hover:bg-surface", coordinator && "before:absolute before:inset-y-0 before:left-0 before:w-[3px] before:bg-primary")}>
      <div className="grid min-h-16 gap-x-6 gap-y-2 px-3 py-4 sm:grid-cols-[1fr_auto] sm:items-center">
        <div className="min-w-0 space-y-1">
          <h3 className="text-base font-semibold">
            <Link href={`/skills/${s.slug}/`} className="after:absolute after:inset-0 focus-visible:underline focus-visible:outline-none focus-visible:after:outline-2 focus-visible:after:outline-offset-[-2px] focus-visible:after:outline-ring">
              {s.slug}
            </Link>
          </h3>
          <p className="line-clamp-2 max-w-[44rem] text-muted-foreground">
            {coordinator ? `Coordinator. Uses all ten skills. ${s.summary}` : s.summary}
          </p>
          {s.areas.length > 0 && (
            <p className="flex flex-wrap gap-1.5 pt-1" aria-label="Blueprint areas">
              {s.areas.slice(0, 5).map((a) => <Hallmark key={a.code} label={a.name}>{a.code}</Hallmark>)}
              {s.areas.length > 5 && <Hallmark label={`${s.areas.length - 5} more areas`}>+{s.areas.length - 5}</Hallmark>}
            </p>
          )}
        </div>
        <div className="flex items-center gap-3 text-sm sm:justify-end">
          <ReviewTierHallmark tier={s.riskTier} />
          <span className="min-w-28 text-muted-foreground tabular-nums sm:text-right">{s.countLabel}</span>
          <ChevronRight aria-hidden="true" strokeWidth={1.5} className="hidden size-5 text-muted-foreground transition-[color] group-hover:text-primary sm:block" />
        </div>
      </div>
    </li>
  );
}

export function ItemRow({ item: i, showSkill = true }: { item: ItemRowData; showSkill?: boolean }) {
  return (
    <li className="group relative border-t border-border transition-[background-color] duration-[var(--duration-quick)] ease-out hover:bg-surface">
      <div className="grid min-h-[var(--row-height)] gap-x-4 gap-y-1.5 px-3 py-3 sm:grid-cols-[5.5rem_1fr_auto] sm:items-start">
        <span aria-hidden="true" className="justify-self-start"><Hallmark>{i.id}</Hallmark></span>
        <div className="min-w-0">
          <Link href={`/blueprint/${i.id}/`} className="after:absolute after:inset-0 focus-visible:underline focus-visible:outline-none focus-visible:after:outline-2 focus-visible:after:outline-offset-[-2px] focus-visible:after:outline-ring">
            <span className="sr-only">{i.id}: </span>{i.statement}
          </Link>
          {showSkill && <p className="mt-0.5 text-xs text-muted-foreground">{i.skill}</p>}
        </div>
        {/* Quiet text for the common case (Mandatory, MVP); a stamp only for the exceptions. */}
        <p className="flex flex-wrap items-center gap-1.5 text-sm text-muted-foreground sm:w-64 sm:justify-end">
          {[
            i.tagLabel === "Mandatory" ? <span key="tag">Mandatory</span> : <Hallmark key="tag" label={`Requirement: ${i.tagLabel} (${i.tag})`}>{i.tagLabel}</Hallmark>,
            i.tier === "ENT" ? <Hallmark key="tier" label="Tier: Enterprise">ENT</Hallmark> : <span key="tier">MVP</span>,
            <span key="phase" className="min-w-6 font-mono text-xs tabular-nums" title={`Phase ${i.phase}: ${i.phaseName}`}>{i.phase}<span className="sr-only"> ({i.phaseName})</span></span>,
          ].flatMap((el, n) => (n ? [<span key={`dot${n}`} aria-hidden="true">·</span>, el] : [el]))}
        </p>
      </div>
    </li>
  );
}
