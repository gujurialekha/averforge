// The site's data: generated from the repository by scripts/content.py before every build. Server-side only.
import data from "@/generated/content.json";
import type { ItemRowData, SkillRowData } from "@/lib/rows";

export type Phase = { id: string; name: string; duration: string; goal: string; gate: string };
export type Skill = {
  slug: string; name: string; description: string; summary: string; useWhen: string; notFor: string;
  version: string; riskTier: string; reviewBy: string; license: string; compatibility: string;
  items: string[]; areas: string[]; references: string[]; body: string;
};
export type Item = {
  id: string; area: string; statement: string; tag: string; tier: string; phase: string;
  dependsOn: string[]; requiredBy: string[]; sources: number[]; skill: string;
};
export type Area = { code: string; name: string; owner: string; detailTitle: string; count: number };
export type Source = { n: number; text: string; url: string };
export type AgentIcon = { viewBox: string; fillRule: "evenodd" | "nonzero"; paths: string[] };
export type InstallAgent = { id: string; name: string; status: string; install: string; skills: string[]; hook: string; icon: AgentIcon | null };
export type InstallPanel = { id: string; agents: InstallAgent[] };
export type Release = { version: string; date: string; headings: string[] };

export const site = data as {
  version: string; repository: string; skills: Skill[]; items: Item[]; areas: Area[]; phases: Phase[];
  sources: Source[]; install: InstallPanel[]; releases: Release[]; agentCount: number; roleCount: number;
};

export const SITE_URL = "https://gujurialekha.github.io/averforge";
export const BASE = "/averforge";
export const REPO = site.repository;
export const blob = (path: string) => `${REPO}/blob/main/${path}`;

const bySkill = new Map(site.skills.map((s) => [s.slug, s]));
const byItem = new Map(site.items.map((i) => [i.id, i]));
const byArea = new Map(site.areas.map((a) => [a.code, a]));
const bySource = new Map(site.sources.map((s) => [s.n, s]));
const byPhase = new Map(site.phases.map((p) => [p.id, p]));

export const skill = (slug: string) => bySkill.get(slug);
export const item = (id: string) => byItem.get(id);
export const area = (code: string) => byArea.get(code);
export const source = (n: number) => bySource.get(n);
export const phase = (id: string) => byPhase.get(id);

/** "averforge-backend" -> "backend"; the coordinator keeps its name. */
export const shortName = (slug: string) => slug.replace(/^averforge-/, "");

/** Blueprint tags: M mandatory, S situational (mandatory once its trigger applies), O optional; "M / S" varies by tier. */
export const tagLabel = (tag: string) =>
  tag.includes("/") ? "Varies" : tag.startsWith("M") ? "Mandatory" : tag.startsWith("S") ? "Situational" : "Optional";

/** Coordinator and review skills own no items; they apply all of them. */
export const itemCountLabel = (s: Skill) =>
  s.items.length ? `${s.items.length} item${s.items.length === 1 ? "" : "s"}`
    : s.slug === "averforge" ? `All ${site.items.length} items` : `${s.references.length} checklists`;

export const counts = {
  skills: site.skills.length,
  items: site.items.length,
  areas: site.areas.length,
  phases: site.phases.length,
  sources: site.sources.length,
  agents: site.agentCount,
  roles: site.roleCount,
};

export const phaseItems = (id: string) => site.items.filter((i) => i.phase === id);
export const phaseSkills = (id: string) =>
  site.skills.filter((s) => s.items.some((i) => byItem.get(i)?.phase === id));

/** Reference document for an area's detail (skills/<owner>/references/<AREA>.md), when it exists. */
export const areaDoc = (code: string) => {
  const a = byArea.get(code);
  return a && bySkill.get(a.owner)?.references.includes(code) ? `/docs/skills/${a.owner}/${code}/` : undefined;
};

export const skillRow = (s: Skill): SkillRowData => ({
  slug: s.slug, summary: s.summary, riskTier: s.riskTier, countLabel: itemCountLabel(s), itemCount: s.items.length,
  areas: s.areas.map((code) => ({ code, name: byArea.get(code)?.name ?? code })),
});
export const itemRow = (i: Item): ItemRowData => ({
  id: i.id, statement: i.statement, tag: i.tag, tagLabel: tagLabel(i.tag), tier: i.tier, phase: i.phase,
  phaseName: byPhase.get(i.phase)?.name ?? "", area: i.area, skill: i.skill,
});

/** Everything the directory needs, as small row data plus the facet options in display order. */
export const directoryProps = () => ({
  skills: site.skills.map(skillRow),
  items: site.items.map(itemRow),
  facets: {
    skill: site.skills.map((s) => ({ value: s.slug, label: s.slug })),
    area: site.areas.map((a) => ({ value: a.code, label: `${a.code} · ${a.name}` })),
    phase: site.phases.map((p) => ({ value: p.id, label: `${p.id} ${p.name}` })),
    tier: [{ value: "MVP", label: "MVP" }, { value: "ENT", label: "Enterprise" }],
    tag: ["Mandatory", "Situational", "Optional", "Varies"].map((t) => ({ value: t, label: t })),
    risk: ["high", "medium", "low"].map((t) => ({ value: t, label: t[0].toUpperCase() + t.slice(1) })),
  },
});
