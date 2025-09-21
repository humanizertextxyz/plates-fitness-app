#!/usr/bin/env python3
"""
Hevy.com Workout Thumbnail Scraper - Manual Login Version
Uses manual login and saves cookies with pickle
"""

import os
import re
import time
import pickle
from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
import requests

def create_images_folder():
    """Create the images folder if it doesn't exist."""
    images_path = "/Users/phill/Documents/plates/images"
    if not os.path.exists(images_path):
        os.makedirs(images_path)
        print(f"Created folder: {images_path}")
    return images_path

def extract_exercise_name_from_url(url):
    """Extract exercise name from URL and clean it up."""
    filename = url.split('/')[-1]
    name = filename.replace('@3x.jpg', '').replace('@3x.png', '')
    
    # Remove the ID prefix (numbers at the beginning)
    match = re.match(r'^\d+-(.+)', name)
    if match:
        return match.group(1)
    
    return name

def download_image(url, filename, images_folder):
    """Download an image from URL and save it with the given filename."""
    try:
        response = requests.get(url, timeout=30)
        response.raise_for_status()
        
        filepath = os.path.join(images_folder, f"{filename}.jpg")
        
        with open(filepath, 'wb') as f:
            f.write(response.content)
        
        print(f"✅ Downloaded: {filename}.jpg")
        return True
        
    except Exception as e:
        print(f"❌ Failed to download {filename}: {str(e)}")
        return False

def setup_driver():
    """Set up Chrome driver with options."""
    chrome_options = Options()
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-blink-features=AutomationControlled")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    
    # Install and setup ChromeDriver
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    
    # Execute script to remove webdriver property
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    
    return driver

def save_cookies(driver, filename="hevy_cookies.pkl"):
    """Save cookies to a pickle file."""
    cookies = driver.get_cookies()
    with open(filename, 'wb') as f:
        pickle.dump(cookies, f)
    print(f"💾 Saved {len(cookies)} cookies to {filename}")

def load_cookies(driver, filename="hevy_cookies.pkl"):
    """Load cookies from a pickle file."""
    if not os.path.exists(filename):
        return False
    
    try:
        with open(filename, 'rb') as f:
            cookies = pickle.load(f)
        
        # First navigate to the domain to set cookies
        driver.get("https://hevy.com")
        
        for cookie in cookies:
            try:
                driver.add_cookie(cookie)
            except Exception as e:
                print(f"⚠️  Could not add cookie {cookie.get('name', 'unknown')}: {e}")
        
        print(f"🍪 Loaded {len(cookies)} cookies from {filename}")
        return True
    except Exception as e:
        print(f"❌ Failed to load cookies: {e}")
        return False

def manual_login_and_save_cookies():
    """Manual login process and save cookies."""
    driver = None
    try:
        print("🔧 Setting up Chrome driver...")
        driver = setup_driver()
        
        print("🌐 Opening Hevy login page...")
        driver.get("https://hevy.com/login")
        
        print("\n" + "="*60)
        print("🔐 MANUAL LOGIN REQUIRED")
        print("="*60)
        print("1. Please log in manually in the browser window")
        print("2. Navigate to the workout page: https://hevy.com/exercise/79D0BB3A")
        print("3. Once you're logged in and on the workout page, press ENTER here")
        print("="*60)
        
        input("\nPress ENTER when you're logged in and on the workout page...")
        
        # Save cookies
        save_cookies(driver, "hevy_cookies.pkl")
        
        return True
        
    except Exception as e:
        print(f"❌ Error during manual login: {e}")
        return False
    finally:
        if driver:
            driver.quit()

