import type { Metadata, Viewport } from "next";
import type { ReactNode } from "react";
import localFont from "next/font/local";
import "./globals.css";
import { SearchProvider } from "@/components/command-palette";
import { SiteFooter } from "@/components/site-footer";
import { SiteHeader } from "@/components/site-header";
import { THEME_SCRIPT } from "@/components/theme-toggle";
import { BASE, SITE_URL, counts, site } from "@/lib/content";

// Self-hosted, SIL OFL 1.1 (licences in public/fonts/). Archivo carries the weight and width axes in one file.
const archivo = localFont({
  src: "../../node_modules/@fontsource-variable/archivo/files/archivo-latin-wdth-normal.woff2",
  variable: "--font-archivo",
  weight: "100 900",
  display: "swap",
  declarations: [{ prop: "font-stretch", value: "62% 125%" }],
});
const jetbrains = localFont({
  src: "../../node_modules/@fontsource-variable/jetbrains-mono/files/jetbrains-mono-latin-wght-normal.woff2",
  variable: "--font-jetbrains",
  weight: "100 800",
  display: "swap",
  preload: false,
});

const DESCRIPTION = `${counts.skills} Agent Skills for Claude Code, Codex and any SKILL.md agent, built on one ${counts.items}-item engineering Blueprint. Every item has an ID, a phase and the sources behind it.`;

export const metadata: Metadata = {
  metadataBase: new URL(`${SITE_URL}/`),
  title: { default: "Averforge: plan, build, deploy and run a web app, with safety gates", template: "%s · Averforge" },
  description: DESCRIPTION,
  authors: [{ name: "Gujuri Alekha" }],
  alternates: { canonical: "./", types: { "text/plain": [{ url: `${BASE}/llms.txt`, title: "Averforge for LLMs" }] } },
  openGraph: {
    type: "website", siteName: "Averforge", locale: "en_US", description: DESCRIPTION,
    images: [{ url: `${SITE_URL}/img/og-image.png`, width: 1200, height: 630, alt: "Averforge" }],
  },
  twitter: { card: "summary_large_image", images: [`${SITE_URL}/img/og-image.png`] },
  icons: {
    icon: [{ url: `${BASE}/img/favicon.svg`, type: "image/svg+xml" }, { url: `${BASE}/img/favicon.ico`, sizes: "any" }],
    apple: `${BASE}/img/apple-touch-icon.png`,
  },
  manifest: `${BASE}/img/site.webmanifest`,
};

export const viewport: Viewport = {
  width: "device-width",
  initialScale: 1,
  colorScheme: "light dark",
};

export default function RootLayout({ children }: { children: ReactNode }) {
  return (
    <html lang="en" data-theme="light" className={`${archivo.variable} ${jetbrains.variable}`} suppressHydrationWarning>
      <head>
        {/* Applies the saved or system theme before first paint; scripts/csp.mjs allows it by hash. */}
        <script dangerouslySetInnerHTML={{ __html: THEME_SCRIPT }} />
      </head>
      <body className="flex min-h-dvh flex-col">
        <a href="#content" className="skip-link">
          Skip to content
        </a>
        <SearchProvider>
          <SiteHeader repo={site.repository} />
          <main id="content" tabIndex={-1} className="flex-1">{children}</main>
          <SiteFooter />
        </SearchProvider>
      </body>
    </html>
  );
}
