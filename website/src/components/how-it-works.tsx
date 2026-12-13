import { readFileSync } from "node:fs";
import path from "node:path";
import { PauseToggle } from "@/components/pause-toggle";
import story from "@/content/how-it-works.json";

// The animated SVGs are drawn at build time by scripts/how-it-works-svg.mjs from src/content/how-it-works.json and
// inlined here, so they take the site's theme colours. Wide from 48rem up; the tall one (captions under the stage) on
// phones. They loop on their own; the button pauses them.
const svg = (name: string) => readFileSync(path.join(process.cwd(), "src/generated", `how-it-works-${name}.svg`), "utf8");

type Step = { from?: string; to?: string; label?: string; gate?: string };
const short = (id: string) => (id === "you" ? "you" : id === "averforge" ? "coordinator" : id.replace(/^averforge-/, ""));
const stepText = (s: Step) => (s.gate ? `Gate: ${s.gate}` : `${short(s.from!)} → ${short(s.to!)}: ${s.label}`);

export function HowItWorks({ id }: { id: string }) {
  return (
    <figure className="space-y-3">
      <div id={id} className="hw-art overflow-hidden rounded-lg border border-border">
        <div className="hidden md:block" dangerouslySetInnerHTML={{ __html: svg("wide") }} />
        <div className="md:hidden" dangerouslySetInnerHTML={{ __html: svg("tall") }} />
      </div>
      <figcaption className="flex flex-wrap items-center justify-between gap-3 text-sm text-muted-foreground">
        <span>{story.note}</span>
        <PauseToggle target={id} />
      </figcaption>
    </figure>
  );
}

/** Every scene as text, step by step: the equivalent of the animation. */
export function HowItWorksTranscript() {
  return (
    <ol className="space-y-5">
      {story.scenes.map((s, n) => (
        <li key={s.id} className="grid gap-1 sm:grid-cols-[3rem_1fr]">
          <span className="font-mono text-sm text-muted-foreground tabular-nums">{String(n + 1).padStart(2, "0")}</span>
          <div className="space-y-1">
            <p className="font-semibold">{s.title}</p>
            <p className="text-muted-foreground">{s.caption}</p>
            <ol className="list-inside list-decimal font-mono text-sm text-muted-foreground">
              {(s.steps as Step[]).map((step, k) => <li key={k}>{stepText(step)}</li>)}
            </ol>
          </div>
        </li>
      ))}
    </ol>
  );
}
