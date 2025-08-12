from PIL import Image, ImageDraw

def create_icon():
    # Create base image
    size = 256
    img = Image.new('RGBA', (size, size), (0, 0, 0, 0))  # Transparent background
    draw = ImageDraw.Draw(img)
    
    # Calculate envelope dimensions
    margin = size // 8
    
    # Points for main envelope body
    envelope_body = [
        (margin, size//3),  # Top left
        (size//2, size*2//3),  # Bottom middle
        (size - margin, size//3),  # Top right
        (size - margin, size*3//4),  # Bottom right
        (margin, size*3//4),  # Bottom left
        (margin, size//3),  # Back to top left
    ]
    
    # Points for top flap
    envelope_flap = [
        (margin, size//3),  # Start at top left
        (size//2, size//4),  # Top middle
        (size - margin, size//3),  # End at top right
    ]
    
    # Draw envelope
    draw.polygon(envelope_body, fill='black')  # Envelope body
    draw.line(envelope_flap, fill='black', width=3)  # Top flap
    
    # Create different sizes for icon
    # Ensure all standard Windows icon sizes
    sizes = [(16,16), (20,20), (24,24), (32,32), (40,40), (48,48), (64,64), (96,96), (128,128), (256,256)]
    img.save('correo.ico', format='ICO', sizes=sizes)
    
    print("Icon created successfully!")

if __name__ == '__main__':
    create_icon() 