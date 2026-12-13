import type { Metadata } from "next";
import Link from "next/link";
import { Hallmark } from "@/components/hallmark";
import { Directory } from "@/components/directory";
import { PageHead } from "@/components/page-head";
import { counts, directoryProps, site } from "@/lib/content";

export const metadata: Metadata = {
  title: "Blueprint",
  description: `All ${counts.items} Averforge Blueprint items across ${counts.areas} areas and ${counts.phases} phases, each with an ID, a requirement level, a tier and its sources.`,
};

export default function BlueprintPage() {
  return (
    <div className="container-wide pb-20">
      <PageHead trail={[{ href: "/", label: "Home" }, { label: "Blueprint" }]} title="The Blueprint"
        lead={<>{counts.items} items across {counts.areas} areas and {counts.phases} phases, from discovery to operations. Each one names the skill that owns it and the <Link className="link" href="/docs/sources/">sources</Link> behind it.</>} />
      <Directory {...directoryProps()} defaultType="item" />
      <section id="areas" aria-labelledby="areas-title" className="mt-20 border-t border-border pt-10">
        <h2 id="areas-title" className="type-display mb-6 text-3xl">The {counts.areas} areas</h2>
        <div className="overflow-x-auto" role="region" aria-label="Areas table" tabIndex={0}>
          <table className="w-full min-w-[36rem] text-sm">
            <thead>
              <tr className="border-b border-border-strong text-left">
                <th scope="col" className="overline py-2 pr-4 font-normal">Code</th>
                <th scope="col" className="overline py-2 pr-4 font-normal">Area</th>
                <th scope="col" className="overline py-2 pr-4 font-normal">Owned by</th>
                <th scope="col" className="overline py-2 text-right font-normal">Items</th>
              </tr>
            </thead>
            <tbody>
              {site.areas.map((a) => (
                <tr key={a.code} className="border-b border-border">
                  <td className="py-2.5 pr-4"><Hallmark href={`/blueprint/?area=${a.code}`} label={`${a.name} items`} className="min-w-12 justify-center">{a.code}</Hallmark></td>
                  <td className="py-2.5 pr-4">{a.name}</td>
                  <td className="py-2.5 pr-4"><Link className="inline-flex min-h-6 items-center underline decoration-border-strong underline-offset-4 hover:text-primary hover:decoration-current" href={`/skills/${a.owner}/`}>{a.owner}</Link></td>
                  <td className="py-2.5 text-right tabular-nums">{a.count}</td>
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      </section>
    </div>
  );
}
