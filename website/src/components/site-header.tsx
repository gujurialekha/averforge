"use client";

import Link from "next/link";
import { usePathname } from "next/navigation";
import { useState } from "react";
import { Menu } from "lucide-react";
import { Sheet, SheetContent, SheetDescription, SheetTitle, SheetTrigger } from "@/components/ui/sheet";
import { Button } from "@/components/ui/button";
import { SearchButton } from "@/components/command-palette";
import { ThemeToggle } from "@/components/theme-toggle";
import { cn } from "@/lib/utils";

const NAV = [
  { href: "/skills/", label: "Skills" },
  { href: "/blueprint/", label: "Blueprint" },
  { href: "/collections/", label: "Collections" },
  { href: "/docs/", label: "Docs" },
];

export function Logo({ className }: { className?: string }) {
  // skills/averforge/assets/logo.svg, inlined so it needs no request; the tile and marks are brand constants.
  return (
    <svg viewBox="0 0 256 256" aria-hidden="true" className={cn("size-7 shrink-0", className)}>
      <rect width="256" height="256" rx="56" fill="var(--brand-tile)" />
      <rect x="3" y="3" width="250" height="250" rx="53" fill="none" stroke="var(--terminal-ink)" strokeOpacity=".12" strokeWidth="6" />
      <g transform="translate(-6 8)">
        <path d="M58 134 L106 182 L182 92" fill="none" stroke="var(--brand-orange)" strokeWidth="30" strokeLinecap="square" strokeLinejoin="miter" />
        <rect x="-44" y="-20" width="88" height="40" rx="6" fill="var(--brand-amber)" transform="translate(186 80) rotate(39.8)" />
      </g>
    </svg>
  );
}

function GitHubIcon() {
  return (
    <svg viewBox="0 0 16 16" aria-hidden="true" className="size-5" fill="currentColor">
      <path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27s1.36.09 2 .27c1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.01 8.01 0 0016 8c0-4.42-3.58-8-8-8z" />
    </svg>
  );
}

export function SiteHeader({ repo }: { repo: string }) {
  const path = usePathname() ?? "/";
  const [open, setOpen] = useState(false);
  const current = (href: string) => path.startsWith(href);

  return (
    <header className="sticky top-0 z-[var(--z-header)] border-b border-border bg-background">
      <div className="container-wide flex h-[var(--header-height)] items-center gap-2">
        <Link href="/" className="-ml-1 inline-flex min-h-10 items-center gap-2.5 rounded-md px-1 font-semibold" aria-label="Averforge home">
          <Logo />
          <span className="type-display text-lg max-[22.5rem]:sr-only">Averforge</span>
        </Link>
        <nav aria-label="Main" className="ml-4 hidden h-full lg:block">
          <ul className="flex h-full items-stretch gap-1">
            {NAV.map((n) => (
              <li key={n.href} className="flex">
                <Link
                  href={n.href}
                  aria-current={current(n.href) ? "page" : undefined}
                  className={cn(
                    "-mb-px inline-flex items-center border-b-2 border-transparent px-3 text-sm font-medium text-muted-foreground transition-[color,border-color] duration-[var(--duration-quick)] ease-out hover:text-foreground focus-visible:-outline-offset-2",
                    current(n.href) && "border-primary text-foreground",
                  )}
                >
                  {n.label}
                </Link>
              </li>
            ))}
          </ul>
        </nav>
        <div className="ml-auto flex items-center gap-1">
          <SearchButton className="hidden sm:inline-flex" />
          <SearchButton compact className="sm:hidden" />
          <Button asChild variant="ghost" className="hidden px-3 md:inline-flex">
            <a href={repo} rel="noopener noreferrer"><GitHubIcon /> GitHub</a>
          </Button>
          <Button asChild variant="ghost" size="icon" className="hidden sm:inline-flex md:hidden">
            <a href={repo} rel="noopener noreferrer" aria-label="Averforge on GitHub"><GitHubIcon /></a>
          </Button>
          <ThemeToggle />
          <Sheet open={open} onOpenChange={setOpen}>
            <SheetTrigger asChild>
              <Button variant="ghost" size="icon" className="lg:hidden" aria-label="Open menu">
                <Menu aria-hidden="true" strokeWidth={1.5} className="size-5" />
              </Button>
            </SheetTrigger>
            <SheetContent side="right" className="w-[min(20rem,85vw)] gap-0 p-0">
              <SheetTitle className="overline flex h-[var(--header-height)] items-center border-b border-border px-5">Menu</SheetTitle>
              <SheetDescription className="sr-only">Site sections</SheetDescription>
              <nav aria-label="Main (menu)">
                <ul className="p-2">
                  {NAV.map((n) => (
                    <li key={n.href}>
                      <Link
                        href={n.href}
                        onClick={() => setOpen(false)}
                        aria-current={current(n.href) ? "page" : undefined}
                        className={cn("flex min-h-12 items-center rounded-md border-l-2 border-transparent px-4 text-base font-medium hover:bg-surface", current(n.href) && "border-primary")}
                      >
                        {n.label}
                      </Link>
                    </li>
                  ))}
                  <li>
                    <a href={repo} rel="noopener noreferrer" className="flex min-h-12 items-center gap-2 rounded-md border-l-2 border-transparent px-4 text-base font-medium hover:bg-surface">
                      <GitHubIcon /> GitHub
                    </a>
                  </li>
                </ul>
              </nav>
            </SheetContent>
          </Sheet>
        </div>
      </div>
    </header>
  );
}
