import { readFileSync } from "node:fs";
import path from "node:path";
import { docPages } from "@/lib/docs";

// The Markdown source of each docs page, served same-origin for "Copy page" and "Open as Markdown".
export const dynamic = "force-static";
export const dynamicParams = false;

const files = new Map(docPages.filter((d) => d.file).map((d) => [`${d.slug.join("/")}.md`, d.file!]));
export const generateStaticParams = () => [...files.keys()].map((k) => ({ slug: k.split("/") }));

export async function GET(_: Request, { params }: { params: Promise<{ slug: string[] }> }) {
  const file = files.get((await params).slug.join("/"));
  if (!file) return new Response("Not found", { status: 404 });
  return new Response(readFileSync(path.resolve(process.cwd(), "..", file), "utf8"), {
    headers: { "content-type": "text/markdown; charset=utf-8" },
  });
}
