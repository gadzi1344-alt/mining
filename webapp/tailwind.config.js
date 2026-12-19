/** @type {import('tailwindcss').Config} */
export default {
  content: ['./index.html', './src/**/*.{ts,tsx}'],
  theme: {
    extend: {
      colors: { night: '#0a1128', navy: '#1b2a4e', gold: '#ffd700', frost: '#cfe8ff', berry: '#e0405a', pine: '#2fbf71' },
      fontFamily: { sans: ['Inter', 'system-ui', 'Segoe UI', 'Roboto', 'sans-serif'] },
    },
  },
  plugins: [],
}
