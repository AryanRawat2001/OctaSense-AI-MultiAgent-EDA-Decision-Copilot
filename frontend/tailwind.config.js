/** @type {import('tailwindcss').Config} */
export default {
  content: [
    "./index.html",
    "./src/**/*.{js,ts,jsx,tsx}",
  ],
  theme: {
    extend: {
      colors: {
        bms: {
          purple: '#BE2BBB',
          'purple-dark': '#8C1D82',
          'purple-light': '#D966D6',
          white: '#FFFFFF',
          'gray-lightest': '#F7F6F5',
          'gray-light': '#F0EFED',
          gray: '#BBBCBC',
          'gray-dark': '#5E6167',
          'gray-darkest': '#3C3C3C',
          // Vibrant supporting palette
          'amber-1': '#D4C1B1',
          'amber-2': '#C49A6C',
          'peach-1': '#E8B4A0',
          'peach-2': '#D97B5A',
          'sienna-1': '#8B4049',
          'sienna-2': '#6B2D3A',
          'mint-1': '#7ECFC0',
          'mint-2': '#3BB89E',
          'aqua-1': '#00B5CE',
          'aqua-2': '#008FA8',
        },
      },
      fontFamily: {
        'bms': ['Trebuchet MS', 'Lucida Grande', 'Lucida Sans', 'Arial', 'sans-serif'],
      },
    },
  },
  plugins: [],
}
