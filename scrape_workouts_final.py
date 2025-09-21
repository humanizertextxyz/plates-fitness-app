#!/usr/bin/env python3
"""
Hevy.com Workout Thumbnail Scraper - Final Version
Handles login and then scrapes workout data
"""

import os
import re
import time
from urllib.parse import urljoin
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.keys import Keys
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

def login_to_hevy(driver, email, password):
    """Login to Hevy with email and password."""
    print("🔐 Attempting to login to Hevy...")
    
    try:
        # Wait for login form to be present
        WebDriverWait(driver, 10).until(
            EC.presence_of_element_located((By.TAG_NAME, "form"))
        )
        
        # Find email input
        email_input = driver.find_element(By.CSS_SELECTOR, 'input[type="text"]')
        email_input.clear()
        email_input.send_keys(email)
        
        # Find password input
        password_input = driver.find_element(By.CSS_SELECTOR, 'input[type="password"]')
        password_input.clear()
        password_input.send_keys(password)
        
        # Wait a moment for form validation
        time.sleep(2)
        
        # Try to find and click the login button
        try:
            login_button = driver.find_element(By.CSS_SELECTOR, 'button[type="submit"]')
            # Check if button is enabled
            if login_button.is_enabled():
                login_button.click()
            else:
                print("⚠️  Login button is disabled, trying to enable it...")
                # Try to trigger form validation by clicking elsewhere
                email_input.click()
                password_input.click()
                time.sleep(1)
                login_button.click()
        except:
            # Try alternative approach - press Enter on password field
            print("🔄 Trying alternative login method...")
            password_input.send_keys(Keys.RETURN)
        
        # Wait for redirect or success
        time.sleep(5)
        
        # Check if we're still on login page
        current_url = driver.current_url
        if "login" in current_url:
            print("❌ Login failed - still on login page")
            return False
        
        print("✅ Login successful!")
        return True
        
    except Exception as e:
        print(f"❌ Login failed: {str(e)}")
        return False

def scrape_workout_thumbnails_authenticated(test_mode=True, email=None, password=None):
    """Scrape workout thumbnails using authentication."""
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
        
        # Navigate to the page
        print("🌐 Navigating to the page...")
        driver.get(url)
        
        # Wait for page to load
        print("⏳ Waiting for page to load...")
        time.sleep(3)
        
        # Check if we need to login
        current_url = driver.current_url
        if "login" in current_url:
            print("🔐 Login required. Please provide credentials.")
            
            if not email or not password:
                print("❌ No credentials provided. Cannot proceed.")
                return
            
            # Attempt login
            if not login_to_hevy(driver, email, password):
                print("❌ Login failed. Cannot proceed.")
                return
            
            # Navigate back to the workout page
            print("🔄 Navigating to workout page...")
            driver.get(url)
            time.sleep(3)
        
        # Now try to find workout elements
        print("🔍 Looking for workout elements...")
        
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
            
            with open('/Users/phill/Documents/plates/debug_page_final.html', 'w', encoding='utf-8') as f:
                f.write(driver.page_source)
            print("💾 Saved page source to debug_page_final.html")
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
    print("🏋️ Hevy.com Workout Thumbnail Scraper (Final Version)")
    print("=" * 60)
    
    # Start with test mode
    test_mode = True
    print("🧪 Starting in test mode (first workout only)")
    
    # Use provided credentials
    email = "humanizertextxyz@gmail.com"
    password = "1234qweR!"
    
    print(f"🔐 Using credentials: {email}")
    
    try:
        scrape_workout_thumbnails_authenticated(test_mode=test_mode, email=email, password=password)
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        print("🛑 Stopping execution")

if __name__ == "__main__":
    main()
