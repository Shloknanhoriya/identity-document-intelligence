import { Link } from "react-router-dom";
import { motion } from "framer-motion";
import {
  ArrowRight,
  Braces,
  Cpu,
  Crop,
  FileJson,
  Layers,
  Rocket,
  ScanText,
  ShieldCheck,
  Sparkles,
  UploadCloud,
  type LucideIcon,
} from "lucide-react";
import { Hero } from "@/components/Hero";
import { Badge } from "@/components/ui/badge";
import { buttonVariants } from "@/components/ui/button";
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card";
import { cn } from "@/lib/utils";

interface PipelineStage {
  icon: LucideIcon;
  title: string;
  description: string;
}

const PIPELINE_STAGES: PipelineStage[] = [
  {
    icon: UploadCloud,
    title: "Upload",
    description: "Drop in a photo of any identity document — PNG, JPG or JPEG.",
  },
  {
    icon: Crop,
    title: "Perspective Correction",
    description: "Detects document edges and de-skews the capture into a flat, top-down crop.",
  },
  {
    icon: ScanText,
    title: "EasyOCR",
    description: "Reads every visible word along with its position on the page.",
  },
  {
    icon: Layers,
    title: "LayoutLMv3",
    description: "Fuses text, layout and vision embeddings to understand document structure.",
  },
  {
    icon: Sparkles,
    title: "Entity Extraction",
    description: "Classifies tokens into identity fields with per-field confidence scores.",
  },
  {
    icon: FileJson,
    title: "Structured JSON",
    description: "Clean, normalized output ready to drop into any downstream system.",
  },
];

interface Feature {
  icon: LucideIcon;
  title: string;
  description: string;
}

const FEATURES: Feature[] = [
  {
    icon: Crop,
    title: "Perspective Correction",
    description: "Automatically detects and flattens angled or tilted document captures.",
  },
  {
    icon: ScanText,
    title: "OCR",
    description: "High-accuracy text extraction with EasyOCR, word-level and position-aware.",
  },
  {
    icon: Layers,
    title: "Layout Understanding",
    description: "LayoutLMv3 reads text, layout and vision together — not just characters.",
  },
  {
    icon: Sparkles,
    title: "Entity Extraction",
    description: "Classifies extracted tokens into normalized identity fields automatically.",
  },
  {
    icon: Cpu,
    title: "FastAPI Backend",
    description: "A lean, high-throughput Python backend serving the full inference pipeline.",
  },
  {
    icon: ShieldCheck,
    title: "Production Ready",
    description: "Built for accuracy, robustness, latency and cost — not just a notebook demo.",
  },
];

const TECH_STACK = ["React", "FastAPI", "PyTorch", "EasyOCR", "LayoutLMv3", "TailwindCSS", "TypeScript"];

