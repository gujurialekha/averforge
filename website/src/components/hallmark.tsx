import Link from "next/link";
import type { ReactNode } from "react";
import { cn } from "@/lib/utils";

// The signature: a mono, uppercase stamp for every ID, phase, tier and fact (design.md section 12.4).
// Every hallmark is real data. When it links, the whole stamp is the target.
type Props = {
  children: ReactNode;
  href?: string;
  label?: string; // accessible name when the visible text is an abbreviation ("P2" -> "Phase P2: Build")
  variant?: "default" | "type" | "warn" | "large";
  className?: string;
};

export function Hallmark({ children, href, label, variant = "default", className }: Props) {
  const cls = cn(
    "inline-flex min-h-5 items-center gap-1.5 rounded-xs border border-border-strong px-1.5 font-mono text-xs font-medium uppercase leading-none tracking-[0.04em] whitespace-nowrap text-foreground",
    variant === "type" && "border-transparent bg-surface",
    variant === "warn" && "border-warning text-warning",
    variant === "large" && "min-h-7 px-2.5 text-sm",
    href && "min-h-6 transition-[border-color,color] duration-[var(--duration-quick)] ease-out hover:border-primary hover:text-primary",
    className,
  );
  const body = (
    <>
      {children}
    </>
  );
  if (href) {
    return (
      <Link href={href} className={cls} title={label}>
        {body}
        {label && <span className="sr-only"> ({label})</span>}
      </Link>
    );
  }
  return (
    <span className={cls} title={label}>
      {body}
      {label && <span className="sr-only"> ({label})</span>}
    </span>
  );
}

/** A skill's review tier (metadata.risk-tier): how much review a change to its guidance needs. Not a warning, so
 * every tier looks the same. */
export function ReviewTierHallmark({ tier }: { tier: string }) {
  return <Hallmark label="How much review a change to this skill needs">Review tier {tier}</Hallmark>;
}
