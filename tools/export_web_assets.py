"""Convert the cutout and background plate to the WebP files the page loads.
Usage: python tools/export_web_assets.py mindvidia-cutout.png stage-background-plate.jpg
Requires: pip install pillow
"""
import sys
from PIL import Image
Image.open(sys.argv[1]).save('app/mindvidia.webp','WEBP',quality=88,method=6)
bg=Image.open(sys.argv[2]);bg=bg.resize((1800,round(1800*bg.height/bg.width)),Image.LANCZOS);bg.save('app/stage.webp','WEBP',quality=80,method=6)
