"use client";

import type { MutableRefObject } from "react";
import { Command, CommandEmpty, CommandGroup, CommandInput, CommandItem, CommandList } from "@/components/ui/command";
import { Dialog, DialogContent, DialogDescription, DialogTitle } from "@/components/ui/dialog";
import { search, type Entry } from "@/lib/search";

const TYPES: Entry["type"][] = ["Skill", "Item", "Doc"];
const LIMIT = 12;

export function SearchDialog({ open, onOpenChange, query, setQuery, entries, error, retry, go, opener }: {
  open: boolean; onOpenChange: (open: boolean) => void; query: string; setQuery: (q: string) => void;
  entries: Entry[] | null; error: boolean; retry: () => void; go: (href: string) => void;
  opener: MutableRefObject<HTMLElement | null>;
}) {
  const results = entries ? search(entries, query) : [];
  return (
      <Dialog open={open} onOpenChange={onOpenChange}>
        <DialogContent showCloseButton={false} onCloseAutoFocus={(e) => { e.preventDefault(); opener.current?.focus(); }} className="top-[12vh] translate-y-0 gap-0 overflow-hidden p-0 sm:max-w-[40rem]">
          <DialogTitle className="sr-only">Search Averforge</DialogTitle>
          <DialogDescription className="sr-only">Search skills, Blueprint items and documentation. Use the arrow keys to move and Enter to open.</DialogDescription>
          <Command shouldFilter={false} label="Search Averforge" className="bg-transparent">
            <CommandInput value={query} onValueChange={setQuery} placeholder="Search skills, items (API-04) and docs" />
            <CommandList className="p-2">
              {error && (
                <p role="alert" className="px-3 py-6 text-sm">
                  The search index didn&apos;t load. Check your connection, then{" "}
                  <button type="button" className="link" onClick={retry}>try again</button>.
                </p>
              )}
              {!error && !entries && open && (
                <div aria-hidden="true" className="space-y-2 p-2">
                  {[0, 1, 2].map((i) => <div key={i} className="h-8 rounded-xs bg-surface" />)}
                </div>
              )}
              {entries && !query.trim() && (
                <p className="px-3 py-6 text-sm text-muted-foreground">
                  Type an ID such as <kbd className="font-mono text-foreground">API-04</kbd>, a skill name or a topic.
                </p>
              )}
              {entries && query.trim() && (
                <CommandEmpty className="px-3 py-6 text-sm">
                  No skills, items or docs match &lsquo;{query.trim()}&rsquo;. Try fewer words, or an area code such as SEC.
                </CommandEmpty>
              )}
              {TYPES.map((type) => {
                const rows = results.filter((r) => r.type === type).slice(0, LIMIT);
                return rows.length ? (
                  <CommandGroup key={type} heading={type === "Item" ? "Blueprint items" : `${type}s`} className="[&_[cmdk-group-heading]]:overline [&_[cmdk-group-heading]]:px-3">
                    {rows.map((r) => (
                      <CommandItem key={r.href} value={r.href} onSelect={() => go(r.href)} className="flex min-h-11 cursor-pointer items-center gap-3 rounded-md px-3 data-[selected=true]:bg-surface">
                        {r.id && <span className="w-20 shrink-0 font-mono text-xs font-medium">{r.id}</span>}
                        <span className="min-w-0 flex-1 truncate text-sm">{r.title}</span>
                        {r.meta && <span className="hidden shrink-0 text-xs text-muted-foreground sm:inline">{r.meta}</span>}
                      </CommandItem>
                    ))}
                  </CommandGroup>
                ) : null;
              })}
            </CommandList>
          </Command>
          <p className="border-t border-border px-4 py-2 text-xs text-muted-foreground">
            <kbd className="font-mono">Enter</kbd> to open, <kbd className="font-mono">Esc</kbd> to close
          </p>
        </DialogContent>
      </Dialog>
  );
}
