"use client";

import { useState } from "react";
import { Pause, Play } from "lucide-react";
import { Button } from "@/components/ui/button";

/** Pauses and resumes the looping animation in the element `target` (WCAG 2.2.2: moving content can be paused). */
export function PauseToggle({ target }: { target: string }) {
  const [paused, setPaused] = useState(false);
  const toggle = () => {
    const el = document.getElementById(target);
    if (!el) return;
    if (paused) delete el.dataset.paused;
    else el.dataset.paused = "";
    setPaused(!paused);
  };
  return (
    <Button variant="outline" size="sm" onClick={toggle} aria-controls={target}>
      {paused ? <Play aria-hidden="true" /> : <Pause aria-hidden="true" />}
      {paused ? "Play" : "Pause"}
    </Button>
  );
}
