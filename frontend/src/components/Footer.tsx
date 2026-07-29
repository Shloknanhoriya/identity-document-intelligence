import { Github, ScanFace } from "lucide-react";

const STACK = ["React", "FastAPI", "EasyOCR", "LayoutLMv3", "PyTorch"];

export function Footer() {
  return (
    <footer className="border-t border-border/70 bg-background/60">
      <div className="container flex flex-col items-center gap-6 py-10 sm:flex-row sm:justify-between">
        <div className="flex items-center gap-2 text-sm text-muted-foreground">
          <ScanFace className="h-4 w-4 text-accent" />
          <span>Identity Document Intelligence</span>
        </div>

        <div className="flex flex-wrap items-center justify-center gap-2">
          <span className="text-xs text-muted-foreground">Built with</span>
          {STACK.map((tech) => (
            <span
              key={tech}
              className="rounded-full border border-border bg-surface-raised px-2.5 py-1 text-[11px] font-medium text-muted-foreground"
            >
              {tech}
            </span>
          ))}
        </div>

        <a
          href="https://github.com"
          target="_blank"
          rel="noreferrer noopener"
          className="flex items-center gap-1.5 text-xs text-muted-foreground transition-colors hover:text-accent"
        >
          <Github className="h-3.5 w-3.5" />
          Source
        </a>
      </div>
    </footer>
  );
}
