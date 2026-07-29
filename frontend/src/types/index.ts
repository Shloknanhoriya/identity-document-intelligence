/** A single extracted entity as returned by the LayoutLMv3 pipeline. */
export interface ExtractedEntity {
  label: string;
  text: string;
  confidence: number;
  /** Optional bounding box in the source image, [x0, y0, x1, y1]. */
  bbox?: [number, number, number, number];
}

/** Canonical structured fields the backend normalizes entities into. */
export interface StructuredFields {
  name?: string;
  date_of_birth?: string;
  document_number?: string;
  expiry?: string;
  address?: string;
  [key: string]: string | undefined;
}

/** Raw response shape returned by POST /api/predict. */
export interface PredictResponse {
  entities: ExtractedEntity[];
  structured: StructuredFields;

  /** Optional if backend returns processing metrics */
  processing_time?: number;

  /** Optional if backend later supports perspective correction */
  corrected_image?: string;
}

/** Per-field confidence, derived from `entities` matched against `structured`. */
export interface FieldConfidence {
  [field: string]: number;
}

/** Fully processed result used by the UI, derived from PredictResponse. */
export interface DocumentResult extends PredictResponse {
  fieldConfidence: FieldConfidence;
  ocrWordCount?: number;
  averageConfidence?: number;
  correctedImageUrl?: string;
}

export type ProcessingStepId =
  | "uploading"
  | "perspective"
  | "ocr"
  | "layoutlm"
  | "entities"
  | "done";

export interface ProcessingStep {
  id: ProcessingStepId;
  label: string;
  description: string;
}

export type ProcessingStatus = "idle" | "processing" | "success" | "error";

export type ResultTab = "original" | "corrected" | "json";

export interface ApiError {
  message: string;
  status?: number;
}
