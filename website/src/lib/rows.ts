// Row data for the index lists: small, serialisable, and safe to pass to client components (no content.json import).
export type SkillRowData = {
  slug: string; summary: string; riskTier: string; areas: { code: string; name: string }[]; countLabel: string; itemCount: number;
};
export type ItemRowData = {
  id: string; statement: string; tag: string; tagLabel: string; tier: string; phase: string; phaseName: string;
  area: string; skill: string;
};
