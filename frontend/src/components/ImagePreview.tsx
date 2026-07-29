import { motion } from "framer-motion";
import { ImageOff, RefreshCcw } from "lucide-react";
import { ScanOverlay } from "@/components/ScanOverlay";
import { cn } from "@/lib/utils";

interface ImagePreviewProps {
  src: string | null;
  alt: string;
  scanning?: boolean;
  onReplace?: () => void;
  className?: string;
  emptyLabel?: string;
}

export function ImagePreview({
  src,
  alt,
  scanning = false,
  onReplace,
  className,
  emptyLabel = "No image yet",
}: ImagePreviewProps) {
  return (
    <div
      className={cn(
        "relative flex aspect-[4/3] w-full items-center justify-center overflow-hidden rounded-xl border border-border bg-surface-raised",
        className
      )}
    >
      {src ? (
        <>
          <motion.img
            key={src}
            src={src}
            alt={alt}
            initial={{ opacity: 0, scale: 1.02 }}
            animate={{ opacity: 1, scale: 1 }}
            transition={{ duration: 0.4, ease: "easeOut" }}
            className="h-full w-full object-contain"
          />
          <ScanOverlay active={scanning} />
          {onReplace && !scanning && (
            <button
              type="button"
              onClick={onReplace}
              className="absolute right-3 top-3 inline-flex items-center gap-1.5 rounded-lg border border-border bg-background/80 px-3 py-1.5 text-xs font-medium text-foreground backdrop-blur transition-colors hover:border-accent/50 hover:text-accent"
            >
              <RefreshCcw className="h-3.5 w-3.5" />
              Replace
            </button>
          )}
        </>
      ) : (
        <div className="flex flex-col items-center gap-2 text-muted-foreground">
          <ImageOff className="h-6 w-6" />
          <span className="text-xs">{emptyLabel}</span>
        </div>
      )}
    </div>
  );
}
