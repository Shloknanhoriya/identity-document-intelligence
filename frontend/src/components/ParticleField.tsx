import { useMemo } from "react";
import { motion } from "framer-motion";

interface Particle {
  id: number;
  x: number;
  y: number;
  size: number;
  duration: number;
  delay: number;
  tone: "accent" | "signal" | "muted";
}

function generateParticles(count: number): Particle[] {
  const tones: Particle["tone"][] = ["accent", "signal", "muted"];
  return Array.from({ length: count }, (_, id) => ({
    id,
    x: Math.random() * 100,
    y: Math.random() * 100,
    size: 2 + Math.random() * 3,
    duration: 6 + Math.random() * 8,
    delay: Math.random() * 5,
    tone: tones[id % tones.length],
  }));
}

const toneClass: Record<Particle["tone"], string> = {
  accent: "bg-accent shadow-[0_0_8px_2px_hsl(var(--accent)/0.6)]",
  signal: "bg-signal shadow-[0_0_8px_2px_hsl(var(--signal)/0.5)]",
  muted: "bg-muted-foreground/50",
};

/** Subtle floating particles + grid, evoking an AI vision system scanning a document. */
export function ParticleField({ count = 34 }: { count?: number }) {
  const particles = useMemo(() => generateParticles(count), [count]);

  return (
    <div className="pointer-events-none absolute inset-0 overflow-hidden">
      <div className="absolute inset-0 bg-grid-pattern bg-grid grid-mask opacity-40" />
      {particles.map((p) => (
        <motion.span
          key={p.id}
          className={`absolute rounded-full ${toneClass[p.tone]}`}
          style={{
            left: `${p.x}%`,
            top: `${p.y}%`,
            width: p.size,
            height: p.size,
          }}
          animate={{
            y: [0, -22, 0],
            opacity: [0.15, 0.85, 0.15],
          }}
          transition={{
            duration: p.duration,
            delay: p.delay,
            repeat: Infinity,
            ease: "easeInOut",
          }}
        />
      ))}
    </div>
  );
}
