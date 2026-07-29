import { useCallback, useEffect, useRef, useState } from "react";

const ACCEPTED_TYPES = ["image/png", "image/jpeg", "image/jpg"];
const MAX_FILE_SIZE_BYTES = 15 * 1024 * 1024; // 15 MB

interface UseFileUploadOptions {
  onFileAccepted?: (file: File) => void;
}

/**
 * Encapsulates drag-and-drop + browse-to-upload behavior for a single
 * image file, including type/size validation and object-URL lifecycle.
 */
export function useFileUpload({ onFileAccepted }: UseFileUploadOptions = {}) {
  const [file, setFile] = useState<File | null>(null);
  const [previewUrl, setPreviewUrl] = useState<string | null>(null);
  const [isDragging, setIsDragging] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const inputRef = useRef<HTMLInputElement | null>(null);
  const dragCounter = useRef(0);

  useEffect(() => {
    return () => {
      if (previewUrl) URL.revokeObjectURL(previewUrl);
    };
  }, [previewUrl]);

  const validate = useCallback((candidate: File): string | null => {
    if (!ACCEPTED_TYPES.includes(candidate.type)) {
      return "Unsupported file type. Please upload a PNG, JPG or JPEG image.";
    }
    if (candidate.size > MAX_FILE_SIZE_BYTES) {
      return "File is too large. Maximum size is 15 MB.";
    }
    return null;
  }, []);

  const acceptFile = useCallback(
    (candidate: File) => {
      const validationError = validate(candidate);
      if (validationError) {
        setError(validationError);
        return;
      }
      setError(null);
      setFile(candidate);
      setPreviewUrl((prev) => {
        if (prev) URL.revokeObjectURL(prev);
        return URL.createObjectURL(candidate);
      });
      onFileAccepted?.(candidate);
    },
    [onFileAccepted, validate]
  );

  const handleInputChange = useCallback(
    (event: React.ChangeEvent<HTMLInputElement>) => {
      const selected = event.target.files?.[0];
      if (selected) acceptFile(selected);
      event.target.value = "";
    },
    [acceptFile]
  );

  const handleDrop = useCallback(
    (event: React.DragEvent<HTMLElement>) => {
      event.preventDefault();
      event.stopPropagation();
      dragCounter.current = 0;
      setIsDragging(false);
      const dropped = event.dataTransfer.files?.[0];
      if (dropped) acceptFile(dropped);
    },
    [acceptFile]
  );

  const handleDragEnter = useCallback((event: React.DragEvent<HTMLElement>) => {
    event.preventDefault();
    event.stopPropagation();
    dragCounter.current += 1;
    setIsDragging(true);
  }, []);

  const handleDragLeave = useCallback((event: React.DragEvent<HTMLElement>) => {
    event.preventDefault();
    event.stopPropagation();
    dragCounter.current -= 1;
    if (dragCounter.current <= 0) {
      dragCounter.current = 0;
      setIsDragging(false);
    }
  }, []);

  const handleDragOver = useCallback((event: React.DragEvent<HTMLElement>) => {
    event.preventDefault();
    event.stopPropagation();
  }, []);

  const openBrowseDialog = useCallback(() => {
    inputRef.current?.click();
  }, []);

  const reset = useCallback(() => {
    setFile(null);
    setPreviewUrl((prev) => {
      if (prev) URL.revokeObjectURL(prev);
      return null;
    });
    setError(null);
    dragCounter.current = 0;
    setIsDragging(false);
  }, []);

  return {
    file,
    previewUrl,
    isDragging,
    error,
    inputRef,
    acceptedTypes: ACCEPTED_TYPES,
    openBrowseDialog,
    handleInputChange,
    handleDrop,
    handleDragEnter,
    handleDragLeave,
    handleDragOver,
    reset,
  };
}
