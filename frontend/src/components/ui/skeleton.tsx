import { cn } from "@/lib/utils";

function Skeleton({ className, ...props }: React.HTMLAttributes<HTMLDivElement>) {
  return (
    <div
      className={cn(
        "animate-shimmer rounded-lg bg-surface-raised bg-shimmer bg-[length:200%_100%]",
        className
      )}
      {...props}
    />
  );
}

export { Skeleton };
