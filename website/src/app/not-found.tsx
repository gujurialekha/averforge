import Link from "next/link";
import { HeroSearch } from "@/components/command-palette";
import { counts, site } from "@/lib/content";

export default function NotFound() {
  return (
    <div className="container-page max-w-[48rem] space-y-6 py-20">
      <p className="overline">404</p>
      <h1 className="type-display text-4xl">There is no page at this address.</h1>
      <p className="text-lg text-muted-foreground">It may have moved in v{site.version}. Search for it, or start from the skills.</p>
      <HeroSearch id="not-found-search" placeholder={`Search ${counts.skills} skills and ${counts.items} items`} />
      <p className="flex flex-wrap gap-x-6 gap-y-2">
        <Link className="link" href="/skills/">Go to the skills</Link>
        <Link className="link" href="/blueprint/">Browse the Blueprint</Link>
        <Link className="link" href="/docs/">Read the docs</Link>
      </p>
    </div>
  );
}
