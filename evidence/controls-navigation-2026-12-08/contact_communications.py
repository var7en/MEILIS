from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent
rows = [('communications', 'quick-functions'), ('communications', 'optional-shortcuts-full'),
        ('communications', 'navigation'), ('communications', 'phone-unavailable'),
        ('communications', 'sms-full'), ('ram', 'quick-functions'),
        ('ram', 'sms-unavailable')]
sheet = Image.new('RGB', (744, len(rows) * 430), '#e7e7e7')
draw = ImageDraw.Draw(sheet)
for row, (folder, stem) in enumerate(rows):
    for style in range(3):
        name = f'navigation-{style}-1.ppm' if stem == 'navigation' else f'{stem}-{style}.ppm'
        frame = Image.open(out / folder / name).convert('RGB').resize((240, 400))
        x, y = style * 248, row * 430
        draw.text((x + 4, y + 7), f'{folder}/{stem}: {style}', fill='black')
        sheet.paste(frame, (x, y + 26))
sheet.save(out / 'communications-contact.png')
print('PASS contact sheet: final disk/RAM communications frames')
