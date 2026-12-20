from pathlib import Path
from PIL import Image, ImageDraw

out = Path(__file__).resolve().parent
frames = out/'communications-final'
rows = [('settings-main', 'Settings main'), ('adaptive-overview', 'Capabilities'),
        ('adaptive-help', 'Help'), ('adaptive-service', 'Save detail')]
sheet = Image.new('RGB', (744, 1720), '#e7e7e7')
draw = ImageDraw.Draw(sheet)
for row, (stem, title) in enumerate(rows):
    for style in range(3):
        name = f'{stem}-{style}-6.ppm' if stem == 'adaptive-service' else f'{stem}-{style}.ppm'
        frame = Image.open(frames/name).convert('RGB')
        frame = frame.resize((240,400))
        x,y = style*248,row*430
        draw.text((x+4,y+7), f'{title}: {style}', fill='black')
        sheet.paste(frame, (x,y+26))
sheet.save(out/'settings-final-contact.png')
print('PASS contact sheet of final guest frames created')
