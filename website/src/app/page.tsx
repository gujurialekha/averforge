import type { Metadata } from "next";
import Script from "next/script";
import { content } from "@/content/html";
import jsonld from "@/content/jsonld.json";
import { BASE } from "@/site";

// Only the landing page is indexable; the 404 gets Next's own noindex.
export const metadata: Metadata = {
  robots: "index, follow, max-image-preview:large, max-snippet:-1, max-video-preview:-1",
};

export default function Landing() {
  return (
    <>
      {jsonld.map((block, i) => (
        <script key={i} type="application/ld+json" dangerouslySetInnerHTML={{ __html: JSON.stringify(block) }} />
      ))}
      <div className="page" dangerouslySetInnerHTML={{ __html: content("landing.html") }} />
      <Script src={`${BASE}/app.js`} strategy="afterInteractive" />
    </>
  );
}
