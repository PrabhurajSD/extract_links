#!/usr/bin/env python3
"""
Complete All API Mapper Final - PMC API to Frontend URLs
Combines successful logic from comprehensive_all_api_mapper.py with improved handling for ALL 374 unique APIs
Including the 34 previously missed APIs
"""

import requests
import json
import time
import re
from bs4 import BeautifulSoup
import csv
from urllib.parse import urlparse, parse_qs

class CompleteAllAPIMapperFinal:
    def __init__(self):
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        }
        
        # Known working patterns
        self.known_working_patterns = {
            'circular': '/en/l/circular',
            'disaster_management': '/en/d/disaster',
            'tree-cutting-permission': '/en/b/tree-cutting-permission',
            'application-forms': '/en/b/application-forms'
        }
        
        # Load discovered URLs
        self.discovered_urls = self.load_discovered_urls()
        
    def load_discovered_urls(self, filename='enhanced_pattern_results.json'):
        """Load discovered URLs from enhanced_pattern_results.json"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
            
            discovered_urls = []
            for url_info in data.get('urls', []):
                discovered_urls.append({
                    'url': url_info['url'],
                    'slug': url_info['slug'],
                    'pattern': url_info['pattern'],
                    'letter': url_info['letter'],
                    'content_length': url_info['content_length'],
                    'has_content': url_info['has_content']
                })
            
            print(f"Loaded {len(discovered_urls)} discovered URLs")
            return discovered_urls
        except Exception as e:
            print(f"Error loading discovered URLs: {e}")
            return []
    
    def load_all_api_urls(self, filename='urls.txt'):
        """Load ALL API URLs and extract slugs from urls.txt - IMPROVED VERSION"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                api_urls = [line.strip() for line in f if line.strip()]
            
            # Remove duplicates while preserving order
            seen = set()
            unique_urls = []
            for url in api_urls:
                if url not in seen:
                    seen.add(url)
                    unique_urls.append(url)
            
            print(f"Loaded {len(unique_urls)} unique URLs from {len(api_urls)} total lines")
            
            api_data = []
            for api_url in unique_urls:
                # Extract API type and slug from different URL patterns - IMPROVED
                parsed_url = urlparse(api_url)
                path_parts = parsed_url.path.split('/')
                
                api_type = None
                slug = None
                
                # Handle different API patterns - IMPROVED VERSION
                if '/api/basic-page/' in api_url:
                    api_type = 'basic-page'
                    start = api_url.find('/api/basic-page/') + len('/api/basic-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/project-initiative-detail-page/' in api_url:
                    api_type = 'project-initiative-detail-page'
                    start = api_url.find('/api/project-initiative-detail-page/') + len('/api/project-initiative-detail-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/garden-detail-page/' in api_url:
                    api_type = 'garden-detail-page'
                    start = api_url.find('/api/garden-detail-page/') + len('/api/garden-detail-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/theaters-detail-page/' in api_url:
                    api_type = 'theaters-detail-page'
                    start = api_url.find('/api/theaters-detail-page/') + len('/api/theaters-detail-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/news-detail-page/' in api_url:
                    api_type = 'news-detail-page'
                    start = api_url.find('/api/news-detail-page/') + len('/api/news-detail-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/listing-api/' in api_url:
                    api_type = 'listing-api'
                    # Extract the endpoint name from listing APIs
                    if 'vocabulary=' in api_url:
                        vocab_start = api_url.find('vocabulary=') + len('vocabulary=')
                        vocab_end = api_url.find('&', vocab_start)
                        if vocab_end == -1:
                            vocab_end = len(api_url)
                        slug = api_url[vocab_start:vocab_end]
                    else:
                        # Extract from the path
                        path_parts = api_url.split('/')
                        if len(path_parts) > 3:
                            slug = path_parts[-2]  # Usually the endpoint name
                
                elif '/api/budgets' in api_url:
                    api_type = 'budgets'
                    slug = 'budgets'
                
                elif '/api/election-page/' in api_url:
                    api_type = 'election-page'
                    start = api_url.find('/api/election-page/') + len('/api/election-page/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/menu-data/' in api_url:
                    api_type = 'menu-data'
                    start = api_url.find('/api/menu-data/') + len('/api/menu-data/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/info/' in api_url:
                    api_type = 'info'
                    # Extract department from query parameters
                    query_params = parse_qs(parsed_url.query)
                    if 'department' in query_params:
                        slug = query_params['department'][0]
                    else:
                        # Extract from path
                        start = api_url.find('/api/info/') + len('/api/info/')
                        end = api_url.find('?lang=en')
                        if start > 0 and end > start:
                            slug = api_url[start:end]
                
                elif '/api/summary/' in api_url:
                    api_type = 'summary'
                    # Extract department from query parameters
                    query_params = parse_qs(parsed_url.query)
                    if 'department' in query_params:
                        slug = query_params['department'][0]
                    else:
                        # Extract from path
                        start = api_url.find('/api/summary/') + len('/api/summary/')
                        end = api_url.find('?lang=en')
                        if start > 0 and end > start:
                            slug = api_url[start:end]
                
                elif '/api/ward/' in api_url:
                    api_type = 'ward'
                    start = api_url.find('/api/ward/') + len('/api/ward/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/hospital/' in api_url:
                    api_type = 'hospital'
                    # Extract from path
                    start = api_url.find('/api/hospital/') + len('/api/hospital/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/paragraph/' in api_url:
                    api_type = 'paragraph'
                    start = api_url.find('/api/paragraph/') + len('/api/paragraph/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/setting/' in api_url:
                    api_type = 'setting'
                    start = api_url.find('/api/setting/') + len('/api/setting/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/tab_data/' in api_url:
                    api_type = 'tab_data'
                    start = api_url.find('/api/tab_data/') + len('/api/tab_data/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/get_data/' in api_url:
                    api_type = 'get_data'
                    start = api_url.find('/api/get_data/') + len('/api/get_data/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/punekar_data/' in api_url:
                    api_type = 'punekar_data'
                    start = api_url.find('/api/punekar_data/') + len('/api/punekar_data/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/other-websites/' in api_url:
                    api_type = 'other-websites'
                    start = api_url.find('/api/other-websites/') + len('/api/other-websites/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                elif '/api/zone-officer-data/' in api_url:
                    api_type = 'zone-officer-data'
                    start = api_url.find('/api/zone-officer-data/') + len('/api/zone-officer-data/')
                    end = api_url.find('?lang=en')
                    if start > 0 and end > start:
                        slug = api_url[start:end]
                
                else:
                    # For any other API type, try to extract slug from the last part of the path
                    api_type = 'unknown'
                    path_parts = api_url.split('/')
                    if len(path_parts) > 2:
                        slug = path_parts[-2]  # Second to last part
                
                if slug:
                    api_data.append({
                        'api_url': api_url,
                        'api_type': api_type,
                        'slug': slug
                    })
            
            return api_data
        except Exception as e:
            print(f"Error loading API URLs: {e}")
            return []
    
    def validate_content_for_discovered_urls(self, url):
        """Very lenient validation for discovered URLs - accepts minimal content"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            
            if response.status_code != 200:
                return False, "Non-200 status code"
            
            # Parse with BeautifulSoup
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check for any title (even empty is OK for discovered URLs)
            title = soup.find('title')
            title_text = title.get_text(strip=True) if title else ""
            
            # Check for any text content (very lenient for discovered URLs)
            body_text = soup.get_text(strip=True)
            if len(body_text) < 50:  # Very lenient threshold
                return False, f"Insufficient text content ({len(body_text)} chars)"
            
            # Check for any headings (even 1 is OK)
            headings = soup.find_all(['h1', 'h2', 'h3'])
            meaningful_headings = [h.get_text(strip=True) for h in headings if h.get_text(strip=True)]
            
            # Check for any paragraphs (even 1 is OK)
            paragraphs = soup.find_all('p')
            meaningful_paragraphs = [p.get_text(strip=True) for p in paragraphs if len(p.get_text(strip=True)) > 10]
            
            # Check for "No result found" or similar error messages
            if any(error_msg in body_text.lower() for error_msg in ['no result found', 'no data found', 'empty', 'no content']):
                return False, "Contains error/empty messages"
            
            # Extract page info
            page_info = {
                'url': url,
                'title': title_text,
                'content_length': len(body_text),
                'headings': meaningful_headings[:3],
                'paragraphs_count': len(meaningful_paragraphs),
                'first_paragraph': meaningful_paragraphs[0][:200] if meaningful_paragraphs else ""
            }
            
            return True, page_info
            
        except Exception as e:
            return False, f"Error: {str(e)}"
    
    def find_working_frontend_url(self, api_url, api_type, api_slug):
        """Find working frontend URL using discovered URLs as reference - SAME LOGIC AS SUCCESSFUL RUN"""
        if not api_slug:
            return None, "No slug provided"
        
        # Strategy 1: Check known working patterns first
        if api_slug in self.known_working_patterns:
            known_url = f"https://www.pmc.gov.in{self.known_working_patterns[api_slug]}"
            is_valid, result = self.validate_content_for_discovered_urls(known_url)
            if is_valid:
                return known_url, result
        
        # Strategy 2: Look for exact match in discovered URLs
        exact_matches = []
        for discovered_url_info in self.discovered_urls:
            if discovered_url_info['slug'] == api_slug:
                exact_matches.append(discovered_url_info)
        
        if exact_matches:
            for match in exact_matches:
                is_valid, result = self.validate_content_for_discovered_urls(match['url'])
                if is_valid:
                    return match['url'], result
        
        # Strategy 3: Try alternative slug variations in discovered URLs
        alternative_slugs = self.generate_alternative_slugs(api_slug)
        for alt_slug in alternative_slugs:
            for discovered_url_info in self.discovered_urls:
                if discovered_url_info['slug'] == alt_slug:
                    is_valid, result = self.validate_content_for_discovered_urls(discovered_url_info['url'])
                    if is_valid:
                        return discovered_url_info['url'], result
        
        # Strategy 4: Try direct patterns with discovered slugs
        for discovered_url_info in self.discovered_urls:
            if discovered_url_info['slug'] == api_slug:
                # Try direct pattern: /en/slug
                direct_url = f"https://www.pmc.gov.in/en/{api_slug}"
                is_valid, result = self.validate_content_for_discovered_urls(direct_url)
                if is_valid:
                    return direct_url, result
        
        return None, "No working frontend URL found"
    
    def generate_alternative_slugs(self, slug):
        """Generate alternative slug variations"""
        alternatives = []
        
        # Remove common suffixes
        if slug.endswith('_management'):
            alternatives.append(slug.replace('_management', ''))
        if slug.endswith('-permission'):
            alternatives.append(slug.replace('-permission', ''))
        
        # Handle underscores and hyphens
        if '_' in slug:
            alternatives.append(slug.replace('_', '-'))
        if '-' in slug:
            alternatives.append(slug.replace('-', '_'))
        
        # Remove numbers at the end
        if re.search(r'\d+$', slug):
            alternatives.append(re.sub(r'\d+$', '', slug))
        
        return alternatives
    
    def create_complete_mappings(self):
        """Create mappings for ALL API URLs - INCLUDING THE 34 MISSED ONES"""
        api_data = self.load_all_api_urls()
        
        print(f"Processing {len(api_data)} API URLs (ALL types including the 34 missed ones)...")
        print("=" * 60)
        
        # Group by API type for better reporting
        api_types = {}
        for data in api_data:
            api_type = data['api_type']
            if api_type not in api_types:
                api_types[api_type] = []
            api_types[api_type].append(data)
        
        print("API Types found:")
        for api_type, urls in api_types.items():
            print(f"  {api_type}: {len(urls)} URLs")
        
        mappings = []
        
        for i, data in enumerate(api_data, 1):
            api_url = data['api_url']
            api_type = data['api_type']
            api_slug = data['slug']
            
            print(f"\n[{i}/{len(api_data)}] Processing: {api_slug} ({api_type})")
            print(f"  API URL: {api_url}")
            
            frontend_url, result = self.find_working_frontend_url(api_url, api_type, api_slug)
            
            if frontend_url:
                print(f"  ✅ Found: {frontend_url}")
                if isinstance(result, dict):
                    print(f"     Title: {result['title']}")
                    print(f"     Content: {result['content_length']} chars")
                mappings.append({
                    'api_url': api_url,
                    'api_type': api_type,
                    'api_slug': api_slug,
                    'frontend_url': frontend_url,
                    'status': 'Found',
                    'content_info': result
                })
            else:
                print(f"  ❌ Not found: {result}")
                mappings.append({
                    'api_url': api_url,
                    'api_type': api_type,
                    'api_slug': api_slug,
                    'frontend_url': None,
                    'status': result,
                    'content_info': None
                })
        
        return mappings
    
    def save_mappings(self, mappings, json_filename='complete_all_api_mappings_final.json'):
        """Save mappings to JSON file"""
        with open(json_filename, 'w', encoding='utf-8') as f:
            json.dump({
                'total_api_urls': len(mappings),
                'found_mappings': len([m for m in mappings if m['frontend_url']]),
                'mappings': mappings
            }, f, indent=2, ensure_ascii=False)
        print(f"\nMappings saved to {json_filename}")
    
    def save_csv(self, mappings, csv_filename='complete_all_api_mappings_final.csv'):
        """Save mappings to CSV file"""
        with open(csv_filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['API_URL', 'API_Type', 'API_Slug', 'Frontend_URL', 'Status', 'Title', 'Content_Length', 'Headings', 'First_Paragraph']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for mapping in mappings:
                content_info = mapping.get('content_info', {})
                writer.writerow({
                    'API_URL': mapping['api_url'],
                    'API_Type': mapping['api_type'],
                    'API_Slug': mapping['api_slug'],
                    'Frontend_URL': mapping['frontend_url'],
                    'Status': mapping['status'],
                    'Title': content_info.get('title', '') if content_info else '',
                    'Content_Length': content_info.get('content_length', '') if content_info else '',
                    'Headings': ' | '.join(content_info.get('headings', [])) if content_info else '',
                    'First_Paragraph': content_info.get('first_paragraph', '') if content_info else ''
                })
        print(f"CSV saved to {csv_filename}")
    
    def generate_summary_report(self, mappings):
        """Generate a summary report"""
        total = len(mappings)
        found = len([m for m in mappings if m['frontend_url']])
        not_found = total - found
        
        print(f"\n" + "="*60)
        print(f"COMPLETE ALL API MAPPING FINAL SUMMARY")
        print(f"="*60)
        print(f"Total API URLs: {total}")
        print(f"Successfully Mapped: {found} ({found/total*100:.1f}%)")
        print(f"Not Found: {not_found} ({not_found/total*100:.1f}%)")
        
        # Group by API type
        api_type_stats = {}
        for mapping in mappings:
            api_type = mapping['api_type']
            if api_type not in api_type_stats:
                api_type_stats[api_type] = {'total': 0, 'found': 0}
            api_type_stats[api_type]['total'] += 1
            if mapping['frontend_url']:
                api_type_stats[api_type]['found'] += 1
        
        print(f"\nBreakdown by API Type:")
        for api_type, stats in api_type_stats.items():
            found_pct = stats['found'] / stats['total'] * 100 if stats['total'] > 0 else 0
            print(f"  {api_type}: {stats['found']}/{stats['total']} ({found_pct:.1f}%)")
        
        if found > 0:
            print(f"\nExample successful mappings:")
            for mapping in mappings[:5]:
                if mapping['frontend_url']:
                    print(f"  {mapping['api_slug']} ({mapping['api_type']}) → {mapping['frontend_url']}")

def main():
    print("Starting Complete All API Mapper Final for PMC API to Frontend URLs...")
    print("This mapper combines successful logic with improved handling for ALL 374 unique APIs")
    print("Including the 34 previously missed APIs")
    print("Uses discovered URLs from enhanced_pattern_results.json as reference")
    
    mapper = CompleteAllAPIMapperFinal()
    
    # Create mappings
    mappings = mapper.create_complete_mappings()
    
    # Save results
    mapper.save_mappings(mappings)
    mapper.save_csv(mappings)
    
    # Generate summary
    mapper.generate_summary_report(mappings)

if __name__ == "__main__":
    main() 