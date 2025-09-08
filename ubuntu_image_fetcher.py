import requests
import os
from urllib.parse import urlparse
import hashlib

def calculate_file_hash(filepath, hash_algorithm='md5'):
    """Calculates the hash of a file."""
    hasher = hashlib.new(hash_algorithm)
    with open(filepath, 'rb') as f:
        while True:
            chunk = f.read(8192)  # Read in 8KB chunks
            if not chunk:
                break
            hasher.update(chunk)
    return hasher.hexdigest()

def main():
    print("Welcome to the Ubuntu Image Fetcher")
    print("A tool for mindfully collecting images from the web\n")
    
    # Get URL from user
    urls_input = input("Please enter image URLs (comma-separated): ")
    urls = [url.strip() for url in urls_input.split(',') if url.strip()]

    downloaded_hashes = set()

    for url in urls:
        print(f"\nAttempting to fetch: {url}")
        try:
            # Create directory if it doesn't exist
            os.makedirs("Fetched_Images", exist_ok=True)
            
            # Fetch the image
            response = requests.get(url, timeout=10)
            response.raise_for_status()  # Raise exception for bad status codes

            print("  --- HTTP Headers ---")
            for header, value in response.headers.items():
                print(f"  {header}: {value}")
            print("  --------------------")

            # Check Content-Type header
            content_type = response.headers.get("Content-Type", "")
            if not content_type.startswith("image/"):
                print(f"✗ Skipping {url}: Content-Type is not an image ({content_type})")
                continue

            # Check Content-Length header (optional, but good practice)
            content_length = response.headers.get("Content-Length")
            if content_length and int(content_length) == 0:
                print(f"✗ Skipping {url}: Content-Length is 0")
                continue
            
            # Extract filename from URL or generate one
            parsed_url = urlparse(url)
            filename = os.path.basename(parsed_url.path)
            
            if not filename:
                filename = "downloaded_image.jpg"
            
            filepath = os.path.join("Fetched_Images", filename)

            # Save the image temporarily to calculate hash
            with open(filepath, 'wb') as f:
                f.write(response.content)

            # Check for duplicate images
            file_hash = calculate_file_hash(filepath)
            if file_hash in downloaded_hashes:
                print(f"✗ Skipping {url}: Duplicate image detected (hash: {file_hash})")
                os.remove(filepath)  # Remove the duplicate file
                continue
            else:
                downloaded_hashes.add(file_hash)
                
            print(f"✓ Successfully fetched: {filename}")
            print(f"✓ Image saved to {filepath}")
            print("Connection strengthened. Community enriched.")
            
        except requests.exceptions.RequestException as e:
            print(f"✗ Connection error: {e}")
        except Exception as e:
            print(f"✗ An error occurred: {e}")

if __name__ == "__main__":
    main()