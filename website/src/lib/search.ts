// Search scoring for the command palette: exact ID, then ID or title prefix, then every word present.
export type Entry = { type: "Skill" | "Item" | "Doc"; title: string; href: string; id?: string; meta?: string };

function score(e: Entry, q: string, words: string[]) {
  const id = e.id?.toLowerCase() ?? "";
  const title = e.title.toLowerCase();
  if (id && id === q) return 100;
  if (id && id.startsWith(q)) return 80;
  if (title.startsWith(q)) return 60;
  const hay = `${id} ${title} ${e.meta?.toLowerCase() ?? ""}`;
  return words.every((w) => hay.includes(w)) ? 40 - Math.min(title.indexOf(words[0]), 30) / 10 : 0;
}

export function search(entries: Entry[], query: string) {
  const q = query.trim().toLowerCase();
  if (!q) return [];
  const words = q.split(/\s+/);
  return entries.map((e) => ({ e, s: score(e, q, words) })).filter((r) => r.s > 0).sort((a, b) => b.s - a.s).map((r) => r.e);
}

