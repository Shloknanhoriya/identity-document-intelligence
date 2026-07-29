import { motion } from "framer-motion";
import { cn } from "@/lib/utils";

interface ScanOverlayProps {
  active?: boolean;
  className?: string;
}

/**
 * Viewfinder-style corner brackets with an animated laser scan line,
 * evoking a document scanner reading an identity card.
 */
export function ScanOverlay({ active = true, className }: ScanOverlayProps) {
  const cornerBase = "absolute h-6 w-6 border-accent";

  return (
    <div className={cn("pointer-events-none absolute inset-3 sm:inset-4", className)}>
      <span className={cn(cornerBase, "left-0 top-0 border-l-2 border-t-2 rounded-tl-md")} />
      <span className={cn(cornerBase, "right-0 top-0 border-r-2 border-t-2 rounded-tr-md")} />
      <span className={cn(cornerBase, "bottom-0 left-0 border-b-2 border-l-2 rounded-bl-md")} />
      <span className={cn(cornerBase, "bottom-0 right-0 border-b-2 border-r-2 rounded-br-md")} />

      {active && (
        <div className="absolute inset-0 overflow-hidden rounded-md">
          <motion.div
            className="absolute inset-x-0 h-px"
            style={{
              background:
                "linear-gradient(90deg, transparent, hsl(var(--signal)) 20%, hsl(var(--signal)) 80%, transparent)",
              boxShadow: "0 0 12px 2px hsl(var(--signal) / 0.7)",
            }}
            animate={{ top: ["2%", "98%", "2%"] }}
            transition={{ duration: 2.6, repeat: Infinity, ease: "easeInOut" }}
          />
        </div>
      )}
    </div>
  );
}
