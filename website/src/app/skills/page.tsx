import type { Metadata } from "next";
import { Directory } from "@/components/directory";
import { PageHead } from "@/components/page-head";
import { counts, directoryProps } from "@/lib/content";

export const metadata: Metadata = {
  title: "Skills",
  description: `The ${counts.skills} Averforge skills and the ${counts.items} Blueprint items they own, searchable and filterable by phase, area and tier.`,
};

export default function SkillsPage() {
  return (
    <div className="container-wide pb-20">
      <PageHead trail={[{ href: "/", label: "Home" }, { label: "Skills" }]} title="Skills"
        lead={`Search the ${counts.skills} skills and filter them by area and review tier. Tick "Blueprint items" to search the ${counts.items} items too, by phase, tier and requirement.`} />
      <Directory {...directoryProps()} defaultType="skill" />
    </div>
  );
}
