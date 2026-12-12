import type { NextConfig } from "next";

// Static export for GitHub Pages at https://gujurialekha.github.io/averforge/ (no server, no runtime API calls).
const config: NextConfig = {
  output: "export",
  basePath: "/averforge",
  trailingSlash: true,
  images: { unoptimized: true },
  reactStrictMode: true,
  poweredByHeader: false,
};

export default config;
