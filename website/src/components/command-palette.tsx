"use client";

import { createContext, useCallback, useContext, useEffect, useRef, useState, type ReactNode } from "react";
import { useRouter } from "next/navigation";
import dynamic from "next/dynamic";
import { Search } from "lucide-react";
import type { Entry } from "@/lib/search";
import { cn } from "@/lib/utils";

// Search across the skills, the Blueprint items and the docs (design.md 12.3). The index is a static JSON file,
// fetched on first open; scoring is in lib/search.ts.
const BASE = "/averforge";
// The dialog (cmdk + Radix Dialog) loads on first open, so it costs nothing on pages where nobody searches.
const SearchDialog = dynamic(() => import("@/components/search-dialog").then((m) => m.SearchDialog), { ssr: false });

const Ctx = createContext<(query?: string) => void>(() => {});
export const useSearchPalette = () => useContext(Ctx);

export function SearchProvider({ children }: { children: ReactNode }) {
  const [open, setOpen] = useState(false);
  const [query, setQuery] = useState("");
  const [entries, setEntries] = useState<Entry[] | null>(null);
  const [error, setError] = useState(false);
  const router = useRouter();
  const loading = useRef(false);
  const opener = useRef<HTMLElement | null>(null);
  const [everOpened, setEverOpened] = useState(false);

  const load = useCallback(() => {
    if (entries || loading.current) return;
    loading.current = true;
    setError(false);
    fetch(`${BASE}/search-index.json`)
      .then((r) => (r.ok ? r.json() : Promise.reject(r.status)))
      .then(setEntries)
      .catch(() => setError(true))
      .finally(() => { loading.current = false; });
  }, [entries]);

  const show = useCallback((q = "") => {
    opener.current = document.activeElement as HTMLElement | null;
    setQuery(q);
    setEverOpened(true);
    setOpen(true);
    load();
  }, [load]);

  useEffect(() => {
    function onKey(e: KeyboardEvent) {
      const t = e.target as HTMLElement;
      const typing = t.isContentEditable || /^(INPUT|TEXTAREA|SELECT)$/.test(t.tagName);
      if ((e.key === "k" && (e.metaKey || e.ctrlKey)) || (e.key === "/" && !typing && !e.metaKey && !e.ctrlKey)) {
        e.preventDefault();
        show();
      }
    }
    addEventListener("keydown", onKey);
    return () => removeEventListener("keydown", onKey);
  }, [show]);

  function go(href: string) {
    setOpen(false);
    router.push(href);
  }

  return (
    <Ctx.Provider value={show}>
      {children}
      {everOpened && (
        <SearchDialog open={open} onOpenChange={setOpen} query={query} setQuery={setQuery} entries={entries} error={error}
          retry={() => { setError(false); load(); }} go={go} opener={opener} />
      )}
    </Ctx.Provider>
  );
}

export function SearchButton({ className, compact = false }: { className?: string; compact?: boolean }) {
  const open = useSearchPalette();
  return (
    <button
      type="button"
      onClick={() => open()}
      aria-label="Search (press slash or Control K)"
      aria-keyshortcuts="Control+K Meta+K /"
      className={cn(
        "inline-flex h-10 items-center gap-2 rounded-md border border-border bg-surface px-3 text-sm text-muted-foreground transition-[border-color,color] duration-[var(--duration-quick)] ease-out hover:border-border-strong hover:text-foreground pointer-coarse:h-11",
        compact ? "w-10 justify-center px-0" : "w-full justify-between sm:w-52",
        className,
      )}
    >
      <span className="inline-flex items-center gap-2">
        <Search aria-hidden="true" strokeWidth={1.5} className="size-4" />
        {!compact && "Search"}
      </span>
      {!compact && <kbd className="rounded-xs border border-border px-1.5 font-mono text-xs">/</kbd>}
    </button>
  );
}

/** The hero's inline search: typing opens the palette with the text so far. */
export function HeroSearch({ placeholder, id = "hero-search" }: { placeholder: string; id?: string }) {
  const open = useSearchPalette();
  return (
    <form role="search" onSubmit={(e) => { e.preventDefault(); open(new FormData(e.currentTarget).get("q")?.toString() ?? ""); }} className="w-full max-w-[34rem]">
      <label htmlFor={id} className="sr-only">Search skills and Blueprint items</label>
      <div className="flex h-12 items-center gap-2 rounded-md border border-input bg-surface-elevated pl-3 pr-1.5 focus-within:outline-2 focus-within:outline-offset-2 focus-within:outline-ring">
        <Search aria-hidden="true" strokeWidth={1.5} className="size-5 shrink-0 text-muted-foreground" />
        <input
          id={id}
          name="q"
          type="search"
          autoComplete="off"
          placeholder={placeholder}
          onChange={(e) => { if (e.target.value.length >= 2) { const v = e.target.value; e.target.value = ""; open(v); } }}
          className="h-full min-w-0 flex-1 bg-transparent text-base text-foreground placeholder:text-muted-foreground focus-visible:outline-none"
        />
        <kbd className="hidden rounded-xs border border-border px-1.5 font-mono text-xs text-muted-foreground sm:inline">/</kbd>
      </div>
    </form>
  );
}
