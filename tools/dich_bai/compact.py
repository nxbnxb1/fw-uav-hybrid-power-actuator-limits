"""Shrink output PDFs: subset embedded fonts and drop duplicate objects. Usage: compact.py in.pdf out.pdf"""
import fitz, sys
d = fitz.open(sys.argv[1])
d.subset_fonts()
d.save(sys.argv[2], garbage=4, deflate=True, deflate_fonts=True, deflate_images=True, use_objstms=1)
