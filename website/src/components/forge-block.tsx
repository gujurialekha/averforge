"use client";

import Link from "next/link";
import { Fragment, useEffect, useState } from "react";
import { ChevronDown } from "lucide-react";
import { DropdownMenu, DropdownMenuContent, DropdownMenuRadioGroup, DropdownMenuRadioItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { CopyButton } from "@/components/copy-button";
import type { AgentIcon, InstallPanel } from "@/lib/content";
import { cn } from "@/lib/utils";

// The install terminal (design.md 12.11): dark in both themes, one tab per install panel in scripts/agents.json.
// The chosen agent is remembered, and every forge block on the site follows it.
const KEY = "install-panel";
const EVENT = "averforge:install-panel";
const PINNED = 3; // agents shown as tabs; the rest sit in the "More" menu, so the strip fits a 320 px screen
const STATUS: Record<string, string> = { verified: "Tested live", docs: "Built from its docs", unverified: "Paths unconfirmed" };

/** Backtick spans with a space in them are commands to run; the rest are names (paths, settings) or, starting with
 * "-", options to add to a command ("add `-a <tool>`"). */
export const commandsOf = (install: string) =>
  [...install.matchAll(/`([^`]+)`/g)].map((m) => m[1]).filter((c) => c.includes(" ") && !c.startsWith("-"));

/** The generic "any SKILL.md tool" entry leads its panel; the named agents follow. */
const ordered = (p: InstallPanel) => [...p.agents].sort((a, b) => Number(b.name.startsWith("Any")) - Number(a.name.startsWith("Any")));

/** True when the instruction says more than its commands (a setting to change, a menu to open). */
const hasProse = (install: string) => install.replace(/`[^`]+ [^`]*`/g, "").replace(/\bthen\b|[,.\s]/g, "") !== "";

/** An agent's one-colour mark (public/agent-icons), drawn in the text colour. Decorative: the name always sits next to it. */
function AgentMark({ icon, className }: { icon: AgentIcon | null; className?: string }) {
  if (!icon) return null;
  return (
    <svg aria-hidden="true" focusable="false" viewBox={icon.viewBox} fill="currentColor" fillRule={icon.fillRule} className={cn("size-4 shrink-0", className)}>
      {icon.paths.map((d, i) => <path key={i} d={d} />)}
    </svg>
  );
}

/** Marks shown on a tab: its named agents', none for the catch-all "Other agents" panel. */
const marks = (p: InstallPanel, className?: string) =>
  p.id === "panel-skillmd" ? null : p.agents.map((a) => <AgentMark key={a.id} icon={a.icon} className={className} />);

export function tabLabel(p: InstallPanel) {
  if (p.id === "panel-skillmd") return "Other agents";
  return p.agents.map((a) => a.name).join(" / ");
}

function Instruction({ text }: { text: string }) {
  return (
    <>
      {text.split(/(`[^`]+`)/g).map((part, i) =>
        part.startsWith("`") ? <code key={i} className="text-terminal-foreground">{part.slice(1, -1)}</code> : <Fragment key={i}>{part}</Fragment>,
      )}
    </>
  );
}

