import { motion } from "framer-motion";
import { Cpu, Gauge, ListChecks, Timer, type LucideIcon } from "lucide-react";
import { Card, CardContent, CardHeader, CardTitle } from "@/components/ui/card";
import { formatConfidence, formatDuration } from "@/lib/utils";

interface StatsCardProps {
  processingTime: number;
  ocrWordCount: number;
  entityCount: number;
  averageConfidence: number;
  model?: string;
}

interface Stat {
  label: string;
  value: string;
  icon: LucideIcon;
}

export function StatsCard({
  processingTime,
  ocrWordCount,
  entityCount,
  averageConfidence,
  model = "LayoutLMv3",
}: StatsCardProps) {
  const stats: Stat[] = [
    { label: "Processing Time", value: processingTime ? formatDuration(processingTime) : "N/A", icon: Timer },
    { label: "OCR Words", value: String(ocrWordCount), icon: ListChecks },
    { label: "Entities Found", value: String(entityCount), icon: Gauge },
    { label: "Avg. Confidence", value: formatConfidence(averageConfidence), icon: Gauge },
  ];

  return (
    <Card>
      <CardHeader className="flex-row items-center justify-between space-y-0 pb-2">
        <CardTitle className="text-sm text-muted-foreground">Run Statistics</CardTitle>
        <span className="inline-flex items-center gap-1.5 rounded-full border border-accent/25 bg-accent/10 px-2.5 py-1 text-[11px] font-medium text-accent">
          <Cpu className="h-3 w-3" />
          {model}
        </span>
      </CardHeader>
      <CardContent className="grid grid-cols-2 gap-3 sm:grid-cols-4">
        {stats.map((stat, i) => (
          <motion.div
            key={stat.label}
            initial={{ opacity: 0, y: 8 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ duration: 0.3, delay: i * 0.05 }}
            className="flex flex-col gap-1.5 rounded-lg border border-border bg-surface-raised p-3"
          >
            <stat.icon className="h-3.5 w-3.5 text-muted-foreground" />
            <span className="mono-tabular text-lg font-semibold text-foreground">{stat.value}</span>
            <span className="text-[11px] text-muted-foreground">{stat.label}</span>
          </motion.div>
        ))}
      </CardContent>
    </Card>
  );
}
