import * as React from "react"
import { cn } from "../../utils/cn"

function Badge({ className, variant = "default", ...props }) {
  return (
    <div
      className={cn(
        "inline-flex items-center rounded-full border px-2.5 py-0.5 text-xs font-semibold transition-colors focus:outline-none focus:ring-2 focus:ring-ring focus:ring-offset-2",
        {
          "border-transparent bg-primary/20 text-primary hover:bg-primary/30": variant === "default",
          "border-transparent bg-secondary text-secondary-foreground hover:bg-secondary/80": variant === "secondary",
          "border-transparent bg-destructive/20 text-destructive hover:bg-destructive/30": variant === "destructive",
          "border-border text-foreground hover:bg-accent": variant === "outline",
        },
        className
      )}
      {...props}
    />
  )
}

export { Badge }
