import * as React from "react";
import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface ProgressProps extends React.HTMLAttributes<HTMLDivElement> {
  value: number;
  tone?: "accent" | "signal";
}

const Progress = React.forwardRef<HTMLDivElement, ProgressProps>(
  ({ className, value, tone = "accent", ...props }, ref) => (
    <div
      ref={ref}
      role="progressbar"
      aria-valuenow={value}
      aria-valuemin={0}
      aria-valuemax={100}
      className={cn("h-1.5 w-full overflow-hidden rounded-full bg-surface-raised", className)}
      {...props}
    >
      <motion.div
        className={cn("h-full rounded-full", tone === "accent" ? "bg-accent" : "bg-signal")}
        initial={{ width: 0 }}
        animate={{ width: `${Math.min(100, Math.max(0, value))}%` }}
        transition={{ duration: 0.5, ease: "easeOut" }}
      />
    </div>
  )
);
Progress.displayName = "Progress";

export { Progress };
