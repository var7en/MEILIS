from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent
rows = [('functions', 'System functions'), ('shortcuts', 'Optional app shortcuts'),
        ('wifi-unavailable', 'Wi-Fi unavailable'), ('theme-notifications', 'Shade local actions'),
        ('nav-0', 'Gestures'), ('nav-1', 'Back on left'), ('nav-2', 'Back on right')]
sheet = Image.new('RGB', (744, len(rows) * 430), '#e7e7e7')
draw = ImageDraw.Draw(sheet)
for row, (stem, title) in enumerate(rows):
    for style in range(3):
        name = f'nav-set-{style}-{stem[-1]}-selected.ppm' if stem.startswith('nav-') else f'style-{style}-{stem}.ppm'
        frame = Image.open(out / 'controls-final' / name).convert('RGB').resize((240, 400))
        x, y = style * 248, row * 430
        draw.text((x + 4, y + 7), f'{title}: {style}', fill='black')
        sheet.paste(frame, (x, y + 26))
sheet.save(out / 'controls-contact.png')
print('PASS contact sheet of final controls/navigation guest frames created')
