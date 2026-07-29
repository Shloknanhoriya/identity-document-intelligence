import { useState } from "react";
import { AnimatePresence, motion } from "framer-motion";
import { ChevronRight } from "lucide-react";
import { cn } from "@/lib/utils";

type JsonValue = string | number | boolean | null | JsonValue[] | { [key: string]: JsonValue };

interface JsonNodeProps {
  data: JsonValue;
  name?: string;
  depth?: number;
  isLast?: boolean;
  defaultCollapsed?: boolean;
}

function ValueSpan({ value }: { value: JsonValue }) {
  if (value === null) return <span className="text-muted-foreground">null</span>;
  if (typeof value === "string")
    return <span className="text-signal">&quot;{value}&quot;</span>;
  if (typeof value === "number") return <span className="text-accent">{value}</span>;
  if (typeof value === "boolean") return <span className="text-amber-400">{String(value)}</span>;
  return null;
}

export function JsonNode({ data, name, depth = 0, isLast = true, defaultCollapsed = false }: JsonNodeProps) {
  const [collapsed, setCollapsed] = useState(defaultCollapsed && depth > 0);
  const isObject = data !== null && typeof data === "object" && !Array.isArray(data);
  const isArray = Array.isArray(data);
  const isContainer = isObject || isArray;

  const entries: [string, JsonValue][] = isObject
    ? Object.entries(data as Record<string, JsonValue>)
    : isArray
      ? (data as JsonValue[]).map((v, i) => [String(i), v])
      : [];

  const openBracket = isArray ? "[" : "{";
  const closeBracket = isArray ? "]" : "}";
  const comma = isLast ? "" : ",";

  if (!isContainer) {
    return (
      <div className="whitespace-pre">
        {name !== undefined && <span className="text-muted-foreground">&quot;{name}&quot;: </span>}
        <ValueSpan value={data} />
        <span className="text-muted-foreground">{comma}</span>
      </div>
    );
  }

  return (
    <div>
      <button
        type="button"
        onClick={() => setCollapsed((c) => !c)}
        className="group inline-flex items-center gap-1 whitespace-pre rounded hover:bg-surface-raised"
      >
        <ChevronRight
          className={cn(
            "h-3 w-3 shrink-0 text-muted-foreground transition-transform",
            !collapsed && "rotate-90"
          )}
        />
        {name !== undefined && <span className="text-muted-foreground">&quot;{name}&quot;: </span>}
        <span className="text-foreground">{openBracket}</span>
        {collapsed && (
          <span className="text-muted-foreground/70">
            {" "}
            {entries.length} {entries.length === 1 ? "item" : "items"} {closeBracket}
            {comma}
          </span>
        )}
      </button>

      <AnimatePresence initial={false}>
        {!collapsed && (
          <motion.div
            initial={{ height: 0, opacity: 0 }}
            animate={{ height: "auto", opacity: 1 }}
            exit={{ height: 0, opacity: 0 }}
            transition={{ duration: 0.18, ease: "easeOut" }}
            className="overflow-hidden pl-4"
          >
            {entries.map(([key, value], i) => (
              <JsonNode
                key={key}
                name={isArray ? undefined : key}
                data={value}
                depth={depth + 1}
                isLast={i === entries.length - 1}
                defaultCollapsed={defaultCollapsed}
              />
            ))}
          </motion.div>
        )}
      </AnimatePresence>

      {!collapsed && (
        <div className="whitespace-pre">
          <span className="text-foreground">{closeBracket}</span>
          <span className="text-muted-foreground">{comma}</span>
        </div>
      )}
    </div>
  );
}

export type { JsonValue };
