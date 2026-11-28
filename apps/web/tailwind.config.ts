import type { Config } from "tailwindcss";

const config: Config = {
  content: [
    "./src/pages/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/components/**/*.{js,ts,jsx,tsx,mdx}",
    "./src/app/**/*.{js,ts,jsx,tsx,mdx}",
  ],
  theme: {
    extend: {
      colors: {
        linen: {
          50: "#FDFBF8",
          100: "#FAF7F2",
          200: "#F2EBE0",
          300: "#E6DDD0",
        },
        sindoor: {
          50: "#FDF3F0",
          100: "#F9E2DC",
          600: "#9E3A26",
          700: "#822D1C",
          800: "#682316",
        },
        indigoTailor: {
          50: "#EEF3F8",
          100: "#D7E3F0",
          700: "#244369",
          800: "#1B314C",
          900: "#122236",
        },
        brass: {
          50: "#FBF7EC",
          100: "#F5EAD0",
          600: "#B57D24",
          700: "#8F6119",
        },
        sage: {
          50: "#EFF7F2",
          600: "#236B4A",
          700: "#1B553A",
        },
      },
      fontFamily: {
        sans: ["var(--font-jakarta)", "system-ui", "-apple-system", "sans-serif"],
        serif: ["var(--font-fraunces)", "Georgia", "serif"],
      },
    },
  },
  plugins: [],
};

export default config;
