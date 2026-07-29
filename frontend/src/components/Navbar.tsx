import { Link, useLocation } from "react-router-dom";
import { motion } from "framer-motion";
import { Github, Info, ScanFace } from "lucide-react";
import { ThemeToggle } from "@/components/ThemeToggle";
import { Button, buttonVariants } from "@/components/ui/button";
import { cn } from "@/lib/utils";

interface NavbarProps {
  onAboutClick?: () => void;
  githubUrl?: string;
}

export function Navbar({ onAboutClick, githubUrl = "https://github.com" }: NavbarProps) {
  const location = useLocation();
  const isAppRoute = location.pathname.startsWith("/app");

  return (
    <motion.header
      initial={{ y: -24, opacity: 0 }}
      animate={{ y: 0, opacity: 1 }}
      transition={{ duration: 0.5, ease: "easeOut" }}
      className="sticky top-0 z-50 border-b border-border/70 bg-background/70 backdrop-blur-xl"
    >
      <div className="container flex h-16 items-center justify-between">
        <Link to="/" className="group flex items-center gap-2.5">
          <span className="flex h-8 w-8 items-center justify-center rounded-lg border border-accent/30 bg-accent/10 text-accent transition-transform group-hover:scale-105">
            <ScanFace className="h-4.5 w-4.5" />
          </span>
          <span className="font-display text-[15px] font-semibold tracking-tight">
            Identity Document Intelligence
          </span>
        </Link>

        <nav className="flex items-center gap-2">
          {!isAppRoute && (
            <Link
              to="/app"
              className={cn(buttonVariants({ variant: "ghost", size: "sm" }), "hidden sm:inline-flex")}
            >
              Launch App
            </Link>
          )}
          <Button
            variant="ghost"
            size="sm"
            onClick={onAboutClick}
            className="hidden items-center gap-1.5 sm:inline-flex"
          >
            <Info className="h-3.5 w-3.5" />
            About
          </Button>
          <a
            href={githubUrl}
            target="_blank"
            rel="noreferrer noopener"
            className={cn(buttonVariants({ variant: "secondary", size: "sm" }), "items-center gap-1.5")}
          >
            <Github className="h-3.5 w-3.5" />
            <span className="hidden sm:inline">GitHub</span>
          </a>
          <ThemeToggle />
        </nav>
      </div>
    </motion.header>
  );
}
