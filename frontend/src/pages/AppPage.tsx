import { useEffect, useMemo, useRef, useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import {
  AlertTriangle,
  Braces,
  FileImage,
  Gauge,
  ScanLine,
  ScanSearch,
  Sparkles,
} from "lucide-react";
import { ImagePreview } from "@/components/ImagePreview";
import { JsonViewer } from "@/components/JsonViewer";
import { LoadingOverlay } from "@/components/LoadingOverlay";
import { ProcessingTimeline } from "@/components/ProcessingTimeline";
import { ResultCards } from "@/components/ResultCards";
import { StatsCard } from "@/components/StatsCard";
import { UploadArea } from "@/components/UploadArea";
import { Button } from "@/components/ui/button";
import { Card, CardContent, CardDescription, CardHeader, CardTitle } from "@/components/ui/card";
import { Tabs, TabsContent, TabsList, TabsTrigger } from "@/components/ui/tabs";
import { useFileUpload } from "@/hooks/useFileUpload";
import { useProcessDocument } from "@/hooks/useProcessDocument";

/**
 * Local tab union for this page only — deliberately not importing the
 * narrower `ResultTab` from `@/types`, since this workspace needs a
 * "fields" and "stats" tab in addition to original/corrected/json.
 */
type ResultTabId = "original" | "corrected" | "fields" | "json" | "stats";

/** Client-side ceiling on a single analysis run before we treat it as a timeout. */
const PROCESSING_TIMEOUT_MS = 45_000;

export function AppPage() {
  const upload = useFileUpload();
  const { status, currentStepIndex, steps, result, errorMessage, run, reset } =
    useProcessDocument();

  const [activeTab, setActiveTab] = useState<ResultTabId>("original");
  const [timedOut, setTimedOut] = useState(false);
  const timeoutRef = useRef<ReturnType<typeof setTimeout> | null>(null);

  const isProcessing = status === "processing";
  const hasResult = status === "success" && result !== null;
  const hasError = status === "error" || timedOut;
  const hasCorrectedImage = false;

  // Client-side timeout guard: if a run stalls, abort it (reset() aborts the
  // underlying fetch via the hook's AbortController) and surface a clear
  // "timed out" message instead of spinning forever.
  useEffect(() => {
    if (isProcessing) {
      timeoutRef.current = setTimeout(() => {
        setTimedOut(true);
        reset();
      }, PROCESSING_TIMEOUT_MS);
    }
    return () => {
      if (timeoutRef.current) {
        clearTimeout(timeoutRef.current);
        timeoutRef.current = null;
      }
    };
  }, [isProcessing, reset]);

  const jsonPayload = useMemo(() => {
    if (!result) return null;
    return {
      structured: result.structured,
      entities: result.entities,
      processing_time: result.processing_time,
    };
  }, [result]);

  function handleProcess() {
    if (!upload.file) return;
    setTimedOut(false);
    setActiveTab("original");
    void run(upload.file);
  }

  function handleReplace() {
    upload.reset();
    reset();
    setTimedOut(false);
    setActiveTab("original");
  }

  const errorText = timedOut
    ? "The request took too long and was cancelled. Check your connection or confirm the backend is running, then try again."
    : errorMessage;

  return (
    <div className="container flex flex-col gap-8 py-10">
      <motion.div
        initial={{ opacity: 0, y: 10 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.4 }}
        className="flex flex-col gap-1.5"
      >
        <h1 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">
          Document Analyzer
        </h1>
        <p className="text-sm text-muted-foreground">
          Upload an identity document to run perspective correction, OCR and LayoutLMv3 entity
          extraction.
        </p>
      </motion.div>

      <div className="grid grid-cols-1 gap-6 lg:grid-cols-[2fr_3fr]">
        {/* LEFT — 40% */}
        <div className="flex flex-col gap-5">
          <Card>
            <CardHeader>
              <CardTitle>Upload Document</CardTitle>
              <CardDescription>PNG, JPG or JPEG · up to 15 MB</CardDescription>
            </CardHeader>
            <CardContent>
              <UploadArea upload={upload} status={status} onProcess={handleProcess} />
            </CardContent>
          </Card>

          <AnimatePresence>
            {(isProcessing || hasResult) && (
              <motion.div
                initial={{ opacity: 0, height: 0 }}
                animate={{ opacity: 1, height: "auto" }}
                exit={{ opacity: 0, height: 0 }}
                transition={{ duration: 0.3 }}
              >
                <ProcessingTimeline 
                  steps={steps} 
                  currentStepIndex={currentStepIndex} 
                  status={status} 
                />
              </motion.div>
            )}
          </AnimatePresence>

          {upload.previewUrl && !isProcessing && (
            <button
              type="button"
              onClick={handleReplace}
              className="self-start text-xs font-medium text-muted-foreground underline-offset-4 hover:text-accent hover:underline"
            >
              Start over with a new document
            </button>
          )}
        </div>

        {/* RIGHT — 60% */}
        <Card className="min-h-[560px]">
          <CardHeader>
            <CardTitle>Results</CardTitle>
            <CardDescription>
              Original, perspective-corrected image, extracted fields, JSON and run statistics
            </CardDescription>
          </CardHeader>
          <CardContent>
            {status === "idle" && !upload.previewUrl ? (
              <EmptyResultsState />
            ) : hasError ? (
              <ErrorState message={errorText} onRetry={handleProcess} />
            ) : (
              <Tabs value={activeTab} onValueChange={(v) => setActiveTab(v as ResultTabId)}>
                <TabsList className="flex flex-wrap">
                  <TabsTrigger value="original" icon={<FileImage className="h-3.5 w-3.5" />}>
                    Original
                  </TabsTrigger>
                  <TabsTrigger value="corrected" icon={<ScanLine className="h-3.5 w-3.5" />}>
                    Perspective Corrected
                  </TabsTrigger>
                  <TabsTrigger value="fields" icon={<Sparkles className="h-3.5 w-3.5" />}>
                    Extracted Fields
                  </TabsTrigger>
                  <TabsTrigger value="json" icon={<Braces className="h-3.5 w-3.5" />}>
                    JSON
                  </TabsTrigger>
                  <TabsTrigger value="stats" icon={<Gauge className="h-3.5 w-3.5" />}>
                    Statistics
                  </TabsTrigger>
                </TabsList>

                <TabsContent value="original">
                  <ImagePreview
                    src={upload.previewUrl}
                    alt="Original uploaded document"
                    scanning={isProcessing}
                  />
                </TabsContent>

                <TabsContent value="corrected">
                    <EmptyPanelState text="Perspective correction is not available in the current backend." />
                </TabsContent>

                <TabsContent value="fields">
                  {hasResult && result ? (
                    <ResultCards
                        structured={result.structured}
                        
                    />
                  ) : isProcessing ? (
                    <LoadingOverlay message="Classifying tokens into identity fields…" />
                  ) : (
                    <EmptyPanelState text="Extracted fields will appear here after analysis." />
                  )}
                </TabsContent>

                <TabsContent value="json">
                  {hasResult && jsonPayload ? (
                    <JsonViewer data={jsonPayload} />
                  ) : isProcessing ? (
                    <LoadingOverlay message="Assembling structured JSON…" />
                  ) : (
                    <EmptyPanelState text="Structured JSON will appear here after analysis." />
                  )}
                </TabsContent>

                <TabsContent value="stats">
                  {hasResult && result ? (
                    <StatsCard
                        processingTime={result.processing_time}
                        entityCount={result.entities.length}
                    />
                  ) : isProcessing ? (
                    <LoadingOverlay message="Compiling run statistics…" />
                  ) : (
                    <EmptyPanelState text="Run statistics will appear here after analysis." />
                  )}
                </TabsContent>
              </Tabs>
            )}
          </CardContent>
        </Card>
      </div>
    </div>
  );
}

function EmptyResultsState() {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-dashed border-border py-24 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-2xl border border-border bg-surface-raised text-muted-foreground">
        <ScanSearch className="h-5 w-5" />
      </span>
      <p className="text-sm font-medium text-foreground">Waiting for a document</p>
      <p className="max-w-[240px] text-xs text-muted-foreground">
        Upload an identity document on the left to see results here.
      </p>
    </div>
  );
}

function EmptyPanelState({ text }: { text: string }) {
  return (
    <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-border py-16 text-center text-sm text-muted-foreground">
      {text}
    </div>
  );
}

function ErrorState({ message, onRetry }: { message: string | null; onRetry: () => void }) {
  return (
    <div className="flex flex-col items-center justify-center gap-3 rounded-xl border border-danger/30 bg-danger/5 py-24 text-center">
      <span className="flex h-12 w-12 items-center justify-center rounded-2xl border border-danger/30 bg-danger/10 text-danger">
        <AlertTriangle className="h-5 w-5" />
      </span>
      <p className="text-sm font-medium text-foreground">Analysis failed</p>
      <p className="max-w-[320px] text-xs text-muted-foreground">
        {message ?? "Something went wrong while analyzing the document."}
      </p>
      <Button variant="outline" size="sm" onClick={onRetry} className="mt-2">
        Try again
      </Button>
    </div>
  );
}