import { motion } from "framer-motion";
import { AlertCircle, FileImage, Loader2, ScanSearch, UploadCloud } from "lucide-react";
import { ImagePreview } from "@/components/ImagePreview";
import { Button } from "@/components/ui/button";
import type { useFileUpload } from "@/hooks/useFileUpload";
import { formatBytes } from "@/lib/utils";
import type { ProcessingStatus } from "@/types";

interface UploadAreaProps {
  upload: ReturnType<typeof useFileUpload>;
  status: ProcessingStatus;
  onProcess: () => void;
}

export function UploadArea({ upload, status, onProcess }: UploadAreaProps) {
  const {
    file,
    previewUrl,
    isDragging,
    error,
    inputRef,
    openBrowseDialog,
    handleInputChange,
    handleDrop,
    handleDragEnter,
    handleDragLeave,
    handleDragOver,
    reset,
  } = upload;

  const isProcessing = status === "processing";

  return (
    <div className="flex flex-col gap-4">
      <input
        ref={inputRef}
        type="file"
        accept="image/png,image/jpeg,image/jpg"
        className="hidden"
        onChange={handleInputChange}
      />

      {!previewUrl ? (
        <motion.button
          type="button"
          onClick={openBrowseDialog}
          onDrop={handleDrop}
          onDragEnter={handleDragEnter}
          onDragLeave={handleDragLeave}
          onDragOver={handleDragOver}
          whileTap={{ scale: 0.995 }}
          className={`group relative flex aspect-[4/3] w-full flex-col items-center justify-center gap-4 overflow-hidden rounded-xl border-2 border-dashed transition-colors duration-200 ${
            isDragging
              ? "border-accent bg-accent/5"
              : "border-border bg-surface-raised hover:border-accent/40 hover:bg-surface-raised/80"
          }`}
        >
          <div className="pointer-events-none absolute inset-0 bg-grid-pattern bg-grid opacity-[0.15]" />

          <motion.span
            animate={{ y: isDragging ? -4 : 0 }}
            className="relative flex h-14 w-14 items-center justify-center rounded-2xl border border-accent/30 bg-accent/10 text-accent"
          >
            <span className="absolute inset-0 animate-pulse-ring rounded-2xl" />
            <UploadCloud className="h-6 w-6" />
          </motion.span>

          <div className="relative flex flex-col items-center gap-1 px-6 text-center">
            <p className="text-sm font-medium text-foreground">
              Drag &amp; drop your ID document here
            </p>
            <p className="text-xs text-muted-foreground">
              or <span className="font-medium text-accent">browse files</span> from your device
            </p>
          </div>

          <div className="relative flex items-center gap-2 text-[11px] text-muted-foreground">
            <FileImage className="h-3.5 w-3.5" />
            Supports PNG, JPG, JPEG · up to 15 MB
          </div>
        </motion.button>
      ) : (
        <ImagePreview src={previewUrl} alt="Uploaded document preview" onReplace={reset} />
      )}

      {error && (
        <div className="flex items-center gap-2 rounded-lg border border-danger/30 bg-danger/10 px-3.5 py-2.5 text-xs text-danger">
          <AlertCircle className="h-3.5 w-3.5 shrink-0" />
          {error}
        </div>
      )}

      {file && (
        <div className="flex items-center justify-between rounded-lg border border-border bg-surface-raised px-3.5 py-2.5">
          <div className="flex min-w-0 items-center gap-2.5">
            <FileImage className="h-4 w-4 shrink-0 text-muted-foreground" />
            <span className="truncate text-xs font-medium text-foreground">{file.name}</span>
          </div>
          <span className="mono-tabular shrink-0 text-[11px] text-muted-foreground">
            {formatBytes(file.size)}
          </span>
        </div>
      )}

      <Button
        size="lg"
        disabled={!file || isProcessing}
        onClick={onProcess}
        className="w-full gap-2"
      >
        {isProcessing ? (
          <>
            <Loader2 className="h-4 w-4 animate-spin" />
            Analyzing document…
          </>
        ) : (
          <>
            <ScanSearch className="h-4 w-4" />
            Process Document
          </>
        )}
      </Button>
    </div>
  );
}
