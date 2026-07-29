import { motion } from "framer-motion";
import { Construction, type LucideIcon } from "lucide-react";
import { cn } from "@/lib/utils";

interface RouteScaffoldProps {
  title: string;
  description: string;
  icon?: LucideIcon;
  className?: string;
}

/**
 * Temporary placeholder rendered by a route before its real page is built.
 * Keeps routing and layout (Navbar/Footer) fully wired and visually
 * consistent with the theme while page content is developed separately.
 */
export function RouteScaffold({
  title,
  description,
  icon: Icon = Construction,
  className,
}: RouteScaffoldProps) {
  return (
    <div className={cn("container flex min-h-[60vh] items-center justify-center py-20", className)}>
      <motion.div
        initial={{ opacity: 0, y: 12 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4, ease: "easeOut" }}
        className="glass flex max-w-md flex-col items-center gap-4 rounded-2xl border border-border p-10 text-center shadow-soft"
      >
        <span className="flex h-12 w-12 items-center justify-center rounded-2xl border border-accent/30 bg-accent/10 text-accent">
          <Icon className="h-5 w-5" />
        </span>
        <div className="flex flex-col gap-1.5">
          <h2 className="font-display text-lg font-semibold tracking-tight">{title}</h2>
          <p className="text-sm text-muted-foreground">{description}</p>
        </div>
      </motion.div>
    </div>
  );
}
