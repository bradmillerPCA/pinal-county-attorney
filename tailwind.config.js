/** @type {import('tailwindcss').Config} */
module.exports = {
  darkMode: "class",
  content: ["./*.html", "./press/*.html", "./js/*.js"],
  theme: {
    extend: {
      fontFamily: {
        sans: ['"Poppins"', "ui-sans-serif", "system-ui", "sans-serif"],
        serif: ['"Cormorant Garamond"', "Georgia", "serif"],
      },
      colors: {
        navy: {
          950: "#0a0a0a",
          900: "#141414",
          800: "#2a2a2a",
          700: "#4a4a4a",
        },
        copper: {
          700: "#141414",
          600: "#141414",
          500: "#2a2a2a",
          400: "#767676",
          300: "#b9b9b9",
          200: "#d9d9d6",
          50: "#f4f4f2",
        },
        sand: {
          50: "#f4f4f2",
          100: "#ecece8",
        },
        ink: {
          900: "#141414",
          800: "#4a4a4a",
        },
      },
    },
  },
  plugins: [],
};