export function ForgeBlock({ panels, compact = false, className }: { panels: InstallPanel[]; compact?: boolean; className?: string }) {
  const [value, setValue] = useState(panels[0].id);

  useEffect(() => {
    const saved = localStorage.getItem(KEY);
    if (saved && panels.some((p) => p.id === saved)) setValue(saved);
    const follow = (e: Event) => setValue((e as CustomEvent<string>).detail);
    addEventListener(EVENT, follow);
    return () => removeEventListener(EVENT, follow);
  }, [panels]);

  function choose(id: string) {
    setValue(id);
    localStorage.setItem(KEY, id);
    dispatchEvent(new CustomEvent(EVENT, { detail: id }));
  }

  const tabs = panels.slice(0, PINNED);
  const more = compact ? [] : panels.slice(PINNED);
  const shown = compact ? tabs : panels;
  const current = shown.some((p) => p.id === value) ? value : shown[0].id;
  const picked = more.find((p) => p.id === current);

  return (
    <div data-terminal className={cn("min-w-0 overflow-hidden rounded-lg border border-t-2 border-terminal-rule border-t-terminal-accent bg-terminal text-terminal-foreground", className)}>
      <Tabs value={current} onValueChange={choose} activationMode="manual">
        <div className="flex items-end border-b border-terminal-rule">
          <TabsList aria-label="Choose your coding agent" className="min-w-0 flex-1 border-0 px-1 sm:px-2">
            {tabs.map((p) => (
              <TabsTrigger key={p.id} value={p.id} className="mb-0 max-sm:px-2 text-terminal-muted hover:text-terminal-foreground data-[state=active]:border-terminal-accent data-[state=active]:text-terminal-foreground">
                {marks(p, "max-sm:hidden")}
                {tabLabel(p)}
              </TabsTrigger>
            ))}
          </TabsList>
          {more.length > 0 && (
            <DropdownMenu>
              <DropdownMenuTrigger aria-label={picked ? `${tabLabel(picked)}, more agents` : "More agents"}
                className={cn("inline-flex h-10 shrink-0 items-center gap-1 border-b-2 border-transparent px-2 sm:mr-2 sm:px-3 text-sm font-medium whitespace-nowrap text-terminal-muted hover:text-terminal-foreground focus-visible:-outline-offset-2 pointer-coarse:h-11",
                  picked && "border-terminal-accent text-terminal-foreground")}>
                {picked && marks(picked)}
                <span className="max-sm:hidden">{picked ? tabLabel(picked) : "More"}</span>
                <ChevronDown aria-hidden="true" className="size-4" />
              </DropdownMenuTrigger>
              <DropdownMenuContent align="end" className="min-w-48">
                <DropdownMenuRadioGroup value={current} onValueChange={choose}>
                  {more.map((p) => <DropdownMenuRadioItem key={p.id} value={p.id} className="gap-2">{marks(p)}{tabLabel(p)}</DropdownMenuRadioItem>)}
                </DropdownMenuRadioGroup>
              </DropdownMenuContent>
            </DropdownMenu>
          )}
        </div>
        {shown.map((p) => (
          <TabsContent key={p.id} value={p.id} className="space-y-4 p-4 sm:p-5"
            {...(more.includes(p) && { "aria-labelledby": undefined, "aria-label": `Install for ${tabLabel(p)}` })}>
            {ordered(p).slice(0, compact ? 1 : undefined).map((a) => {
              const cmds = commandsOf(a.install);
              return (
                <div key={a.id} className={cn("space-y-3", p.agents.length > 1 && !compact && "border-t border-terminal-rule pt-4 first:border-0 first:pt-0")}>
                  {p.agents.length > 1 && !compact && <h3 className="flex items-center gap-2 text-sm font-semibold"><AgentMark icon={a.icon} />{a.name}</h3>}
                  {cmds.length > 0 && (
                    <ul className="space-y-1" aria-label={`Commands for ${a.name}`}>
                      {cmds.map((c) => (
                        <li key={c} className="flex items-start justify-between gap-2">
                          <code className="min-w-0 py-1.5 pl-4 -indent-4 font-mono text-sm whitespace-pre-wrap wrap-anywhere before:mr-2 before:text-terminal-muted before:content-['$'] before:select-none">{c}</code>
                          <CopyButton text={c} tone="terminal" />
                        </li>
                      ))}
                    </ul>
                  )}
                  {(cmds.length === 0 || hasProse(a.install)) && <p className="text-sm text-terminal-muted"><span className="text-terminal-foreground">Steps: </span><Instruction text={a.install} />.</p>}
                  {!compact && (
                    <dl className="grid gap-x-4 gap-y-1 text-sm sm:grid-cols-[auto_1fr]">
                      <dt className="text-terminal-muted">Safety hook included:</dt>
                      <dd><Instruction text={a.hook} /></dd>
                      <dt className="text-terminal-muted">Skills folder:</dt>
                      <dd><code>{a.skills[0]}</code></dd>
                      <dt className="text-terminal-muted">Support:</dt>
                      <dd>{STATUS[a.status] ?? a.status}</dd>
                    </dl>
                  )}
                </div>
              );
            })}
          </TabsContent>
        ))}
      </Tabs>
      {compact && panels.length > 3 && (
        <p className="border-t border-terminal-rule px-5 py-3 text-sm text-terminal-muted">
          Also {panels.slice(3, -1).map(tabLabel).join(", ")} and any tool that reads SKILL.md:{" "}
          <Link href="/docs/" className="text-terminal-foreground underline underline-offset-4 hover:text-terminal-focus">all install options</Link>.
        </p>
      )}
    </div>
  );
}
