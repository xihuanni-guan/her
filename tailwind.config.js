/** @type {import('tailwindcss').Config} */

export default {
  darkMode: "class",
  content: ["./index.html", "./src/**/*.{js,ts,vue}"],
  theme: {
    container: {
      center: true,
    },
    extend: {
      colors: {
        ink: {
          900: "#0a0d12",
          850: "#0d1117",
          800: "#131820",
          700: "#1c2330",
          600: "#2a323d",
          500: "#3a4452",
        },
        amber: {
          DEFAULT: "#f59e0b",
          50: "#fffbeb",
          400: "#fbbf24",
          500: "#f59e0b",
          600: "#d97706",
        },
        signal: {
          blue: "#3b82f6",
          green: "#10b981",
          red: "#ef4444",
          yellow: "#eab308",
        },
      },
      fontFamily: {
        display: ["'Chakra Petch'", "sans-serif"],
        sans: ["'IBM Plex Sans'", "sans-serif"],
        mono: ["'IBM Plex Mono'", "monospace"],
      },
      backgroundImage: {
        "grid-pattern":
          "linear-gradient(rgba(245,158,11,0.04) 1px, transparent 1px), linear-gradient(90deg, rgba(245,158,11,0.04) 1px, transparent 1px)",
        "noise":
          "url(\"data:image/svg+xml,%3Csvg viewBox='0 0 200 200' xmlns='http://www.w3.org/2000/svg'%3E%3Cfilter id='n'%3E%3CfeTurbulence type='fractalNoise' baseFrequency='0.85' numOctaves='2' stitchTiles='stitch'/%3E%3C/filter%3E%3Crect width='100%25' height='100%25' filter='url(%23n)' opacity='0.5'/%3E%3C/svg%3E\")",
      },
      boxShadow: {
        "glow-amber": "0 0 0 1px rgba(245,158,11,0.4), 0 0 24px -4px rgba(245,158,11,0.35)",
        "card": "0 4px 24px -8px rgba(0,0,0,0.6), 0 1px 0 0 rgba(245,158,11,0.04) inset",
      },
      animation: {
        "fade-up": "fadeUp 0.5s ease-out both",
        "pulse-slow": "pulseSlow 3s ease-in-out infinite",
      },
      keyframes: {
        fadeUp: {
          "0%": { opacity: "0", transform: "translateY(12px)" },
          "100%": { opacity: "1", transform: "translateY(0)" },
        },
        pulseSlow: {
          "0%, 100%": { opacity: "0.6" },
          "50%": { opacity: "1" },
        },
      },
    },
  },
  plugins: [],
};
