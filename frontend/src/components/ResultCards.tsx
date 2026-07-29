import { motion } from "framer-motion";
import {
  BadgeCheck,
  CalendarDays,
  Hash,
  IdCard,
  MapPin,
  ShieldQuestion,
  type LucideIcon,
} from "lucide-react";

import { CopyButton } from "@/components/CopyButton";
import { Badge } from "@/components/ui/badge";
import { Card } from "@/components/ui/card";
import { toLabel } from "@/lib/utils";

interface Entity {
  text: string;
  confidence: number;
}

interface ResultCardsProps {
  structured: Record<string, Entity[]>;
  entities?: unknown[];
}

const FIELD_ICON: Record<string, LucideIcon> = {
  name: IdCard,
  date_of_birth: CalendarDays,
  document_number: Hash,
  expiry: CalendarDays,
  address: MapPin,
};

export function ResultCards({ structured }: ResultCardsProps) {
  const entries = Object.entries(structured);

  if (entries.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center gap-2 rounded-xl border border-dashed border-border py-12 text-center text-sm text-muted-foreground">
        <ShieldQuestion className="h-5 w-5" />
        No structured fields were returned.
      </div>
    );
  }

  return (
    <div className="grid gap-4">
      {entries.map(([field, values], index) => {
        const Icon = FIELD_ICON[field] ?? BadgeCheck;

        return (
          <motion.div
            key={field}
            initial={{ opacity: 0, y: 10 }}
            animate={{ opacity: 1, y: 0 }}
            transition={{ delay: index * 0.05 }}
          >
            <Card className="p-4">
              <div className="flex items-center gap-2 mb-4">
                <Icon className="h-4 w-4 text-primary" />
                <h3 className="font-semibold">{toLabel(field)}</h3>
              </div>

              <div className="space-y-3">
                {values.map((item, idx) => (
                  <div
                    key={idx}
                    className="flex items-center justify-between rounded-lg border p-3"
                  >
                    <div>
                      <p className="font-medium">{item.text}</p>

                      <Badge className="mt-2">
                        {(item.confidence * 100).toFixed(1)}%
                      </Badge>
                    </div>

                    <CopyButton
                      value={item.text}
                      label={`Copy ${field}`}
                    />
                  </div>
                ))}
              </div>
            </Card>
          </motion.div>
        );
      })}
    </div>
  );
}