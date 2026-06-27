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
    {inject_images_into_content(modified_content, topics, [img for img in images_registry if img["ch"] == num], num)}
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

def make_figure_html(img):
    """Build an inline <figure> element for one image."""
    label = img.get("label", "Figure")
    caption = img.get("caption", "")
    filepath = img["file"]
    w = img.get("width", 0)
    h = img.get("height", 0)
    cap_text = f"{label}: {caption}" if caption else label
    fig = f'''<figure class="inline-figure">
  <a href="{filepath}" class="fig-link" data-label="{label}">
    <img src="{filepath}" alt="{label}" loading="lazy" width="{w}" height="{h}">
  </a>
  <figcaption>{cap_text}</figcaption>
</figure>'''
    return fig

def inject_images_into_content(modified_content, topics, chapter_images, ch_num):
    """Insert chapter images inline into the correct content sections.
    
    Strategy:
      - Images with an explicit 'section' field are placed under that heading.
      - Remaining images are distributed proportionally by page order
        across the h2 sections of the chapter.
      - If no h2 headings exist, all images are appended at the end.
    """
    if not chapter_images:
        return modified_content
    
    # Sort by page number (ascending)
    chapter_images.sort(key=lambda x: (x.get("page", 0), x.get("file", "")))
    
    # Separate explicit-section images from auto-distributed ones
    explicit = [img for img in chapter_images if img.get("section")]
    auto = [img for img in chapter_images if not img.get("section")]
    
    # Get h2 heading IDs (major sections)
    h2_ids = [hid for hid, title, tag in topics if tag == "h2"]
    
    if not h2_ids:
        # No sections: append everything at the end
        all_html = "\n".join(make_figure_html(img) for img in chapter_images)
        return modified_content + "\n\n" + all_html
    
    # ---- Assign auto images to sections proportionally ----
    section_images = {hid: [] for hid in h2_ids}
    
    if auto:
        num_sections = len(h2_ids)
        for i, img in enumerate(auto):
            # Distribute proportionally: first images → first sections
            idx = (i * num_sections) // len(auto)
            if idx >= num_sections:
                idx = num_sections - 1
            section_images[h2_ids[idx]].append(img)
    
    # ---- Add explicit-section images ----
    for img in explicit:
        sec = img["section"]
        if sec in section_images:
            section_images[sec].append(img)
        elif h2_ids:
            # Fallback: put under first section
            section_images[h2_ids[0]].append(img)
    
    # ---- Inject images into content (reverse order to preserve positions) ----
    result = modified_content
    
    for i in range(len(h2_ids) - 1, -1, -1):
        hid = h2_ids[i]
        imgs = section_images.get(hid, [])
        if not imgs:
            continue
        
        images_block = "\n".join(make_figure_html(img) for img in imgs)
        
        if i < len(h2_ids) - 1:
            # Place before the **next** h2 heading
            next_hid = h2_ids[i + 1]
            pattern = f'<h2 id="{next_hid}">'
            result = result.replace(pattern, images_block + "\n\n" + pattern, 1)
        else:
            # Last section: place before </div> ending chapter-content
            # Actually just append after last section content
            result += "\n\n" + images_block
    
    return result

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
