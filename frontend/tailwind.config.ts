const config = {
  content: ["./src/**/*.{js,ts,jsx,tsx,mdx}"],
  theme: {
    extend: {
      colors: {
        cream: "#F6EDE1",
        surface: "#FFFCF8",
        ink: "#2A211C",
        burgundy: { DEFAULT: "#6E1F2C", dark: "#551723" },
        gold: "#C9975A",
        blush: "#EAD2D3",
        cedar: "#8B6A4F",
        success: "#4C7A5E",
        warning: "#D9A62E",
        error: "#B23A2E",
      },
      fontFamily: {
        display: ["Parisienne", "cursive"],
        heading: ["\"Cormorant Garamond\"", "serif"],
        body: ["Jost", "sans-serif"],
        mono: ["\"IBM Plex Mono\"", "monospace"],
      },
      borderRadius: { sm: "8px", md: "16px", lg: "24px", pill: "999px" },
    },
  },
  plugins: [],
};

export default config;
