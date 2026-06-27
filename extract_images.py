#!/usr/bin/env python3
"""
Extract all images from the 30 chapter PDFs and save them to images/ch{N}/.
Also creates data/images.json metadata file.
"""

import fitz
import os
import glob
import json
import re

WEBSITE_DIR = "/Users/phanduc/Desktop/RHINOLOGY 2ND/frontal-sinus-surgery-website"
PDF_BASE = "/Users/phanduc/Desktop/RHINOLOGY 2ND/Frontal Sinus Surgery _ A Systematic Approach -- Devyani Lal; Peter H Hwang; Valerie J Lund -- 1st ed_ 2019, Cham, 2019"

# ---- Step 1: Map chapter numbers to PDF files ----
chapter_pdfs = {}
for dirpath, dirnames, filenames in os.walk(PDF_BASE):
    for fn in filenames:
        if fn.endswith(".pdf") and fn[0].isdigit():
            try:
                ch_num = int(fn.split("_")[0])
                chapter_pdfs[ch_num] = os.path.join(dirpath, fn)
            except ValueError:
                pass

print(f"Found {len(chapter_pdfs)} chapter PDFs")
for ch in sorted(chapter_pdfs):
    basename = os.path.basename(chapter_pdfs[ch])
    print(f"  Ch {ch:>2} -> {basename[:60]}")

# ---- Step 2: Extract images ----
MIN_SIZE = 120  # Minimum dimension in px to skip tiny icons
MIN_FILE_SIZE = 5000  # Minimum file size in bytes to keep (5KB)

# Create images dir
images_dir = os.path.join(WEBSITE_DIR, "images")
os.makedirs(images_dir, exist_ok=True)

image_registry = []  # For images.json

for ch_num in sorted(chapter_pdfs.keys()):
    pdf_path = chapter_pdfs[ch_num]
    
    # Create chapter image directory
    ch_img_dir = os.path.join(images_dir, f"ch{ch_num}")
    os.makedirs(ch_img_dir, exist_ok=True)
    
    # Clear existing images (fresh extract)
    for f in os.listdir(ch_img_dir):
        fp = os.path.join(ch_img_dir, f)
        if os.path.isfile(fp):
            os.remove(fp)
    
    doc = fitz.open(pdf_path)
    img_counter = 0
    
    for page_num in range(doc.page_count):
        page = doc[page_num]
        images = page.get_images(full=True)
        
        for img_info in images:
            xref = img_info[0]
            base = doc.extract_image(xref)
            w, h = base["width"], base["height"]
            
            # Filter: skip tiny images (icons, decorations)
            if w < MIN_SIZE or h < MIN_SIZE:
                continue
            if len(base["image"]) < MIN_FILE_SIZE:
                continue
            
            img_counter += 1
            ext = base["ext"]
            if ext == "jpeg":
                ext = "jpg"
            
            filename = f"img-{img_counter:03d}.{ext}"
            filepath = os.path.join(ch_img_dir, filename)
            
            with open(filepath, "wb") as f:
                f.write(base["image"])
            
            image_registry.append({
                "ch": ch_num,
                "page": page_num + 1,
                "file": f"images/ch{ch_num}/{filename}",
                "width": w,
                "height": h,
                "caption": "",  # To be filled manually
                "label": f"Figure {ch_num}.{img_counter}",
                "section": ""  # Optional: heading ID to place image inline under
            })
    
    doc.close()
    print(f"  Ch {ch_num:>2}: extracted {img_counter} images -> images/ch{ch_num}/")

# ---- Step 3: Save registry ----
registry_path = os.path.join(WEBSITE_DIR, "data", "images.json")
with open(registry_path, "w", encoding="utf-8") as f:
    json.dump(image_registry, f, indent=2)

print(f"\nTotal images extracted: {len(image_registry)}")
print(f"Registry saved to: data/images.json")
