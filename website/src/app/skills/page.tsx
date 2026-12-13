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
        lead={`Search the ${counts.skills} skills and the ${counts.items} Blueprint items. Filter by phase, area and tier; tick "Blueprint items" to see both.`} />
      <Directory {...directoryProps()} defaultType="skill" />
    </div>
  );
}
