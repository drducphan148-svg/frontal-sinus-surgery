#!/usr/bin/env python3
"""
Generate all 30 chapter HTML pages from data/chapters.json.
Reads the content field (which contains HTML) and wraps it in the site template.
"""

import json
import re
import os

WEBSITE_DIR = "/Users/phanduc/Desktop/RHINOLOGY 2ND/frontal-sinus-surgery-website"
DATA_FILE = os.path.join(WEBSITE_DIR, "data", "chapters.json")
IMAGES_FILE = os.path.join(WEBSITE_DIR, "data", "images.json")

def slugify(text):
    """Convert heading text to a URL-friendly anchor ID."""
    text = re.sub(r'<[^>]+>', '', text)  # strip any HTML
    slug = text.lower().strip()
    slug = re.sub(r'[^a-z0-9]+', '-', slug)
    slug = slug.strip('-')
    return slug or "heading"

def process_content(content):
    """Add id attributes to all <h2> and <h3> tags.
    Returns (modified_content, [(id, title, level), ...]).
    """
    topics = []
    used_ids = set()

    def replacer(match):
        tag = match.group(1)     # e.g. "h2" or "h3"
        inner = match.group(2)   # text between opening and closing tag
        title = re.sub(r'<[^>]+>', '', inner).strip()

        # generate unique slug
        slug = slugify(title)
        base = slug
        counter = 1
        while slug in used_ids:
            slug = f"{base}-{counter}"
            counter += 1
        used_ids.add(slug)

        topics.append((slug, title, tag))
        return f'<{tag} id="{slug}">{inner}</{tag}>'

    modified = re.sub(r'<(h[23])>(.*?)</\1>', replacer, content, flags=re.DOTALL)
    return modified, topics

def generate_page(ch, prev_num, next_num, section_label):
    """Generate a complete chapter HTML page."""
    num = ch["num"]
    title = ch["title"]
    pages = ch["pages"]
    content = ch["content"]
    
    # Add heading IDs and extract TOC topics
    modified_content, topics = process_content(content)
    topic_count = len([t for t in topics if t[2] == "h2"])
    
    # Generate TOC HTML
    toc_items = ""
    for hid, htitle, tag in topics:
        cls = "toc-h2" if tag == "h2" else "toc-h3"
        toc_items += f'<li><a href="#{hid}" class="{cls}">{htitle}</a></li>'
    
    # Previous / Next navigation
    prev_html = ""
    next_html = ""
    
    section_short = section_label  # e.g. "Section"
    
    if prev_num:
        prev_data = get_chapter_by_num(prev_num)
        if prev_data:
            prev_short = prev_data["short_title"]
            prev_html = f'<a href="chapter-{prev_num}.html" class="prev">&larr; {prev_short}: {truncate_title(prev_data["title"], 40)}</a>'
        else:
            prev_html = '<span></span>'
    else:
        prev_html = '<span></span>'
    
    if next_num:
        next_data = get_chapter_by_num(next_num)
        if next_data:
            next_short = next_data["short_title"]
            next_html = f'<a href="chapter-{next_num}.html" class="next">{next_short}: {truncate_title(next_data["title"], 40)} &rarr;</a>'
    else:
        next_html = '<span></span>'
    
    page = f'''<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>Chapter {num}: {title} - Frontal Sinus Surgery</title>
  <meta name="description" content="Chapter {num}: {title} - Complete text from Frontal Sinus Surgery: A Systematic Approach">
  <link rel="preconnect" href="https://fonts.googleapis.com">
  <link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
  <link href="https://fonts.googleapis.com/css2?family=Montserrat:wght@400;500;600;700&display=swap" rel="stylesheet">
  <link rel="stylesheet" href="css/style.css?v=2">
  <link rel="icon" href="data:image/svg+xml,<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 100 100'><text y='.9em' font-size='90'>📖</text></svg>">
</head>
<body>
<div class="top-bar">ENT Learning Resource &bull; Frontal Sinus Surgery: A Systematic Approach</div>

<header class="site-header">
  <div class="header-inner">
    <a href="index.html" class="site-title">Frontal <span>Sinus</span> Surgery</a>
    <nav class="header-nav">
      <a href="index.html">Home</a>
      <a href="index.html#chapters">All Chapters</a>
    </nav>
    <div class="header-search">
      <input type="text" placeholder="Search..." id="searchBtnTrigger" readonly onclick="openSearch()" />
      <button onclick="openSearch()" aria-label="Search">&#128269;</button>
    </div>
  </div>
</header>

<div class="site-content">
  <div class="breadcrumb">
    <a href="index.html">Home</a> &raquo; <a href="index.html#{section_short}">{section_label}</a> &raquo; Chapter {num}
  </div>
  
  <div class="chapter-header">
    <div class="ch-label">Chapter {num} &bull; {pages} pages &bull; {topic_count} topics</div>
    <h1>{title}</h1>
  </div>
  
  <div class="toc-wrapper">
  <div class="toc-header">
    <span class="toc-title">Contents of the Chapter</span>
    <span class="toc-toggle open">&#9660;</span>
  </div>
  <div class="toc-body open">
    <ul>{toc_items}</ul>
  </div>
</div>
  
  <div class="chapter-nav top-nav">
    {prev_html}
    {next_html}
  </div>
  
  <div class="chapter-content">
    {modified_content}
    
    {build_image_gallery(num)}
  </div>
  
  <div class="chapter-nav bottom-nav">
    {prev_html}
    {next_html}
  </div>
  
  <footer class="site-footer">
  <p>Frontal Sinus Surgery: A Systematic Approach &mdash; Educational Resource for ENT Residents</p>
  <p>Based on the textbook by Lal, Hwang &amp; Lund (Springer, 2019) | <a href="https://github.com/drducphan148-svg/frontal-sinus-surgery" target="_blank">GitHub</a></p>
</footer>
</div>

<div id="searchOverlay" class="search-overlay"></div>
<div id="searchPanel" class="search-panel">
  <div class="search-panel-header">
    <span>Search Chapters</span>
    <input type="text" id="searchInputMain" placeholder="Type keyword..." autocomplete="off" />
    <button class="close-btn" onclick="closeSearch()">&times;</button>
  </div>
  <div id="searchResultsPanel" class="search-results-list"></div>
</div>
<button id="backTop" class="back-top" title="Back to top">&uarr;</button>
<script src="js/app.js?v=2"></script>
</body>
</html>'''
    return page

