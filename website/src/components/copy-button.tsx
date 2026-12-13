"use client";

import { useEffect, useRef, useState } from "react";
import { Check, Copy } from "lucide-react";
import { cn } from "@/lib/utils";

// Copies text and confirms in place for 2 s, announced politely; says how to copy by hand when the clipboard
// is blocked (design.md 12.10). Never a toast.
export function CopyButton({ text, label = "Copy", what = "command", className, tone = "page" }: {
  text: string; label?: string; what?: string; className?: string; tone?: "page" | "terminal";
}) {
  const [state, setState] = useState<"idle" | "copied" | "failed">("idle");
  const timer = useRef<ReturnType<typeof setTimeout>>(undefined);
  useEffect(() => () => clearTimeout(timer.current), []);

  async function copy() {
    clearTimeout(timer.current);
    let next: "copied" | "failed" = "copied";
    try {
      await navigator.clipboard.writeText(text);
    } catch {
      next = "failed";
    }
    setState(next);
    timer.current = setTimeout(() => setState("idle"), next === "failed" ? 6000 : 2000);
  }

  return (
    <span className="inline-flex items-center gap-2">
      <button
        type="button"
        onClick={copy}
        aria-label={state === "copied" ? `Copied ${what}` : `${label} ${what}`}
        className={cn(
          "inline-flex min-h-8 min-w-8 items-center justify-center gap-1.5 rounded-md px-2 text-xs font-medium transition-[background-color,color] duration-[var(--duration-quick)] ease-out pointer-coarse:min-h-11 pointer-coarse:min-w-11",
          tone === "terminal"
            ? "text-terminal-muted hover:bg-terminal-rule hover:text-terminal-foreground"
            : "text-muted-foreground hover:bg-surface hover:text-foreground",
          className,
        )}
      >
        {state === "copied" ? <Check aria-hidden="true" className="size-4" strokeWidth={1.5} /> : <Copy aria-hidden="true" className="size-4" strokeWidth={1.5} />}
        <span>{state === "copied" ? "Copied" : label}</span>
      </button>
      <span role="status" aria-live="polite" className={cn("text-xs", state === "failed" ? "" : "sr-only", tone === "terminal" ? "text-terminal-muted" : "text-muted-foreground")}>
        {state === "copied" ? "Copied to the clipboard." : state === "failed" ? "Couldn't copy. Select the text and press Ctrl C." : ""}
      </span>
    </span>
  );
}
