import { useCallback, useEffect, useRef, useState } from "react";
import { ApiRequestError, predictDocument, toImageDataUrl } from "@/services/api";
import type {
  DocumentResult,
  FieldConfidence,
  ProcessingStatus,
  ProcessingStepId,
} from "@/types";

export const PROCESSING_STEPS: { id: ProcessingStepId; label: string; description: string }[] = [
  { id: "uploading", label: "Uploading", description: "Transferring image to the analysis server" },
  { id: "perspective", label: "Perspective Correction", description: "Detecting document edges and de-skewing" },
  { id: "ocr", label: "OCR", description: "Reading raw text with EasyOCR" },
  { id: "layoutlm", label: "LayoutLMv3", description: "Fusing text, layout and vision embeddings" },
  { id: "entities", label: "Entity Extraction", description: "Classifying tokens into identity fields" },
  { id: "done", label: "Done", description: "Structured JSON ready" },
];

const STEP_INTERVAL_MS = 750;

function buildDocumentResult(
  raw: Awaited<ReturnType<typeof predictDocument>>
): DocumentResult {
  const fieldConfidence: FieldConfidence = {};

  for (const entity of raw.entities) {
    if (
      !(entity.label in fieldConfidence) ||
      entity.confidence > fieldConfidence[entity.label]
    ) {
      fieldConfidence[entity.label] = entity.confidence;
    }
  }

  const averageConfidence =
    raw.entities.length > 0
      ? raw.entities.reduce((sum, e) => sum + e.confidence, 0) /
        raw.entities.length
      : 0;

  return {
    ...raw,

    fieldConfidence,

    ocrWordCount: raw.entities.reduce(
      (sum, e) => sum + e.text.split(/\s+/).filter(Boolean).length,
      0
    ),

    averageConfidence,

    correctedImageUrl: raw.corrected_image
      ? toImageDataUrl(raw.corrected_image)
      : undefined,
  };
}

/**
 * Drives the "processing" experience: runs POST /api/predict while stepping
 * through a simulated pipeline timeline (upload -> perspective correction ->
 * OCR -> LayoutLMv3 -> entity extraction -> done), only reaching "done" once
 * the real response has arrived.
 */
export function useProcessDocument() {
  const [status, setStatus] = useState<ProcessingStatus>("idle");
  const [currentStepIndex, setCurrentStepIndex] = useState(0);
  const [result, setResult] = useState<DocumentResult | null>(null);
  const [errorMessage, setErrorMessage] = useState<string | null>(null);

  const intervalRef = useRef<ReturnType<typeof setInterval> | null>(null);
  const abortControllerRef = useRef<AbortController | null>(null);

  const clearTimer = useCallback(() => {
    if (intervalRef.current) {
      clearInterval(intervalRef.current);
      intervalRef.current = null;
    }
  }, []);

  useEffect(() => clearTimer, [clearTimer]);

  const run = useCallback(
    async (file: File) => {
      clearTimer();
      abortControllerRef.current?.abort();
      const controller = new AbortController();
      abortControllerRef.current = controller;

      setStatus("processing");
      setErrorMessage(null);
      setResult(null);
      setCurrentStepIndex(0);

      const lastAnimatedIndex = PROCESSING_STEPS.length - 2; // hold before "done"
      intervalRef.current = setInterval(() => {
        setCurrentStepIndex((prev) => (prev < lastAnimatedIndex ? prev + 1 : prev));
      }, STEP_INTERVAL_MS);

      try {
        const raw = await predictDocument(file, controller.signal);
        clearTimer();
        setCurrentStepIndex(PROCESSING_STEPS.length - 1);
        setResult(buildDocumentResult(raw));
        setStatus("success");
      } catch (err) {
        clearTimer();
        if (err instanceof DOMException && err.name === "AbortError") return;
        const message =
          err instanceof ApiRequestError
            ? err.message
            : "Something went wrong while analyzing the document. Please try again.";
        setErrorMessage(message);
        setStatus("error");
      }
    },
    [clearTimer]
  );

  const reset = useCallback(() => {
    clearTimer();
    abortControllerRef.current?.abort();
    setStatus("idle");
    setCurrentStepIndex(0);
    setResult(null);
    setErrorMessage(null);
  }, [clearTimer]);

  return {
    status,
    currentStepIndex,
    currentStep: PROCESSING_STEPS[currentStepIndex],
    steps: PROCESSING_STEPS,
    result,
    errorMessage,
    run,
    reset,
  };
}
