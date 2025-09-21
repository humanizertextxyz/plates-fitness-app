#!/usr/bin/env python3
"""
Hevy.com Workout Thumbnail Scraper
Scrapes workout thumbnails from Hevy.com and downloads them with proper naming.
"""

import requests
from bs4 import BeautifulSoup
import os
import re
from urllib.parse import urljoin
import time

def create_images_folder():
    """Create the images folder if it doesn't exist."""
    images_path = "/Users/phill/Documents/plates/images"
    if not os.path.exists(images_path):
        os.makedirs(images_path)
        print(f"Created folder: {images_path}")
    return images_path

def extract_exercise_name_from_url(url):
    """Extract exercise name from URL and clean it up."""
    # Extract filename from URL
    filename = url.split('/')[-1]
    
    # Remove the @3x part and file extension
    name = filename.replace('@3x.jpg', '').replace('@3x.png', '')
    
    # Remove the ID prefix (numbers at the beginning)
    # Pattern: numbers followed by dash, then the actual name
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

def scrape_workout_thumbnails(test_mode=True, cookies=None, session_token=None):
    """
    Scrape workout thumbnails from Hevy.com
    
    Args:
        test_mode (bool): If True, only process the first workout for testing
        cookies (str): Cookie string from browser (optional)
        session_token (str): Session token if available (optional)
    """
    url = "https://hevy.com/exercise/79D0BB3A"
    images_folder = create_images_folder()
    
    print(f"🚀 Starting scrape of: {url}")
    print(f"📁 Saving to: {images_folder}")
    print(f"🧪 Test mode: {'ON' if test_mode else 'OFF'}")
    print("-" * 50)
    
    try:
        # Set up headers with authentication
        headers = {
            'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Sec-Fetch-Dest': 'document',
            'Sec-Fetch-Mode': 'navigate',
            'Sec-Fetch-Site': 'none',
            'Cache-Control': 'max-age=0'
        }
        
        # Add session token if provided
        if session_token:
            headers['Authorization'] = f'Bearer {session_token}'
        
        # Set up cookies if provided
        cookie_dict = {}
        if cookies:
            # Parse cookie string into dictionary
            for cookie in cookies.split(';'):
                if '=' in cookie:
                    key, value = cookie.strip().split('=', 1)
                    cookie_dict[key] = value
        
        # Make request to the page
        response = requests.get(url, headers=headers, cookies=cookie_dict, timeout=30)
        response.raise_for_status()
        
        print("✅ Successfully loaded the page")
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Find the main container
        main_container = soup.find('div', {'id': '__next'})
        if not main_container:
            print("❌ Could not find main container with id='__next'")
            return
        
        # Navigate to the workout container using the XPath structure
        # //*[@id="__next"]/div/div[3]/div[3]/div/div[2]/div/div/div/div[3]/div
        try:
            # Navigate through the div structure
            container = main_container.find('div')  # First div
            for i in range(2):  # div[3] - go to 3rd div (index 2)
                container = container.find_next('div')
            
            for i in range(2):  # div[3] - go to 3rd div (index 2)  
                container = container.find_next('div')
            
            for i in range(1):  # div[2] - go to 2nd div (index 1)
                container = container.find_next('div')
            
            for i in range(2):  # div/div/div - go through 3 more divs
                container = container.find_next('div')
            
            # Now we should be at the workout container
            workout_container = container
            print("✅ Found workout container")
            
        except Exception as e:
            print(f"❌ Error navigating to workout container: {str(e)}")
            return
        
        # Find all workout elements (div[2], div[3], div[4], etc.)
        workout_elements = []
        div_index = 2
        
        while True:
            # Look for div[2], div[3], div[4], etc.
            workout_div = workout_container.find('div')
            if not workout_div:
                break
                
            # Navigate to the specific div index
            current_div = workout_div
            for i in range(div_index - 1):
                current_div = current_div.find_next_sibling('div')
                if not current_div:
                    break
            
            if not current_div:
                break
                
            # Check if this div contains workout data
            img_element = current_div.find('img')
            if img_element and img_element.get('src'):
                workout_elements.append(current_div)
                print(f"✅ Found workout element {div_index}")
            else:
                break
                
            div_index += 1
            
            # In test mode, only get the first one
            if test_mode:
                break
        
        if not workout_elements:
            print("❌ No workout elements found")
            return
        
        print(f"📊 Found {len(workout_elements)} workout(s) to process")
        
        # Process each workout
        success_count = 0
        for i, workout_element in enumerate(workout_elements, 1):
            print(f"\n🔄 Processing workout {i}/{len(workout_elements)}")
            
            # Find the img element within this workout
            img_element = workout_element.find('img')
            if not img_element:
                print(f"❌ No image found in workout {i}")
                continue
            
            img_url = img_element.get('src')
            if not img_url:
                print(f"❌ No image URL found in workout {i}")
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
            
            # Small delay to be respectful
            time.sleep(1)
        
        print(f"\n🎉 Scraping complete!")
        print(f"✅ Successfully downloaded: {success_count}/{len(workout_elements)} images")
        print(f"📁 Images saved to: {images_folder}")
        
    except Exception as e:
        print(f"❌ Error during scraping: {str(e)}")
        raise

def get_cookies_from_user():
    """Get cookies from user input."""
    print("\n🍪 Authentication Options:")
    print("1. Provide cookies from browser")
    print("2. Provide session token")
    print("3. Try without authentication (may not work)")
    
    choice = input("\nChoose option (1/2/3): ").strip()
    
    if choice == "1":
        print("\n📋 To get cookies:")
        print("1. Open Chrome/Firefox and go to hevy.com")
        print("2. Log in to your account")
        print("3. Open Developer Tools (F12)")
        print("4. Go to Application/Storage tab > Cookies")
        print("5. Copy all cookies and paste them here")
        print("\nPaste your cookies (or press Enter to skip):")
        cookies = input().strip()
        return cookies if cookies else None
        
    elif choice == "2":
        print("\n🔑 Enter your session token:")
        token = input().strip()
        return None, token if token else None
        
    else:
        print("🚫 Trying without authentication...")
        return None, None

def main():
    """Main function to run the scraper."""
    print("🏋️ Hevy.com Workout Thumbnail Scraper")
    print("=" * 50)
    
    # Ask user if they want test mode
    test_input = input("Run in test mode (first workout only)? (y/n): ").lower().strip()
    test_mode = test_input in ['y', 'yes', '1', 'true']
    
    # Get authentication
    auth_result = get_cookies_from_user()
    if isinstance(auth_result, tuple):
        cookies, session_token = auth_result
    else:
        cookies, session_token = auth_result, None
    
    try:
        scrape_workout_thumbnails(test_mode=test_mode, cookies=cookies, session_token=session_token)
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        print("🛑 Stopping execution")

if __name__ == "__main__":
    main()
