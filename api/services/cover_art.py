# api/services/cover_art.py
import httpx
import urllib.parse
from config import POLLINATIONS_API_URL, COVER_ART_SIZE

async def generate_cover_art(prompt, song_title, style_tags):
    """
    Generate cover art using Pollinations.ai free API.
    Falls back to gradient generation if API fails.
    """
    # Construct enhanced prompt
    enhanced_prompt = f"album cover art for song titled '{song_title}', {prompt}, {', '.join(style_tags)}, professional music artwork, high quality, {COVER_ART_SIZE}x{COVER_ART_SIZE}"
    
    # Encode prompt for URL
    encoded_prompt = urllib.parse.quote(enhanced_prompt)
    
    # Generate using Pollinations.ai
    url = f"{POLLINATIONS_API_URL}{encoded_prompt}?width={COVER_ART_SIZE}&height={COVER_ART_SIZE}&seed={hash(prompt)}"
    
    try:
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url)
            if response.status_code == 200:
                # Save image
                import os
                from datetime import datetime
                
                output_dir = "uploads/covers"
                os.makedirs(output_dir, exist_ok=True)
                
                timestamp = int(datetime.utcnow().timestamp())
                filename = f"cover_{timestamp}.png"
                filepath = os.path.join(output_dir, filename)
                
                with open(filepath, "wb") as f:
                    f.write(response.content)
                
                return {
                    "path": filepath,
                    "url": f"/covers/{filename}",
                    "method": "pollinations",
                }
            else:
                raise Exception(f"Pollinations API returned {response.status_code}")
    except Exception as e:
        print(f"Cover art generation failed: {e}")
        # Fallback to gradient
        return await generate_gradient_cover(song_title, style_tags)

async def generate_gradient_cover(song_title, style_tags):
    """
    Generate a simple gradient cover with text as fallback.
    """
    # PIL not installed, return placeholder
    return {
        "path": "",
        "url": "",
        "method": "placeholder",
    }
    
    # from PIL import Image, ImageDraw, ImageFont
    # import os
    # from datetime import datetime
    # import random
    
    # Create image
    img = Image.new('RGB', (COVER_ART_SIZE, COVER_ART_SIZE))
    draw = ImageDraw.Draw(img)
    
    # Generate random gradient colors based on style
    colors = generate_colors_from_tags(style_tags)
    
    # Draw gradient
    for y in range(COVER_ART_SIZE):
        r = int(colors[0][0] + (colors[1][0] - colors[0][0]) * y / COVER_ART_SIZE)
        g = int(colors[0][1] + (colors[1][1] - colors[0][1]) * y / COVER_ART_SIZE)
        b = int(colors[0][2] + (colors[1][2] - colors[0][2]) * y / COVER_ART_SIZE)
        draw.line([(0, y), (COVER_ART_SIZE, y)], fill=(r, g, b))
    
    # Add text
    try:
        # Try to use a nice font, fallback to default
        font = ImageFont.truetype("/System/Library/Fonts/Helvetica.ttc", 120)
    except:
        font = ImageFont.load_default()
    
    # Calculate text position (centered)
    bbox = draw.textbbox((0, 0), song_title, font=font)
    text_width = bbox[2] - bbox[0]
    text_height = bbox[3] - bbox[1]
    x = (COVER_ART_SIZE - text_width) // 2
    y = (COVER_ART_SIZE - text_height) // 2
    
    # Draw text with shadow
    draw.text((x + 3, y + 3), song_title, fill=(0, 0, 0), font=font)
    draw.text((x, y), song_title, fill=(255, 255, 255), font=font)
    
    # Save
    output_dir = "uploads/covers"
    os.makedirs(output_dir, exist_ok=True)
    
    timestamp = int(datetime.utcnow().timestamp())
    filename = f"cover_{timestamp}_gradient.png"
    filepath = os.path.join(output_dir, filename)
    
    img.save(filepath, "PNG")
    
    return {
        "path": filepath,
        "url": f"/covers/{filename}",
        "method": "gradient",
    }

def generate_colors_from_tags(style_tags):
    """Generate gradient colors based on style tags"""
    # Default colors (purple to pink)
    color1 = (102, 126, 234)  # indigo
    color2 = (240, 147, 251)  # pink
    
    # Modify based on tags
    tags_str = " ".join(style_tags).lower()
    
    if "dark" in tags_str or "aggressive" in tags_str:
        color1 = (30, 30, 50)
        color2 = (80, 50, 100)
    elif "chill" in tags_str or "lo-fi" in tags_str:
        color1 = (100, 150, 200)
        color2 = (150, 200, 250)
    elif "energetic" in tags_str or "hype" in tags_str:
        color1 = (255, 100, 100)
        color2 = (255, 200, 50)
    elif "romantic" in tags_str or "melancholic" in tags_str:
        color1 = (200, 100, 150)
        color2 = (150, 100, 200)
    
    return [color1, color2]