def scrape_with_saved_cookies(test_mode=True):
    """Scrape using saved cookies."""
    url = "https://hevy.com/exercise/79D0BB3A"
    images_folder = create_images_folder()
    
    print(f"🚀 Starting scrape of: {url}")
    print(f"📁 Saving to: {images_folder}")
    print(f"🧪 Test mode: {'ON' if test_mode else 'OFF'}")
    print("-" * 50)
    
    driver = None
    try:
        # Setup driver
        print("🔧 Setting up Chrome driver...")
        driver = setup_driver()
        
        # Load saved cookies
        if not load_cookies(driver, "hevy_cookies.pkl"):
            print("❌ No saved cookies found. Please run manual login first.")
            return
        
        # Navigate to the workout page
        print("🌐 Navigating to workout page...")
        driver.get(url)
        time.sleep(5)
        
        # Check if we're logged in
        current_url = driver.current_url
        if "login" in current_url:
            print("❌ Still on login page. Cookies may have expired.")
            print("🔄 Please run manual login again.")
            return
        
        print("✅ Successfully loaded workout page!")
        
        # Wait for content to load
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "img"))
            )
        except:
            print("⚠️  No images found within timeout")
        
        # Find all images
        images = driver.find_elements(By.TAG_NAME, "img")
        print(f"📸 Found {len(images)} total images")
        
        workout_images = []
        for img in images:
            src = img.get_attribute('src')
            if src and ('exercise-thumbnails' in src or 'thumbnail' in src or 'hevy.com' in src):
                workout_images.append(img)
                print(f"🎯 Found workout image: {src}")
        
        if not workout_images:
            print("❌ No workout images found. Let's try a different approach...")
            
            # Try to find any images that might be workout related
            for img in images:
                src = img.get_attribute('src')
                if src and ('hevy.com' in src or 'cloudfront.net' in src):
                    print(f"🖼️  Found image: {src}")
                    workout_images.append(img)
        
        if not workout_images:
            print("❌ No workout images found. The page structure might be different.")
            print("📄 Let's save the page source for debugging...")
            
            with open('/Users/phill/Documents/plates/debug_page_manual.html', 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            print("💾 Saved page source to debug_page_manual.html")
            return
        
        # Process found images
        success_count = 0
        for i, img in enumerate(workout_images):
            if test_mode and i >= 1:
                break
                
            print(f"\n🔄 Processing image {i+1}/{len(workout_images)}")
            
            img_url = img.get_attribute('src')
            if not img_url:
                continue
            
            # Make sure URL is absolute
            if img_url.startswith('//'):
                img_url = 'https:' + img_url
            elif img_url.startswith('/'):
                img_url = urljoin(url, img_url)
            
            print(f"🖼️  Image URL: {img_url}")
            
            # Extract exercise name
            exercise_name = extract_exercise_name_from_url(img_url)
            print(f"📝 Exercise name: {exercise_name}")
            
            # Download the image
            if download_image(img_url, exercise_name, images_folder):
                success_count += 1
            
            time.sleep(1)
        
        print(f"\n🎉 Scraping complete!")
        print(f"✅ Successfully downloaded: {success_count} images")
        print(f"📁 Images saved to: {images_folder}")
        
    except Exception as e:
        print(f"❌ Error during scraping: {str(e)}")
        raise
    finally:
        if driver:
            driver.quit()
            print("🔚 Browser closed")

def main():
    """Main function to run the scraper."""
    print("🏋️ Hevy.com Workout Thumbnail Scraper (Manual Login Version)")
    print("=" * 60)
    
    # Check if we have saved cookies
    if os.path.exists("hevy_cookies.pkl"):
        print("🍪 Found saved cookies!")
        choice = input("Use saved cookies? (y/n): ").lower().strip()
        if choice in ['y', 'yes', '1', 'true']:
            scrape_with_saved_cookies(test_mode=True)
            return
    
    print("🔐 No saved cookies found. Starting manual login process...")
    if manual_login_and_save_cookies():
        print("✅ Login successful! Now scraping with saved cookies...")
        scrape_with_saved_cookies(test_mode=True)
    else:
        print("❌ Manual login failed.")

if __name__ == "__main__":
    main()
