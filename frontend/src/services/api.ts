import type { PredictResponse } from "@/types";

const API_BASE_URL = import.meta.env.VITE_API_BASE_URL ?? "/api";

/**
 * When true, `predictDocument` resolves with a realistic fabricated response
 * instead of calling the network. Toggle with VITE_USE_MOCK_API=true in a
 * local .env file — useful for running the UI standalone (e.g. a portfolio
 * demo) before the FastAPI backend is deployed.
 */
const USE_MOCK_API = import.meta.env.VITE_USE_MOCK_API === "true";

export class ApiRequestError extends Error {
  status?: number;
  constructor(message: string, status?: number) {
    super(message);
    this.name = "ApiRequestError";
    this.status = status;
  }
}

/**
 * Sends the uploaded image to POST /api/predict and returns the parsed
 * structured-extraction response.
 */
export async function predictDocument(
  file: File,
  signal?: AbortSignal
): Promise<PredictResponse> {
  if (USE_MOCK_API) {
    return mockPredictDocument(file);
  }

  const formData = new FormData();
  formData.append("file", file);

  let response: Response;
  try {
    response = await fetch(`${API_BASE_URL}/predict`, {
      method: "POST",
      body: formData,
      signal,
    });
  } catch (err) {
    if (err instanceof DOMException && err.name === "AbortError") throw err;
    throw new ApiRequestError(
      "Couldn't reach the analysis server. Confirm the FastAPI backend is running."
    );
  }

  if (!response.ok) {
    const detail = await safeParseErrorDetail(response);
    throw new ApiRequestError(
      detail ?? `Request failed with status ${response.status}.`,
      response.status
    );
  }

  return (await response.json()) as PredictResponse;
}

async function safeParseErrorDetail(response: Response): Promise<string | null> {
  try {
    const body = await response.json();
    if (typeof body?.detail === "string") return body.detail;
    if (typeof body?.message === "string") return body.message;
    return null;
  } catch {
    return null;
  }
}

/** Builds a data URL for a base64-encoded image the backend returns. */
export function toImageDataUrl(base64: string, mimeType = "image/jpeg"): string {
  if (base64.startsWith("data:")) return base64;
  return `data:${mimeType};base64,${base64}`;
}

// ---------------------------------------------------------------------------
// Mock mode — only used when VITE_USE_MOCK_API=true
// ---------------------------------------------------------------------------

const TRANSPARENT_PIXEL_PNG_BASE64 =
  "iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=";

async function mockPredictDocument(file: File): Promise<PredictResponse> {
  await new Promise((resolve) => setTimeout(resolve, 1600 + Math.random() * 800));

  const correctedImage = await fileToBase64(file).catch(() => TRANSPARENT_PIXEL_PNG_BASE64);

  return {
    processing_time: Number((1.4 + Math.random() * 1.6).toFixed(2)),
    corrected_image: correctedImage,
    structured: {
      name: "AVERY J. MORGAN",
      date_of_birth: "1994-03-18",
      document_number: "X4839201KJ",
      expiry: "2031-07-12",
      address: "221B Baker Street, London, NW1 6XE",
    },
    entities: [
      { label: "name", text: "AVERY J. MORGAN", confidence: 0.97 },
      { label: "date_of_birth", text: "1994-03-18", confidence: 0.94 },
      { label: "document_number", text: "X4839201KJ", confidence: 0.91 },
      { label: "expiry", text: "2031-07-12", confidence: 0.89 },
      { label: "address", text: "221B Baker Street, London, NW1 6XE", confidence: 0.78 },
      { label: "issuing_authority", text: "UK DVLA", confidence: 0.72 },
      { label: "nationality", text: "GBR", confidence: 0.95 },
    ],
  };
}

function fileToBase64(file: File): Promise<string> {
  return new Promise((resolve, reject) => {
    const reader = new FileReader();
    reader.onload = () => {
      const result = reader.result as string;
      resolve(result.split(",")[1] ?? result);
    };
    reader.onerror = () => reject(reader.error);
    reader.readAsDataURL(file);
  });
}
