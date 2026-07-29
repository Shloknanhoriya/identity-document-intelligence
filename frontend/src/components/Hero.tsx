import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import { ArrowRight, ScanLine } from "lucide-react";
import { ParticleField } from "@/components/ParticleField";
import { buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

const PIPELINE = ["Perspective Correction", "EasyOCR", "LayoutLMv3", "Entity Extraction"];

export function Hero() {
  return (
    <section className="relative overflow-hidden border-b border-border/60">
      <ParticleField />
      <div className="container relative flex flex-col items-center py-28 text-center sm:py-36">
        <motion.div
          initial={{ opacity: 0, y: 10 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.5 }}
          className="mb-6 inline-flex items-center gap-2 rounded-full border border-border bg-surface/80 px-3.5 py-1.5 text-xs font-medium text-muted-foreground backdrop-blur"
        >
          <ScanLine className="h-3.5 w-3.5 text-signal" />
          Document-aware AI · Vision + Language
        </motion.div>

        <motion.h1
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.05, ease: [0.16, 1, 0.3, 1] }}
          className="max-w-3xl font-display text-4xl font-semibold leading-[1.08] tracking-tight sm:text-6xl"
        >
          Identity Document <span className="text-gradient">Intelligence</span>
        </motion.h1>

        <motion.p
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.15, ease: [0.16, 1, 0.3, 1] }}
          className="mt-6 max-w-xl text-balance text-base text-muted-foreground sm:text-lg"
        >
          AI-powered identity document understanding using EasyOCR + LayoutLMv3 — turning a photo
          of an ID into clean, structured JSON in seconds.
        </motion.p>

        <motion.div
          initial={{ opacity: 0, y: 16 }}
          animate={{ opacity: 1, y: 0 }}
          transition={{ duration: 0.6, delay: 0.25, ease: [0.16, 1, 0.3, 1] }}
          className="mt-10 flex flex-col items-center gap-4 sm:flex-row"
        >
          <Link
            to="/app"
            className={cn(buttonVariants({ size: "lg" }), "group gap-2.5")}
          >
            Try Demo
            <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
          </Link>
          <a
            href="#pipeline"
            className={cn(buttonVariants({ variant: "outline", size: "lg" }))}
          >
            See how it works
          </a>
        </motion.div>

        <motion.div
          id="pipeline"
          initial={{ opacity: 0 }}
          animate={{ opacity: 1 }}
          transition={{ duration: 0.6, delay: 0.4 }}
          className="mt-16 flex flex-wrap items-center justify-center gap-2.5"
        >
          {PIPELINE.map((step, i) => (
            <div key={step} className="flex items-center gap-2.5">
              <span className="rounded-full border border-border bg-surface/70 px-3.5 py-1.5 text-xs font-medium text-muted-foreground backdrop-blur">
                {step}
              </span>
              {i < PIPELINE.length - 1 && (
                <ArrowRight className="h-3.5 w-3.5 text-muted-foreground/50" />
              )}
            </div>
          ))}
        </motion.div>
      </div>
    </section>
  );
}
