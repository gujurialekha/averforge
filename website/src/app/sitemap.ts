import type { MetadataRoute } from "next";
import { SITE_URL, site } from "@/lib/content";
import { docHref, docPages } from "@/lib/docs";

export const dynamic = "force-static";

export default function sitemap(): MetadataRoute.Sitemap {
  const paths = ["/", "/skills/", "/blueprint/", "/collections/",
    ...site.skills.map((s) => `/skills/${s.slug}/`), ...site.items.map((i) => `/blueprint/${i.id}/`), ...docPages.map((d) => docHref(d.slug))];
  return paths.map((p) => ({ url: `${SITE_URL}${p}` }));
}