export function LandingPage() {
  return (
    <div className="flex flex-col">
      <Hero />

      {/* Pipeline */}
      <section className="border-t border-border/60 bg-surface/30">
        <div className="container py-24">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-80px" }}
            transition={{ duration: 0.5 }}
            className="mx-auto mb-16 max-w-xl text-center"
          >
            <Badge variant="signal" className="mb-4">
              <Rocket className="h-3 w-3" />
              End-to-end pipeline
            </Badge>
            <h2 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">
              From raw photo to structured JSON
            </h2>
            <p className="mt-3 text-sm text-muted-foreground sm:text-base">
              Six stages, one request. Every step is visible and auditable.
            </p>
          </motion.div>

          <div className="relative mx-auto flex max-w-xl flex-col">
            <span
              aria-hidden
              className="absolute left-6 top-6 bottom-6 w-px bg-gradient-to-b from-accent/60 via-border to-signal/60 sm:left-7"
            />

            {PIPELINE_STAGES.map((stage, i) => (
              <motion.div
                key={stage.title}
                initial={{ opacity: 0, x: -16 }}
                whileInView={{ opacity: 1, x: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.45, delay: i * 0.08, ease: "easeOut" }}
                className="relative flex items-start gap-5 pb-10 last:pb-0"
              >
                <motion.span
                  initial={{ scale: 0.6, opacity: 0 }}
                  whileInView={{ scale: 1, opacity: 1 }}
                  viewport={{ once: true, margin: "-60px" }}
                  transition={{ duration: 0.4, delay: i * 0.08 + 0.1, ease: "backOut" }}
                  className={cn(
                    "relative z-10 flex h-12 w-12 shrink-0 items-center justify-center rounded-2xl border shadow-soft sm:h-14 sm:w-14",
                    i === PIPELINE_STAGES.length - 1
                      ? "border-signal/40 bg-signal/10 text-signal"
                      : "border-accent/30 bg-accent/10 text-accent"
                  )}
                >
                  <stage.icon className="h-5 w-5 sm:h-6 sm:w-6" />
                </motion.span>

                <div className="flex flex-col gap-1 pt-1.5 sm:pt-2.5">
                  <span className="text-[11px] font-medium uppercase tracking-wider text-muted-foreground">
                    Stage {String(i + 1).padStart(2, "0")}
                  </span>
                  <h3 className="font-display text-base font-semibold text-foreground sm:text-lg">
                    {stage.title}
                  </h3>
                  <p className="max-w-sm text-sm text-muted-foreground">{stage.description}</p>
                </div>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Features */}
      <section className="border-t border-border/60">
        <div className="container py-24">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-80px" }}
            transition={{ duration: 0.5 }}
            className="mx-auto mb-14 max-w-xl text-center"
          >
            <h2 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">
              Built for real documents, not clean demos
            </h2>
            <p className="mt-3 text-sm text-muted-foreground sm:text-base">
              Every stage of the pipeline is a first-class capability, not an afterthought.
            </p>
          </motion.div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
            {FEATURES.map((feature, i) => (
              <motion.div
                key={feature.title}
                initial={{ opacity: 0, y: 16 }}
                whileInView={{ opacity: 1, y: 0 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.45, delay: i * 0.06, ease: "easeOut" }}
              >
                <Card className="group h-full transition-colors hover:border-accent/40">
                  <CardHeader>
                    <span className="flex h-10 w-10 items-center justify-center rounded-xl border border-accent/30 bg-accent/10 text-accent transition-transform group-hover:scale-105">
                      <feature.icon className="h-5 w-5" />
                    </span>
                    <CardTitle className="pt-3 text-base">{feature.title}</CardTitle>
                    <CardDescription>{feature.description}</CardDescription>
                  </CardHeader>
                  <CardContent />
                </Card>
              </motion.div>
            ))}
          </div>
        </div>
      </section>

      {/* Tech Stack */}
      <section className="border-t border-border/60 bg-surface/30">
        <div className="container py-20">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-80px" }}
            transition={{ duration: 0.5 }}
            className="mx-auto mb-10 max-w-xl text-center"
          >
            <h2 className="font-display text-2xl font-semibold tracking-tight sm:text-3xl">
              Powered by
            </h2>
            <p className="mt-3 text-sm text-muted-foreground sm:text-base">
              A production-grade stack across vision, language and infrastructure.
            </p>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.5, delay: 0.1 }}
            className="flex flex-wrap items-center justify-center gap-3"
          >
            {TECH_STACK.map((tech, i) => (
              <motion.div
                key={tech}
                initial={{ opacity: 0, scale: 0.9 }}
                whileInView={{ opacity: 1, scale: 1 }}
                viewport={{ once: true, margin: "-60px" }}
                transition={{ duration: 0.3, delay: i * 0.05 }}
              >
                <Badge variant="outline" className="px-4 py-1.5 text-sm">
                  {tech}
                </Badge>
              </motion.div>
            ))}
          </motion.div>
        </div>
      </section>

      {/* CTA */}
      <section className="border-t border-border/60">
        <div className="container flex flex-col items-center gap-6 py-24 text-center">
          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.5 }}
            className="flex flex-col items-center gap-3"
          >
            <Braces className="h-6 w-6 text-accent" />
            <h2 className="max-w-lg font-display text-2xl font-semibold tracking-tight sm:text-3xl">
              Upload an ID. Get structured data back in seconds.
            </h2>
          </motion.div>

          <motion.div
            initial={{ opacity: 0, y: 12 }}
            whileInView={{ opacity: 1, y: 0 }}
            viewport={{ once: true, margin: "-60px" }}
            transition={{ duration: 0.5, delay: 0.1 }}
          >
            <Link to="/app" className={cn(buttonVariants({ size: "lg" }), "group gap-2.5 px-10")}>
              Analyze Document
              <ArrowRight className="h-4 w-4 transition-transform group-hover:translate-x-0.5" />
            </Link>
          </motion.div>
        </div>
      </section>
    </div>
  );
}