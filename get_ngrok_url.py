"""
Automatically get your ngrok URL
Run this script after starting ngrok
"""

import requests
import json
import sys

def get_ngrok_url():
    """Get ngrok URL from ngrok API"""
    try:
        # Ngrok API endpoint
        api_url = 'http://127.0.0.1:4040/api/tunnels'
        
        response = requests.get(api_url, timeout=2)
        
        if response.status_code == 200:
            data = response.json()
            tunnels = data.get('tunnels', [])
            
            if tunnels:
                # Get HTTPS URL (preferred) or HTTP URL
                for tunnel in tunnels:
                    if tunnel.get('proto') == 'https':
                        public_url = tunnel.get('public_url')
                        print("=" * 60)
                        print("✓ NGROK URL FOUND!")
                        print("=" * 60)
                        print(f"\nYour ngrok URL: {public_url}")
                        print(f"\nCopy this URL and use it in settings.py:")
                        print(f"  EMAIL_BASE_URL = '{public_url}'")
                        print("\nOr run: python ngrok_setup.py")
                        print("=" * 60)
                        return public_url
                
                # If no HTTPS, get HTTP
                if tunnels:
                    public_url = tunnels[0].get('public_url')
                    print("=" * 60)
                    print("✓ NGROK URL FOUND!")
                    print("=" * 60)
                    print(f"\nYour ngrok URL: {public_url}")
                    print(f"\nCopy this URL and use it in settings.py:")
                    print(f"  EMAIL_BASE_URL = '{public_url}'")
                    print("\nOr run: python ngrok_setup.py")
                    print("=" * 60)
                    return public_url
            
            print("❌ No tunnels found. Make sure ngrok is running.")
            return None
            
        else:
            print(f"❌ Error: Could not connect to ngrok API (Status: {response.status_code})")
            return None
            
    except requests.exceptions.ConnectionError:
        print("=" * 60)
        print("❌ NGROK IS NOT RUNNING!")
        print("=" * 60)
        print("\nPlease start ngrok first:")
        print("  1. Double-click: start_ngrok.bat")
        print("  OR")
        print("  2. Run: C:\\Users\\ANEESH\\Desktop\\django\\programmers\\campback\\login\\ngrok.exe http 8000")
        print("\nThen run this script again.")
        print("=" * 60)
        return None
    except Exception as e:
        print(f"❌ Error: {e}")
        return None

if __name__ == '__main__':
    get_ngrok_url()

