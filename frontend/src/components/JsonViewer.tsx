import { Download } from "lucide-react";
import { CopyButton } from "@/components/CopyButton";
import { JsonNode, type JsonValue } from "@/components/JsonNode";

interface JsonViewerProps {
  data: JsonValue;
  fileName?: string;
}

export function JsonViewer({ data, fileName = "extraction-result.json" }: JsonViewerProps) {
  const jsonString = JSON.stringify(data, null, 2);

  function handleDownload() {
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = fileName;
    document.body.appendChild(link);
    link.click();
    document.body.removeChild(link);
    URL.revokeObjectURL(url);
  }

  return (
    <div className="overflow-hidden rounded-xl border border-border bg-surface-raised">
      <div className="flex items-center justify-between border-b border-border px-4 py-2.5">
        <div className="flex items-center gap-1.5">
          <span className="h-2.5 w-2.5 rounded-full bg-danger/70" />
          <span className="h-2.5 w-2.5 rounded-full bg-amber-500/70" />
          <span className="h-2.5 w-2.5 rounded-full bg-signal/70" />
          <span className="ml-2 text-xs text-muted-foreground">{fileName}</span>
        </div>
        <div className="flex items-center gap-2">
          <CopyButton value={jsonString} label="Copy JSON" />
          <button
            type="button"
            onClick={handleDownload}
            aria-label="Download JSON"
            title="Download JSON"
            className="inline-flex h-7 w-7 items-center justify-center rounded-md border border-border bg-surface text-muted-foreground transition-colors hover:border-accent/50 hover:text-accent"
          >
            <Download className="h-3.5 w-3.5" />
          </button>
        </div>
      </div>
      <div className="max-h-[420px] overflow-auto p-4 font-mono text-[13px] leading-relaxed">
        <JsonNode data={data} />
      </div>
    </div>
  );
}
