import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";

import { BASE } from "@/site";
const SITE = "https://gujurialekha.github.io/averforge/";
const TITLE = "Averforge — AI Engineering Kit & Claude Code Plugin";
const SHARE =
  "Open-source Claude Code plugin and 11 Agent Skills that plan, build, review, secure, and verify software from idea to production.";

export const metadata: Metadata = {
  metadataBase: new URL(SITE),
  title: TITLE,
  description:
    "Open-source Claude Code plugin & 11 Agent Skills for full-stack and SaaS apps: specialist roles, blind code & security review, and verified evidence.",
  authors: [{ name: "Gujuri Alekha" }],
  alternates: { canonical: SITE, types: { "text/plain": [{ url: `${BASE}/llms.txt`, title: "Averforge LLM Index" }] } },
  openGraph: {
    type: "website",
    siteName: "Averforge",
    locale: "en_US",
    title: TITLE,
    description: SHARE,
    url: SITE,
    images: [
      {
        url: `${SITE}img/og-image.png`,
        width: 1200,
        height: 630,
        alt: "Averforge: Idea to production, proven. AI engineering kit with 11 Agent Skills, 10 specialist roles, and verified evidence gates.",
      },
    ],
  },
  twitter: { card: "summary_large_image", title: TITLE, description: SHARE, images: [`${SITE}img/og-image.png`] },
  icons: {
    icon: [
      { url: `${BASE}/img/favicon.svg`, type: "image/svg+xml" },
      { url: `${BASE}/img/favicon.ico`, sizes: "any" },
    ],
    apple: `${BASE}/img/apple-touch-icon.png`,
  },
  manifest: `${BASE}/img/site.webmanifest`,
};

export const viewport: Viewport = { themeColor: "#1C1A17", colorScheme: "dark" };

// The Content-Security-Policy meta tag is added after the build (scripts/csp.mjs), with each page's script hashes.
export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en">
      <head>
        <link rel="stylesheet" href={`${BASE}/styles.css`} />
      </head>
      <body>{children}</body>
    </html>
  );
}
