import { motion } from "framer-motion";
import { ScanSearch } from "lucide-react";
import { Skeleton } from "@/components/ui/skeleton";

interface LoadingOverlayProps {
  message?: string;
}

/** Shimmering placeholder state shown in the results panel while a document is being analyzed. */
export function LoadingOverlay({ message = "Reading document structure…" }: LoadingOverlayProps) {
  return (
    <motion.div
      initial={{ opacity: 0 }}
      animate={{ opacity: 1 }}
      exit={{ opacity: 0 }}
      className="flex flex-col gap-6"
    >
      <div className="flex items-center gap-2.5 text-sm text-muted-foreground">
        <motion.span
          animate={{ rotate: 360 }}
          transition={{ duration: 2.4, repeat: Infinity, ease: "linear" }}
          className="flex h-7 w-7 items-center justify-center rounded-full border border-accent/30 bg-accent/10 text-accent"
        >
          <ScanSearch className="h-3.5 w-3.5" />
        </motion.span>
        {message}
      </div>

      <div className="grid grid-cols-1 gap-3 sm:grid-cols-2">
        {Array.from({ length: 5 }).map((_, i) => (
          <div key={i} className="flex flex-col gap-2 rounded-xl border border-border bg-surface-raised p-4">
            <Skeleton className="h-3 w-20" />
            <Skeleton className="h-4 w-4/5" />
          </div>
        ))}
      </div>

      <div className="flex flex-col gap-2 rounded-xl border border-border bg-surface-raised p-4">
        <Skeleton className="h-3 w-32" />
        <Skeleton className="h-3 w-full" />
        <Skeleton className="h-3 w-5/6" />
        <Skeleton className="h-3 w-3/4" />
      </div>
    </motion.div>
  );
}
