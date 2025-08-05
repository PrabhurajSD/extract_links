#!/usr/bin/env python3
"""
Final Robust Solution for PMC API to Frontend URL Mapping
Combines all discoveries and provides the most accurate mappings
"""

import json
import csv
import requests
from urllib.parse import urlparse
import re

class FinalRobustSolution:
    def __init__(self):
        self.api_urls = []
        self.discovered_urls = []
        self.mappings = []
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        # Known correct patterns based on our discoveries
        self.correct_patterns = {
            'basic-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'project-initiative-detail-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'garden-detail-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'news-detail-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'theaters-detail-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'election-page': 'https://www.pmc.gov.in/en/b/{slug}',
            'ward': 'https://www.pmc.gov.in/en/b/{slug}',
            'hospital': 'https://www.pmc.gov.in/en/b/{slug}',
            'budgets': 'https://www.pmc.gov.in/en/b/{slug}',
            'listing-api': 'https://www.pmc.gov.in/en/b/{slug}',
            'summary': 'https://www.pmc.gov.in/en/b/{slug}',
            'menu-data': 'https://www.pmc.gov.in/en/b/{slug}',
            'other': 'https://www.pmc.gov.in/en/b/{slug}'
        }
        
        # Special cases where we know the correct pattern
        self.special_cases = {
            'disaster_management': 'https://www.pmc.gov.in/en/d/disaster',
            'disaster': 'https://www.pmc.gov.in/en/d/disaster',
        }
    
    def load_api_urls(self, filename='urls.txt'):
        """Load API URLs from file"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                self.api_urls = [line.strip() for line in f if line.strip()]
            print(f"Loaded {len(self.api_urls)} API URLs")
        except Exception as e:
            print(f"Error loading API URLs: {e}")
            return False
        return True
    
    def load_discovered_urls(self, filename='targeted_discovery_results.json'):
        """Load discovered frontend URLs"""
        try:
            with open(filename, 'r', encoding='utf-8') as f:
                data = json.load(f)
                self.discovered_urls = data['urls']
            print(f"Loaded {len(self.discovered_urls)} discovered URLs")
        except Exception as e:
            print(f"Error loading discovered URLs: {e}")
            return False
        return True
    
    def extract_slug_from_api_url(self, api_url):
        """Extract slug from API URL"""
        if '/api/' not in api_url:
            return None
        
        # Remove query parameters
        base_url = api_url.split('?')[0]
        
        # Extract the slug part
        parts = base_url.split('/')
        for i, part in enumerate(parts):
            if part == 'api':
                if i + 2 < len(parts):
                    slug = parts[i + 2]
                    return slug
        return None
    
    def determine_api_type(self, api_url):
        """Determine the type of API based on URL pattern"""
        if 'basic-page' in api_url:
            return 'basic-page'
        elif 'project-initiative-detail-page' in api_url:
            return 'project-initiative-detail-page'
        elif 'garden-detail-page' in api_url:
            return 'garden-detail-page'
        elif 'theaters-detail-page' in api_url:
            return 'theaters-detail-page'
        elif 'news-detail-page' in api_url:
            return 'news-detail-page'
        elif 'election-page' in api_url:
            return 'election-page'
        elif 'ward' in api_url:
            return 'ward'
        elif 'hospital' in api_url:
            return 'hospital'
        elif 'budgets' in api_url:
            return 'budgets'
        elif 'listing-api' in api_url:
            return 'listing-api'
        elif 'summary' in api_url:
            return 'summary'
        elif 'menu-data' in api_url:
            return 'menu-data'
        else:
            return 'other'
    
    def find_best_frontend_url(self, api_url, api_slug, api_type):
        """Find the best frontend URL using multiple strategies"""
        if not api_slug:
            return None
        
        # Strategy 1: Check special cases first
        if api_slug in self.special_cases:
            return self.special_cases[api_slug]
        
        # Strategy 2: Use discovered URLs for exact match
        exact_matches = []
        for url_info in self.discovered_urls:
            discovered_url = url_info['url']
            discovered_slug = url_info['slug']
            
            if discovered_slug == api_slug:
                exact_matches.append(url_info)
        
        if exact_matches:
            # Prefer /en/b/ pattern for most content types
            for match in exact_matches:
                if '/en/b/' in match['url']:
                    return match['url']
            # Fall back to first exact match
            return exact_matches[0]['url']
        
        # Strategy 3: Use correct pattern based on API type
        if api_type in self.correct_patterns:
            pattern = self.correct_patterns[api_type]
            generated_url = pattern.format(slug=api_slug)
            
            # Verify this URL exists in our discoveries
            for url_info in self.discovered_urls:
                if url_info['url'] == generated_url:
                    return generated_url
        
        # Strategy 4: Try alternative patterns
        alternative_patterns = [
            f"https://www.pmc.gov.in/en/d/{api_slug}",
            f"https://www.pmc.gov.in/b/{api_slug}",
            f"https://www.pmc.gov.in/d/{api_slug}",
            f"https://www.pmc.gov.in/project/{api_slug}",
            f"https://www.pmc.gov.in/news/{api_slug}",
        ]
        
        for pattern in alternative_patterns:
            for url_info in self.discovered_urls:
                if url_info['url'] == pattern:
                    return pattern
        
        # Strategy 5: Fuzzy matching
        api_words = set(re.findall(r'\w+', api_slug.lower()))
        best_match = None
        best_score = 0
        
        for url_info in self.discovered_urls:
            discovered_slug = url_info['slug']
            if discovered_slug:
                discovered_words = set(re.findall(r'\w+', discovered_slug.lower()))
                common_words = api_words & discovered_words
                
                if len(common_words) >= 2 and len(common_words) > best_score:
                    best_score = len(common_words)
                    best_match = url_info['url']
        
        return best_match
    
    def test_url_accessibility(self, url):
        """Test if a URL is accessible and has content"""
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            has_content = len(response.text.strip()) > 100
            is_working = response.status_code == 200 and has_content
            
            return {
                'accessible': is_working,
                'status_code': response.status_code,
                'has_content': has_content,
                'content_length': len(response.text)
            }
        except Exception as e:
            return {
                'accessible': False,
                'status_code': None,
                'has_content': False,
                'content_length': 0,
                'error': str(e)
            }
    
    def create_robust_mappings(self):
        """Create robust mappings using all available strategies"""
        print("Creating robust API to frontend URL mappings...")
        
        for i, api_url in enumerate(self.api_urls):
            if i % 50 == 0:
                print(f"Processing {i}/{len(self.api_urls)} API URLs...")
            
            # Extract slug from API URL
            api_slug = self.extract_slug_from_api_url(api_url)
            api_type = self.determine_api_type(api_url)
            
            # Find best matching frontend URL
            frontend_url = self.find_best_frontend_url(api_url, api_slug, api_type)
            
            # Test accessibility
            accessibility_info = None
            if frontend_url:
                accessibility_info = self.test_url_accessibility(frontend_url)
            
            # Create mapping
            mapping = {
                'api_url': api_url,
                'frontend_url': frontend_url,
                'accessible': accessibility_info['accessible'] if accessibility_info else False,
                'api_slug': api_slug,
                'api_type': api_type,
                'status_code': accessibility_info.get('status_code') if accessibility_info else None,
                'has_content': accessibility_info.get('has_content') if accessibility_info else False,
                'content_length': accessibility_info.get('content_length') if accessibility_info else 0,
                'status': 'Mapped' if frontend_url else 'No Match'
            }
            
            self.mappings.append(mapping)
        
        print(f"Created {len(self.mappings)} mappings")
    
    def save_mappings(self, filename='final_robust_mappings.json'):
        """Save mappings to JSON file"""
        with open(filename, 'w', encoding='utf-8') as f:
            json.dump({
                'total_api_urls': len(self.api_urls),
                'total_discovered_urls': len(self.discovered_urls),
                'total_mappings': len(self.mappings),
                'mappings': self.mappings
            }, f, indent=2, ensure_ascii=False)
        print(f"Mappings saved to {filename}")
    
    def save_csv(self, filename='final_robust_mappings.csv'):
        """Save mappings to CSV file"""
        with open(filename, 'w', newline='', encoding='utf-8') as csvfile:
            fieldnames = ['API_URL', 'Frontend_URL', 'Accessible', 'API_Slug', 'API_Type', 'Status_Code', 'Has_Content', 'Content_Length', 'Status']
            writer = csv.DictWriter(csvfile, fieldnames=fieldnames)
            
            writer.writeheader()
            for mapping in self.mappings:
                writer.writerow({
                    'API_URL': mapping['api_url'],
                    'Frontend_URL': mapping['frontend_url'] or '',
                    'Accessible': 'Yes' if mapping['accessible'] else 'No',
                    'API_Slug': mapping['api_slug'] or '',
                    'API_Type': mapping['api_type'],
                    'Status_Code': mapping['status_code'] or '',
                    'Has_Content': 'Yes' if mapping['has_content'] else 'No',
                    'Content_Length': mapping['content_length'],
                    'Status': mapping['status']
                })
        print(f"CSV saved to {filename}")
    
    def generate_summary_report(self):
        """Generate a comprehensive summary report"""
        total_api = len(self.api_urls)
        total_mapped = len([m for m in self.mappings if m['frontend_url']])
        total_accessible = len([m for m in self.mappings if m['accessible']])
        
        # Breakdown by API type
        type_stats = {}
        for mapping in self.mappings:
            api_type = mapping['api_type']
            if api_type not in type_stats:
                type_stats[api_type] = {'total': 0, 'mapped': 0, 'accessible': 0}
            
            type_stats[api_type]['total'] += 1
            if mapping['frontend_url']:
                type_stats[api_type]['mapped'] += 1
            if mapping['accessible']:
                type_stats[api_type]['accessible'] += 1
        
        # Print summary
        print("\n" + "="*70)
        print("FINAL ROBUST SOLUTION - COMPREHENSIVE MAPPING SUMMARY")
        print("="*70)
        print(f"Total API URLs: {total_api}")
        print(f"Total Discovered Frontend URLs: {len(self.discovered_urls)}")
        print(f"Successfully Mapped: {total_mapped} ({total_mapped/total_api*100:.1f}%)")
        print(f"Accessible Frontend URLs: {total_accessible} ({total_accessible/total_mapped*100:.1f}% of mapped)")
        print("\nBreakdown by API Type:")
        print("-" * 60)
        
        for api_type, stats in type_stats.items():
            mapped_pct = stats['mapped']/stats['total']*100 if stats['total'] > 0 else 0
            accessible_pct = stats['accessible']/stats['mapped']*100 if stats['mapped'] > 0 else 0
            print(f"{api_type:30} | {stats['mapped']:3}/{stats['total']:3} ({mapped_pct:5.1f}%) | {stats['accessible']:3} accessible ({accessible_pct:5.1f}%)")
        
        # Show special cases
        print(f"\nSpecial Cases Handled:")
        print("-" * 40)
        for slug, url in self.special_cases.items():
            print(f"  {slug} -> {url}")
        
        # Show some examples
        print(f"\nExample Successful Mappings:")
        print("-" * 50)
        successful_mappings = [m for m in self.mappings if m['accessible']]
        for i, mapping in enumerate(successful_mappings[:15]):
            print(f"{i+1:2}. {mapping['api_slug']}")
            print(f"    API: {mapping['api_url']}")
            print(f"    Frontend: {mapping['frontend_url']}")
            print(f"    Content Length: {mapping['content_length']}")
            print()

def main():
    print("Starting Final Robust Solution for PMC API to Frontend URL Mapping...")
    
    solution = FinalRobustSolution()
    
    # Load data
    if not solution.load_api_urls():
        print("Failed to load API URLs")
        return
    
    if not solution.load_discovered_urls():
        print("Failed to load discovered URLs")
        return
    
    # Create robust mappings
    solution.create_robust_mappings()
    
    # Save results
    solution.save_mappings()
    solution.save_csv()
    
    # Generate summary
    solution.generate_summary_report()

if __name__ == "__main__":
    main() 