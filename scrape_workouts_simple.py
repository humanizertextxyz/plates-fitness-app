#!/usr/bin/env python3
"""
Hevy.com Workout Thumbnail Scraper - Simple Version with Your Cookies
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

def scrape_workout_thumbnails(test_mode=True):
    """Scrape workout thumbnails using your cookies."""
    url = "https://hevy.com/exercise/79D0BB3A"
    images_folder = create_images_folder()
    
    print(f"🚀 Starting scrape of: {url}")
    print(f"📁 Saving to: {images_folder}")
    print(f"🧪 Test mode: {'ON' if test_mode else 'OFF'}")
    print("-" * 50)
    
    try:
        # Your cookies from the browser
        cookies = {
            '__Secure-1PAPISID': 'MJrfs09RYAqLz7Bp/AdYIL4U-iHzmVqlEF',
            '__Secure-1PSID': 'g.a0001QiP4jbGhzP9ydOMy9DrEUYw-Ihrj47jzfQH01Df4orI_7LSTKU5Y4EyQ_7Ntdkgo7HxzAACgYKAbMSARASFQHGX2Mi4p2dDkKLlO5sc8mx3TH0MBoVAUF8yKqcKkq4PGl3JtF6ePc5-atZ0076',
            '__Secure-1PSIDCC': 'AKEyXzV_9NG6TTVBzcP_Hxw5ymFX_SrHXwz93upf9VyHjL7J1YJ4G6i5hE5NhhaqmM4C9XFWQqA',
            '__Secure-1PSIDTS': 'sidts-CjEBmkD5S9xUxZJKMHVs1UzG-4KroBgG9vfVlLBiZcns_zwrbPr5CiRIE40LkB3CexKCEAA',
            '__Secure-3PAPISID': 'MJrfs09RYAqLz7Bp/AdYIL4U-iHzmVqlEF',
            '__Secure-3PSID': 'g.a0001QiP4jbGhzP9ydOMy9DrEUYw-Ihrj47jzfQH01Df4orI_7LSuvNRzdGT90wb5z30ct-1tgACgYKAa0SARASFQHGX2MiJryDLgsPYZicYMBvUjDRDhoVAUF8yKqU5XHjMqShLiVNoC0i1kK80076',
            '__Secure-3PSIDCC': 'AKEyXzWJMHeaoh0TsFg9JcnhZR-CgX5vO1lHod8f6thGzKkZPWBHyuWNqBYNprx_GVCvvy71txep',
            '__Secure-3PSIDTS': 'sidts-CjEBmkD5S9xUxZJKMHVs1UzG-4KroBgG9vfVlLBiZcns_zwrbPr5CiRIE40LkB3CexKCEAA',
            '_ga': 'GA1.2.1755667608.1758411786',
            '_ga_T2V8M5EB4V': 'GS2.2.s1758411786$o1$g1$t1758413031$j52$l0$h0',
            '_gid': 'GA1.2.990149446.1758411786',
            'AEC': 'AaJma5uDap7G8NZt9onlX607MdNP2mwea-WOXLfV8GSacyQGyNuDG89nLAY',
            'amp_57b5a5': 'xv4Ecveqwsc6HODlssPYRk.ZDAyNTVjOGQtNDZlYy00OTA2LTlhNTktYzE4OTAzZWY2ZmQ0..1j5ko5229.1j5kpaq61.7.b.i',
            'APISID': 'kJQtTHCmMGMbPrd_/A0cQBBQaukdKmvL8V',
            'auth-token': '2c6ba753-1559-4a47-928d-c2f5733fdae6',
            'HSID': 'AL8Er40W9FEvB_hwl',
            'NID': '525=hBMzC3sxFUKdryxdJ7jfzzep6M_onuynvWjhpYYYGCzuuCGFJtOMu-TwkgjmE7rqknx2J_0wzT_bMiL6GdvVFJWXAxCfRrFvCyJmgS9YMhwcXEnRHN5zlFGzZwe456bk8ZPS00xrouvwaGJNgGek84lTOL9vHbQ8_MZKSzkLldAB1fyfs-AoKLtLRSKmrpnusnfNkXip0ZJL0KwZ1G6mmoVrhyDqbPksr20SxKnQlbQR8xZcSDxkhFTvNILynslOqdgx6YyWC4Tzw77CIaaqQl5XdqoTKWbIs8NbaQ430T9Ldvtz0mKi_nJ2yd3WUa9UW4dtH0celMT9KFgW4c6wMdWqNu4D-rRA1ccAekn2d4GuXEsSnKAdwtWG3flW0ECIM-8wwHXRKgs4Wzxfi_D-ylo0jNiXyO8',
            'S': 'billing-ui-v3=svo_gH-YhrbjGawdf_Sr-B3uMgyuRel_:billing-ui-v3-efe=svo_gH-YhrbjGawdf_Sr-B3uMgyuRel_',
            'SAPISID': 'MJrfs09RYAqLz7Bp/AdYIL4U-iHzmVqlEF',
            'SEARCH_SAMESITE': 'CgQI9J4B',
            'SID': 'g.a0001QiP4jbGhzP9ydOMy9DrEUYw-Ihrj47jzfQH01Df4orI_7LSzdeJPaazqYBdG7RI8jabXQACgYKARYSARASFQHGX2Mi02kNG8iM3U0GsUD3xPjYAhoVAUF8yKpOILj3cPttC7js6dMem30Q0076',
            'SIDCC': 'AKEyXzUug5gLkEosLGiRKkyMmiybEYOLBVtCFeSB6EpVKBXk7eXZDHmGy37u7RsxQjleo_Y7624',
            'SSID': 'A_q2A0RMb2ho02cli'
        }
        
        # Headers to mimic a real browser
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
            'Cache-Control': 'max-age=0',
            'Referer': 'https://hevy.com/'
        }
        
        print("🍪 Using your authentication cookies...")
        
        # Make request to the page
        response = requests.get(url, headers=headers, cookies=cookies, timeout=30)
        response.raise_for_status()
        
        print("✅ Successfully loaded the page")
        print(f"📄 Page content length: {len(response.content)} characters")
        
        # Parse HTML
        soup = BeautifulSoup(response.content, 'html.parser')
        
        # Debug: Let's see what we can find
        print("\n🔍 Looking for workout elements...")
        
        # Try to find images with workout thumbnails
        all_images = soup.find_all('img')
        workout_images = []
        
        for img in all_images:
            src = img.get('src', '')
            if 'exercise-thumbnails' in src or 'thumbnail' in src:
                workout_images.append(img)
                print(f"🎯 Found workout image: {src}")
        
        if not workout_images:
            print("❌ No workout images found. Let's try a different approach...")
            
            # Try to find any images that might be workout related
            for img in all_images:
                src = img.get('src', '')
                if src and ('hevy.com' in src or 'cloudfront.net' in src):
                    print(f"🖼️  Found image: {src}")
        
        if not workout_images:
            print("❌ No workout images found. The page structure might be different.")
            print("📄 Let's save the HTML for debugging...")
            
            with open('/Users/phill/Documents/plates/debug_page.html', 'w', encoding='utf-8') as f:
                f.write(response.text)
            print("💾 Saved page HTML to debug_page.html")
            return
        
        # Process found images
        success_count = 0
        for i, img in enumerate(workout_images):
            if test_mode and i >= 1:
                break
                
            print(f"\n🔄 Processing image {i+1}/{len(workout_images)}")
            
            img_url = img.get('src')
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

def main():
    """Main function to run the scraper."""
    print("🏋️ Hevy.com Workout Thumbnail Scraper (Simple Version)")
    print("=" * 60)
    
    # Start with test mode
    test_mode = True
    print("🧪 Starting in test mode (first workout only)")
    
    try:
        scrape_workout_thumbnails(test_mode=test_mode)
    except KeyboardInterrupt:
        print("\n⏹️  Scraping interrupted by user")
    except Exception as e:
        print(f"\n💥 Fatal error: {str(e)}")
        print("🛑 Stopping execution")

if __name__ == "__main__":
    main()
