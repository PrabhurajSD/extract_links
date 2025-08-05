#!/usr/bin/env python3
"""
Check which URLs from urls.txt are missing from comprehensive_all_api_mappings.json
"""

import json

def check_missing_urls():
    # Load unique URLs from urls.txt
    with open('unique_urls.txt', 'r', encoding='utf-8') as f:
        urls_from_file = [line.strip() for line in f if line.strip()]
    
    print(f"Total unique URLs in urls.txt: {len(urls_from_file)}")
    
    # Load URLs from comprehensive mappings
    with open('comprehensive_all_api_mappings.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    urls_from_mappings = []
    for mapping in data.get('mappings', []):
        urls_from_mappings.append(mapping['api_url'])
    
    print(f"Total URLs in comprehensive mappings: {len(urls_from_mappings)}")
    
    # Find missing URLs
    missing_urls = []
    for url in urls_from_file:
        if url not in urls_from_mappings:
            missing_urls.append(url)
    
    print(f"\nMissing URLs: {len(missing_urls)}")
    print("=" * 80)
    
    for i, url in enumerate(missing_urls, 1):
        print(f"{i}. {url}")
    
    # Also check for URLs in mappings that are not in urls.txt
    extra_urls = []
    for url in urls_from_mappings:
        if url not in urls_from_file:
            extra_urls.append(url)
    
    if extra_urls:
        print(f"\nExtra URLs in mappings (not in urls.txt): {len(extra_urls)}")
        print("=" * 80)
        for i, url in enumerate(extra_urls, 1):
            print(f"{i}. {url}")
    
    return missing_urls, extra_urls

if __name__ == "__main__":
    missing, extra = check_missing_urls() 