/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./app/**/*.{ts,tsx}", "./components/**/*.{ts,tsx}"],
  theme: {
    extend: {
      colors: {
        bg: {
          DEFAULT: "#0A0B0F",
          surface: "#14151C",
          raised: "#1B1D27",
        },
        border: {
          DEFAULT: "#23242D",
          subtle: "#1A1B23",
        },
        text: {
          DEFAULT: "#E6E7EB",
          muted: "#8B8D98",
          faint: "#54565F",
        },
        accent: {
          DEFAULT: "#7C5CFF",
          hover: "#8F73FF",
          dim: "#3A2F73",
        },
        status: {
          queued: "#8B8D98",
          running: "#FBBF24",
          waiting: "#7C5CFF",
          success: "#34D399",
          failed: "#FB7185",
          cancelled: "#54565F",
        },
      },
      fontFamily: {
        display: ["'Space Grotesk'", "sans-serif"],
        body: ["'Inter'", "sans-serif"],
        mono: ["'JetBrains Mono'", "monospace"],
      },
      boxShadow: {
        glow: "0 0 40px -10px rgba(124, 92, 255, 0.35)",
      },
    },
  },
  plugins: [],
};
