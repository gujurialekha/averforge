import type { Metadata } from "next";
import { content } from "@/content/html";

export const metadata: Metadata = {
  title: "Page not found · Averforge",
  description: "The requested page on the Averforge site was not found.",
};

export default function NotFound() {
  return <div className="page" dangerouslySetInnerHTML={{ __html: content("not-found.html") }} />;
}
