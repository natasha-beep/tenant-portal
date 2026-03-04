#!/usr/bin/env python3
"""Update all template colors from purple to company brand colors"""

import os
import glob

# Color mapping
COLOR_MAP = {
    '#667eea': '#135190',  # Purple to Navy
    '#764ba2': '#009fbd',  # Dark Purple to Teal
    '667eea': '135190',    # Without hash
    '764ba2': '009fbd',    # Without hash
}

def update_file(filepath):
    """Update colors in a single file"""
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
        
        original_content = content
        
        # Replace all color codes
        for old_color, new_color in COLOR_MAP.items():
            content = content.replace(old_color, new_color)
        
        # Write back only if changed
        if content != original_content:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(content)
            return True
        return False
    except Exception as e:
        print(f"Error updating {filepath}: {e}")
        return False

# Find all template files
template_dir = r'c:\Users\Nur Liyana\Desktop\tenant-portal\templates'
html_files = glob.glob(os.path.join(template_dir, '**/*.html'), recursive=True)

print(f"Found {len(html_files)} HTML files to process...")

updated_count = 0
for html_file in html_files:
    if update_file(html_file):
        print(f"✓ Updated: {os.path.relpath(html_file, template_dir)}")
        updated_count += 1
    else:
        print(f"  Skipped: {os.path.relpath(html_file, template_dir)}")

print(f"\nTotal files updated: {updated_count}/{len(html_files)}")
