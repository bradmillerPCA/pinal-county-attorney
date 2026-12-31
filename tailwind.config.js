/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./*.html", "./press/*.html", "./js/*.js"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Source Sans 3"', "ui-sans-serif", "system-ui", "sans-serif"],
        serif: ['"Source Serif 4"', "ui-serif", "Georgia", "serif"],
      },
      colors: {
        navy: {
          950: "#07111f",
          900: "#0c1b30",
          800: "#123056",
          700: "#1b4274",
        },
        copper: {
          700: "#8a3d12",
          600: "#b45309",
          500: "#c2410c",
          400: "#fb923c",
          300: "#fdba74",
          200: "#fed7aa",
          50: "#fff7ed",
        },
        sand: {
          50: "#f7f4ee",
          100: "#efe8db",
        },
        ink: {
          900: "#1c1917",
          800: "#292524",
        },
      },
    },
  },
  plugins: [],
};
