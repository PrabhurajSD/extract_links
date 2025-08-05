import json
import re
from urllib.parse import urlparse, parse_qs

def extract_api_info(url):
    """Extract API type and slug from URL"""
    parsed = urlparse(url)
    path_parts = parsed.path.strip('/').split('/')
    
    # Find the API type (usually after 'api' in the path)
    api_type = None
    api_slug = None
    
    if 'api' in path_parts:
        api_index = path_parts.index('api')
        if api_index + 1 < len(path_parts):
            api_type = path_parts[api_index + 1]
            if api_index + 2 < len(path_parts):
                api_slug = path_parts[api_index + 2]
    
    return api_type, api_slug

def add_urls_to_mappings():
    # Read existing mappings
    with open('comprehensive_all_api_mappings.json', 'r', encoding='utf-8') as f:
        data = json.load(f)
    
    # Read URLs from urls.txt
    with open('urls.txt', 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]
    
    # Get existing API URLs to avoid duplicates
    existing_urls = {mapping['api_url'] for mapping in data['mappings']}
    
    # Count new URLs added
    new_urls_count = 0
    
    # Process each URL
    for url in urls:
        if url not in existing_urls:
            api_type, api_slug = extract_api_info(url)
            
            # Create new mapping entry
            new_mapping = {
                "api_url": url,
                "api_type": api_type or "unknown",
                "api_slug": api_slug or "unknown",
                "frontend_url": None,
                "status": "No working frontend URL found",
                "content_info": None
            }
            
            data['mappings'].append(new_mapping)
            existing_urls.add(url)
            new_urls_count += 1
    
    # Update total counts
    data['total_api_urls'] = len(data['mappings'])
    data['found_mappings'] = len([m for m in data['mappings'] if m['status'] == 'Found'])
    
    # Write back to file
    with open('comprehensive_all_api_mappings.json', 'w', encoding='utf-8') as f:
        json.dump(data, f, indent=2, ensure_ascii=False)
    
    print(f"Added {new_urls_count} new URLs to the mappings")
    print(f"Total URLs: {data['total_api_urls']}")
    print(f"Found mappings: {data['found_mappings']}")

if __name__ == "__main__":
    add_urls_to_mappings() 