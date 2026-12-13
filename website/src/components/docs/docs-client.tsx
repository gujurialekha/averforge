"use client";

import { useEffect, useState, type ReactNode } from "react";
import { BookOpen, Check, ChevronDown, Copy } from "lucide-react";
import { Button } from "@/components/ui/button";
import { DropdownMenu, DropdownMenuContent, DropdownMenuItem, DropdownMenuTrigger } from "@/components/ui/dropdown-menu";
import { Sheet, SheetContent, SheetDescription, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import type { TocEntry } from "@/lib/docs";
import { cn } from "@/lib/utils";

/** Below 64rem the docs nav moves into a sheet. */
export function DocsMenu({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  return (
    <Sheet open={open} onOpenChange={setOpen}>
      <SheetTrigger asChild>
        <Button variant="secondary" className="lg:hidden"><BookOpen aria-hidden="true" strokeWidth={1.5} /> Docs menu</Button>
      </SheetTrigger>
      <SheetContent side="left" className="w-[min(20rem,85vw)] gap-0 p-0">
        <SheetTitle className="overline flex h-14 items-center border-b border-border px-5">Docs</SheetTitle>
        <SheetDescription className="sr-only">Documentation pages</SheetDescription>
        <div className="overflow-y-auto p-3" onClick={(e) => { if ((e.target as HTMLElement).closest("a")) setOpen(false); }}>{children}</div>
      </SheetContent>
    </Sheet>
  );
}

/** "On this page": the section in view is tracked with IntersectionObserver (design.md 12.21). */
export function Toc({ entries }: { entries: TocEntry[] }) {
  const [active, setActive] = useState(entries[0]?.id);
  useEffect(() => {
    const seen = new Map<string, boolean>();
    const io = new IntersectionObserver((list) => {
      for (const e of list) seen.set(e.target.id, e.isIntersecting);
      const first = entries.find((t) => seen.get(t.id));
      if (first) setActive(first.id);
    }, { rootMargin: "-56px 0px -60% 0px" });
    for (const t of entries) {
      const el = document.getElementById(t.id);
      if (el) io.observe(el);
    }
    return () => io.disconnect();
  }, [entries]);
  if (!entries.length) return null;
  return (
    <nav aria-label="On this page" className="text-sm">
      <p className="overline mb-2 px-3">On this page</p>
      <ul>
        {entries.map((t) => (
          <li key={t.id}>
            <a href={`#${t.id}`} aria-current={active === t.id ? "location" : undefined}
              className={cn("block border-l-2 border-transparent py-1 pr-2 text-muted-foreground hover:text-foreground", t.depth === 3 ? "pl-6" : "pl-3",
                active === t.id && "border-primary text-foreground")}>
              {t.text}
            </a>
          </li>
        ))}
      </ul>
    </nav>
  );
}

/** Copies the page as Markdown (fetched from the same-origin /md/ copy), or opens it (design.md 15.5). */
export function CopyPage({ md, source }: { md: string; source: string }) {
  const [state, setState] = useState<"idle" | "copied" | "failed">("idle");
  async function copy() {
    try {
      const r = await fetch(md);
      if (!r.ok) throw new Error(String(r.status));
      await navigator.clipboard.writeText(await r.text());
      setState("copied");
    } catch {
      setState("failed");
    }
    setTimeout(() => setState("idle"), 2500);
  }
  return (
    <div className="flex items-center gap-2">
      <div className="inline-flex">
        <Button variant="secondary" size="sm" className="rounded-r-none" onClick={copy}>
          {state === "copied" ? <Check aria-hidden="true" strokeWidth={1.5} /> : <Copy aria-hidden="true" strokeWidth={1.5} />}
          {state === "copied" ? "Copied" : "Copy page"}
        </Button>
        <DropdownMenu>
          <DropdownMenuTrigger asChild>
            <Button variant="secondary" size="sm" className="rounded-l-none border-l-0 px-2" aria-label="More page options">
              <ChevronDown aria-hidden="true" strokeWidth={1.5} />
            </Button>
          </DropdownMenuTrigger>
          <DropdownMenuContent align="end">
            <DropdownMenuItem asChild><a href={md}>Open as Markdown</a></DropdownMenuItem>
            <DropdownMenuItem asChild><a href={source} rel="noopener noreferrer">View source on GitHub</a></DropdownMenuItem>
          </DropdownMenuContent>
        </DropdownMenu>
      </div>
      <span role="status" aria-live="polite" className={state === "failed" ? "text-xs text-muted-foreground" : "sr-only"}>
        {state === "copied" ? "Page copied as Markdown." : state === "failed" ? "Couldn't copy. Use Open as Markdown and copy from there." : ""}
      </span>
    </div>
  );
}
