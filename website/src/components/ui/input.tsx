import * as React from "react"
import { cn } from "@/lib/utils"

// shadcn Input, restyled to design.md 12.2: raised fill, 1 px rule-strong border (>= 3:1), 6 px radius.
function Input({ className, type, ...props }: React.ComponentProps<"input">) {
  return (
    <input
      type={type}
      data-slot="input"
      className={cn(
        "h-10 w-full min-w-0 rounded-md border border-input bg-surface-elevated px-3 text-sm text-foreground transition-[border-color] duration-[var(--duration-quick)] ease-out placeholder:text-muted-foreground hover:border-foreground disabled:cursor-not-allowed disabled:bg-surface pointer-coarse:h-11",
        className
      )}
      {...props}
    />
  )
}

export { Input }
