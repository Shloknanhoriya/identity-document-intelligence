import { AnimatePresence, motion } from "framer-motion";
import { Layers, ScanEye, ShieldCheck, Sparkles, X, type LucideIcon } from "lucide-react";

interface AboutDialogProps {
  open: boolean;
  onClose: () => void;
}

interface PipelineItem {
  icon: LucideIcon;
  title: string;
  description: string;
}

const PIPELINE_ITEMS: PipelineItem[] = [
  {
    icon: ScanEye,
    title: "Perspective Correction",
    description: "Detects the document's four corners and de-skews the capture into a flat, top-down crop.",
  },
  {
    icon: Layers,
    title: "EasyOCR",
    description: "Reads raw text and word-level bounding boxes from the corrected image.",
  },
  {
    icon: Sparkles,
    title: "LayoutLMv3",
    description: "Fuses text, layout position and visual features to understand document structure.",
  },
  {
    icon: ShieldCheck,
    title: "Entity Extraction",
    description: "Classifies tokens into identity fields and returns clean, structured JSON.",
  },
];

export function AboutDialog({ open, onClose }: AboutDialogProps) {
  return (
    <AnimatePresence>
      {open && (
        <motion.div
          className="fixed inset-0 z-[100] flex items-center justify-center p-4"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          exit={{ opacity: 0 }}
        >
          <motion.div
            className="absolute inset-0 bg-background/80 backdrop-blur-sm"
            onClick={onClose}
          />
          <motion.div
            role="dialog"
            aria-modal="true"
            aria-label="About Identity Document Intelligence"
            initial={{ opacity: 0, scale: 0.96, y: 12 }}
            animate={{ opacity: 1, scale: 1, y: 0 }}
            exit={{ opacity: 0, scale: 0.96, y: 12 }}
            transition={{ duration: 0.2, ease: [0.16, 1, 0.3, 1] }}
            className="glass-raised relative z-10 w-full max-w-lg rounded-2xl border border-border p-6 shadow-soft"
          >
            <button
              type="button"
              onClick={onClose}
              aria-label="Close"
              className="absolute right-4 top-4 flex h-8 w-8 items-center justify-center rounded-lg text-muted-foreground transition-colors hover:bg-surface hover:text-foreground"
            >
              <X className="h-4 w-4" />
            </button>

            <h2 className="font-display text-xl font-semibold tracking-tight">
              About this project
            </h2>
            <p className="mt-2 text-sm text-muted-foreground">
              Identity Document Intelligence turns a photo of an ID into structured JSON using a
              four-stage vision + language pipeline, served by a FastAPI backend.
            </p>

            <div className="mt-6 flex flex-col gap-4">
              {PIPELINE_ITEMS.map((item) => (
                <div key={item.title} className="flex gap-3">
                  <span className="flex h-8 w-8 shrink-0 items-center justify-center rounded-lg border border-accent/30 bg-accent/10 text-accent">
                    <item.icon className="h-4 w-4" />
                  </span>
                  <div>
                    <p className="text-sm font-medium text-foreground">{item.title}</p>
                    <p className="text-xs text-muted-foreground">{item.description}</p>
                  </div>
                </div>
              ))}
            </div>
          </motion.div>
        </motion.div>
      )}
    </AnimatePresence>
  );
}