def truncate_title(title, maxlen=50):
    if len(title) <= maxlen:
        return title
    return title[:maxlen-3] + "..."

def get_chapter_by_num(num):
    for ch in chapters:
        if ch["num"] == num:
            return ch
    return None

# Section labels (for breadcrumb)
SECTION_MAP = {
    (1, 5): "I. Foundations",
    (6, 10): "II. Surgical Approaches & Techniques",
    (11, 15): "III. Management of Complications & Failure",
    (16, 19): "IV. Tumors & Inflammatory Disease",
    (20, 25): "V. Postoperative Care & Outcomes",
    (26, 30): "VI. Special Populations & Topics",
}

def get_section_label(num):
    for (start, end), label in SECTION_MAP.items():
        if start <= num <= end:
            return label
    return "Section"

# ---- Load images ----
images_registry = []
if os.path.exists(IMAGES_FILE):
    with open(IMAGES_FILE, "r", encoding="utf-8") as f:
        images_registry = json.load(f)
    
def build_image_gallery(ch_num):
    """Build HTML for the image gallery of a chapter."""
    chapter_images = [img for img in images_registry if img["ch"] == ch_num]
    if not chapter_images:
        return ""
    
    items_html = ""
    for img in chapter_images:
        label = img.get("label", f"Figure")
        caption = img.get("caption", "")
        filepath = img["file"]
        w = img.get("width", 0)
        h = img.get("height", 0)
        
        caption_html = f'<div class="fig-caption">{label}{": " + caption if caption else ""}</div>'
        
        items_html += f'''<div class="fig-item">
    <a href="{filepath}" class="fig-link" data-label="{label}">
      <img src="{filepath}" alt="{label}" loading="lazy" width="{w}" height="{h}">
    </a>
    {caption_html}
  </div>'''
    
    gallery = f'''<div class="chapter-figures">
  <h2 id="figures-illustrations">Figures &amp; Illustrations</h2>
  <div class="fig-grid">
    {items_html}
  </div>
</div>'''
    return gallery

def get_section_id(num):
    for (start, end), label in SECTION_MAP.items():
        if start <= num <= end:
            return f"sec-{start}"
    return "sec-1"

# Load chapters
with open(DATA_FILE, "r", encoding="utf-8") as f:
    chapters = json.load(f)

print(f"Loaded {len(chapters)} chapters from chapters.json")

# Generate each chapter page
for i, ch in enumerate(chapters):
    num = ch["num"]
    
    # Determine prev/next
    prev_num = chapters[i-1]["num"] if i > 0 else None
    next_num = chapters[i+1]["num"] if i < len(chapters) - 1 else None
    
    section_label = get_section_label(num)
    
    html = generate_page(ch, prev_num, next_num, section_label)
    
    out_path = os.path.join(WEBSITE_DIR, f"chapter-{num}.html")
    with open(out_path, "w", encoding="utf-8") as f:
        f.write(html)
    
    print(f"  ✅ Generated chapter-{num}.html ({section_label})")

print(f"\n🎉 All {len(chapters)} chapter pages generated!")
