import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  output: "standalone",
  // NEXT_PUBLIC_* vars are embedded at build time.
  // Pass them via Docker build-args or runtime env — do NOT interpolate
  // them inside next.config.ts itself (they're undefined in the builder stage).
};

export default nextConfig;
