import json
from urllib.parse import urlparse

def extract_api_info(url):
    """Extract API type and slug from URL"""
    parsed = urlparse(url)
    path_parts = parsed.path.strip('/').split('/')
    api_type = None
    api_slug = None
    if 'api' in path_parts:
        api_index = path_parts.index('api')
        if api_index + 1 < len(path_parts):
            api_type = path_parts[api_index + 1]
            if api_index + 2 < len(path_parts):
                api_slug = path_parts[api_index + 2]
    return api_type, api_slug

def main():
    with open('urls.txt', 'r', encoding='utf-8') as f:
        urls = [line.strip() for line in f if line.strip()]

    mappings = []
    for url in urls:
        api_type, api_slug = extract_api_info(url)
        mapping = {
            'api_url': url,
            'api_type': api_type or 'unknown',
            'api_slug': api_slug or 'unknown',
            'frontend_url': None,  # Always null as per your request
            'status': 'No working frontend URL found',
            'content_info': None
        }
        mappings.append(mapping)

    output = {
        'total_api_urls': len(mappings),
        'found_mappings': 0,
        'mappings': mappings
    }

    with open('all_urls_mappings.json', 'w', encoding='utf-8') as f:
        json.dump(output, f, indent=2, ensure_ascii=False)
    print(f"Saved {len(mappings)} mappings to all_urls_mappings.json")

if __name__ == "__main__":
    main()