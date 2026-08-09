import { AnimatePresence, motion } from "framer-motion";
import { Check, Loader2 } from "lucide-react";
import { cn } from "@/lib/utils";
import type { ProcessingStep, ProcessingStatus } from "@/types";
interface ProcessingTimelineProps {
  steps: ProcessingStep[];
  currentStepIndex: number;
  status: ProcessingStatus;
}

export function ProcessingTimeline({ steps, currentStepIndex,status, }: ProcessingTimelineProps) {
  return (
    <div className="rounded-xl border border-border bg-surface-raised p-4">
      <ol className="flex flex-col gap-0.5">
        {steps.map((step, index) => {
          const isComplete =
            index < currentStepIndex ||
            (status === "success" && index === currentStepIndex);

          const isCurrent =
            status === "processing" && index === currentStepIndex;
          const isLast = index === steps.length - 1;

          return (
            <li key={step.id} className="relative flex gap-3 pb-5 last:pb-0">
              {!isLast && (
                <span
                  className={cn(
                    "absolute left-[11px] top-6 h-full w-px",
                    isComplete ? "bg-signal/60" : "bg-border"
                  )}
                />
              )}

              <span
                className={cn(
                  "relative z-10 flex h-6 w-6 shrink-0 items-center justify-center rounded-full border transition-colors duration-300",
                  isComplete && "border-signal bg-signal/15 text-signal",
                  isCurrent && !isComplete && "border-accent bg-accent/15 text-accent",
                  !isComplete && !isCurrent && "border-border bg-surface text-muted-foreground"
                )}
              >
                <AnimatePresence mode="wait" initial={false}>
                  {isComplete ? (
                    <motion.span
                      key="check"
                      initial={{ scale: 0.4, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      exit={{ scale: 0.4, opacity: 0 }}
                    >
                      <Check className="h-3.5 w-3.5" />
                    </motion.span>
                  ) : isCurrent ? (
                    <motion.span
                      key="loading"
                      initial={{ scale: 0.4, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      exit={{ scale: 0.4, opacity: 0 }}
                    >
                      <Loader2 className="h-3.5 w-3.5 animate-spin" />
                    </motion.span>
                  ) : (
                    <motion.span
                      key="dot"
                      initial={{ scale: 0.4, opacity: 0 }}
                      animate={{ scale: 1, opacity: 1 }}
                      exit={{ scale: 0.4, opacity: 0 }}
                      className="h-1.5 w-1.5 rounded-full bg-current"
                    />
                  )}
                </AnimatePresence>
              </span>

              <div className="flex flex-col pt-0.5">
                <span
                  className={cn(
                    "text-sm font-medium transition-colors duration-300",
                    isComplete || isCurrent ? "text-foreground" : "text-muted-foreground"
                  )}
                >
                  {step.label}
                </span>
                <span className="text-xs text-muted-foreground">{step.description}</span>
              </div>
            </li>
          );
        })}
      </ol>
    </div>
  );
}
