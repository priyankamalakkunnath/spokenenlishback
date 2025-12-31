"""
Ngrok Setup Helper Script
This script helps configure ngrok for mobile data email access.

Usage:
1. Install ngrok: https://ngrok.com/download
2. Start Django server: python manage.py runserver 0.0.0.0:8000
3. In another terminal, start ngrok: ngrok http 8000
4. Run this script: python ngrok_setup.py
5. Copy the ngrok URL and update settings.py
"""

import requests
import json
import sys

def get_ngrok_url():
    """Get the current ngrok public URL"""
    try:
        # Try ngrok API to get the URL
        response = requests.get('http://127.0.0.1:4040/api/tunnels', timeout=2)
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            if tunnels:
                # Get HTTPS URL (preferred) or HTTP URL
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'https':
                        return tunnel.get('public_url')
                # If no HTTPS, get HTTP
                if tunnels:
                    return tunnels[0].get('public_url')
    except requests.exceptions.RequestException:
        pass
    
    return None

def update_settings_file(ngrok_url):
    """Update settings.py with ngrok URL"""
    settings_file = 'login/settings.py'
    
    try:
        with open(settings_file, 'r', encoding='utf-8') as f:
            content = f.read()
        
        # Check if EMAIL_BASE_URL already exists
        if 'EMAIL_BASE_URL =' in content:
            # Update existing EMAIL_BASE_URL
            import re
            pattern = r"EMAIL_BASE_URL\s*=\s*[^\n]*"
            replacement = f"EMAIL_BASE_URL = '{ngrok_url}'  # Ngrok URL for mobile data"
            content = re.sub(pattern, replacement, content)
        else:
            # Add EMAIL_BASE_URL after EMAIL_TIMEOUT
            if 'EMAIL_TIMEOUT' in content:
                content = content.replace(
                    'EMAIL_TIMEOUT = 30',
                    f'EMAIL_TIMEOUT = 30\n\nEMAIL_BASE_URL = \'{ngrok_url}\'  # Ngrok URL for mobile data'
                )
        
        with open(settings_file, 'w', encoding='utf-8') as f:
            f.write(content)
        
        return True
    except Exception as e:
        print(f"Error updating settings.py: {e}")
        return False

def main():
    print("=" * 60)
    print("NGROK SETUP FOR MOBILE DATA EMAIL ACCESS")
    print("=" * 60)
    print()
    
    # Check if ngrok is running
    ngrok_url = get_ngrok_url()
    
    if not ngrok_url:
        print("❌ Ngrok is not running or not accessible!")
        print()
        print("To set up ngrok:")
        print("1. Install ngrok: https://ngrok.com/download")
        print("2. Start Django server:")
        print("   python manage.py runserver 0.0.0.0:8000")
        print("3. In another terminal, start ngrok:")
        print("   ngrok http 8000")
        print("4. Run this script again")
        return
    
    print(f"✓ Ngrok is running!")
    print(f"  Public URL: {ngrok_url}")
    print()
    
    # Ask if user wants to update settings.py
    response = input("Do you want to update settings.py with this URL? (y/n): ")
    
    if response.lower() == 'y':
        if update_settings_file(ngrok_url):
            print()
            print("✓ settings.py updated successfully!")
            print()
            print("Next steps:")
            print("1. Restart your Django server")
            print("2. Test registration API")
            print("3. Check email - the link should now work on mobile data")
        else:
            print()
            print("❌ Failed to update settings.py")
            print(f"   Please manually set EMAIL_BASE_URL = '{ngrok_url}' in settings.py")
    else:
        print()
        print("To manually update settings.py:")
        print(f"   EMAIL_BASE_URL = '{ngrok_url}'")
    
    print()
    print("=" * 60)
    print("IMPORTANT:")
    print("  - Ngrok URL changes each time you restart ngrok (free plan)")
    print("  - For production, use a static domain or paid ngrok plan")
    print("  - Make sure Django server is running on 0.0.0.0:8000")
    print("=" * 60)

if __name__ == '__main__':
    main()

