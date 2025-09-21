# Plates - Fitness & Meal Tracker App

A professional website for the Plates fitness and meal tracking app, featuring a modern design with dark/light theme support and workout image scraping capabilities.

## 🏋️ Features

- **Professional Website**: Clean, modern design inspired by top fitness apps
- **Dark/Light Theme**: Toggle between themes with persistent user preference
- **Responsive Design**: Works perfectly on desktop, tablet, and mobile
- **Interactive Elements**: 
  - Animated phone mockup with typing effect
  - Flipable fitness/meal tracking sections
  - Smooth theme transitions
- **Workout Image Scraper**: Python script to scrape workout thumbnails from Hevy.com

## 🚀 Quick Start

### Website
1. Open `index.html` in your browser
2. Toggle between dark and light themes using the button in the navigation
3. Explore the interactive sections

### Workout Scraper
1. Set up Python environment:
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. Run the scraper:
   ```bash
   # Manual login version (first time)
   python scrape_workouts_cookie_grabber.py
   
   # Auto version (after cookies are saved)
   python scrape_workouts_auto.py
   ```

## 📁 Project Structure

```
plates/
├── index.html              # Main website
├── styles.css              # All styling (dark/light themes)
├── requirements.txt         # Python dependencies
├── scrape_workouts_*.py    # Various scraper versions
├── images/                 # Scraped workout images (432 total)
├── IMG_8102.JPG           # App logo
├── IMG_8103.JPG           # Fitness image
├── IMG_8104.JPG           # Meal tracking image
└── IMG_8105.JPG           # Additional branding
```

## 🎨 Design Features

- **Dark Theme (Default)**: Professional dark background with cream phone mockup
- **Light Theme**: Clean white background with dark phone mockup
- **Realistic iPhone Mockup**: 3D angled view with app logo and animated text
- **Smooth Animations**: Typing effect, theme transitions, and hover effects
- **Mobile Responsive**: Flat phone view on mobile devices

## 🛠️ Technical Details

### Website
- Pure HTML5, CSS3, and JavaScript
- No frameworks or dependencies
- Local storage for theme persistence
- CSS Grid and Flexbox for layout
- CSS animations and 3D transforms

### Scraper
- Selenium WebDriver for browser automation
- BeautifulSoup for HTML parsing
- Cookie-based authentication
- Automatic image naming and organization
- Error handling and progress tracking

## 📱 App Store Ready

The website is designed to showcase your fitness and meal tracking app with:
- Professional branding
- Clear value proposition
- App Store download buttons
- Responsive design for all devices

## 🔧 Development

To modify the website:
1. Edit `index.html` for structure
2. Edit `styles.css` for styling
3. Test in browser with live reload

To modify the scraper:
1. Edit the Python scripts
2. Test with a small batch first
3. Run full scraper when ready

## 📄 License

This project is for the Plates fitness and meal tracking app.

---

**Ready to launch your fitness app! 🚀**
