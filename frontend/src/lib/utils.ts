import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

/**
 * Merges Tailwind class names, resolving conflicts intelligently.
 */
export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

/**
 * Formats a byte count into a short human-readable string.
 */
export function formatBytes(bytes: number): string {
  if (bytes === 0) return "0 B";
  const units = ["B", "KB", "MB", "GB"];
  const exponent = Math.min(Math.floor(Math.log(bytes) / Math.log(1024)), units.length - 1);
  const value = bytes / Math.pow(1024, exponent);
  return `${exponent === 0 ? value : value.toFixed(1)} ${units[exponent]}`;
}

/**
 * Formats seconds into a short duration string, e.g. "2.31s".
 */
export function formatDuration(seconds?: number) {
  if (seconds == null || Number.isNaN(seconds)) {
    return "N/A";
  }

  return `${seconds.toFixed(2)} s`;
}

/**
 * Formats a 0-1 confidence score as a percentage string.
 */
export function formatConfidence(score: number): string {
  return `${Math.round(score * 100)}%`;
}

/**
 * Returns a qualitative label + tone for a confidence score, used for badges.
 */
export function confidenceTone(score: number): "high" | "medium" | "low" {
  if (score >= 0.85) return "high";
  if (score >= 0.6) return "medium";
  return "low";
}

/**
 * Converts a snake_case field key into a readable label, e.g.
 * "date_of_birth" -> "Date of Birth".
 */
export function toLabel(key: string): string {
  const smallWords = new Set(["of", "the", "a", "an", "and", "or", "for"]);
  return key
    .split("_")
    .map((word, i) =>
      i > 0 && smallWords.has(word) ? word : word.charAt(0).toUpperCase() + word.slice(1)
    )
    .join(" ");
}

export function sleep(ms: number): Promise<void> {
  return new Promise((resolve) => setTimeout(resolve, ms));
}
