/** @type {import('tailwindcss').Config} */
module.exports = {
  // app.js génère aussi des classes (classement parrains) : il doit être scanné.
  content: ['./index.html', './app.js', './commercant.html', './commercant.js'],
  theme: {
    extend: {
      colors: {
        bakko: {
          green: '#00D26A',
          greenDark: '#00B359',
          greenSoft: '#E6FBF0',
          dark: '#0F172A',
          slate: '#1E293B',
          gold: '#FACC15',
          goldDark: '#CA8A04',
          surface: '#F8FAFC'
        }
      },
      fontFamily: {
        display: ['Outfit', 'sans-serif'],
        sans: ['Plus Jakarta Sans', 'sans-serif']
      },
      boxShadow: {
        'emerald-glow': '0 14px 34px -10px rgba(0, 210, 106, 0.45)',
        'card-soft': '0 20px 50px -15px rgba(15, 23, 42, 0.08)',
        'vip-card': '0 24px 60px -15px rgba(15, 23, 42, 0.35)'
      }
    }
  },
  plugins: []
};
