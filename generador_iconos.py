import os
import argparse
import io
from PIL import Image
import fitz  # PyMuPDF, no requiere instalación compleja en Windows

# Configuración de los tamaños según la guía
# Formato: "nombre_archivo": (ancho, alto, requiere_padding)
# requiere_padding=True asegura que si el destino no es cuadrado (ej. Twitter Card),
# el logo no se deforme, sino que se centre en un fondo transparente o de color.
SIZES = {
    # Web / Favicons
    "favicon-16.png": (16, 16, False),
    "favicon-32.png": (32, 32, False),
    "favicon-48.png": (48, 48, False),
    "favicon-96.png": (96, 96, False),
    
    # Apple
    "apple-touch-icon.png": (180, 180, False),
    "app-store.png": (1024, 1024, False), # Apple Store
    
    # Android / PWA
    "play-store.png": (512, 512, False),
    "icon-192.png": (192, 192, False),
    "icon-512.png": (512, 512, False),
    
    # Windows
    "windows-tile-150.png": (150, 150, False),
    "windows-tile-310.png": (310, 310, False),
    
    # macOS
    "macos-app.png": (1024, 1024, False),
    
    # Redes Sociales
    "og-image.png": (1200, 630, True),          # Open Graph (Facebook, Discord, LinkedIn)
    "twitter-card.png": (1200, 675, True),      # Twitter/X
    "instagram-profile.png": (320, 320, False),
    "instagram-post.png": (1080, 1080, True),
    "instagram-story.png": (1080, 1920, True),
    "linkedin-logo.png": (300, 300, False),
    "linkedin-banner.png": (1128, 191, True),
    "youtube-avatar.png": (800, 800, False),
    "youtube-banner.png": (2560, 1440, True),
    "github-avatar.png": (500, 500, False),
}

def render_svg_to_pil(svg_path, size):
    """
    Renderiza el SVG original a un tamaño específico en memoria
    y lo devuelve como un objeto Image de Pillow.
    """
    doc = fitz.open(svg_path)
    page = doc.load_page(0)
    
    # Calculamos el zoom para que el lado más largo mida "size"
    zoom = size / max(page.rect.width, page.rect.height)
    mat = fitz.Matrix(zoom, zoom)
    pix = page.get_pixmap(matrix=mat, alpha=True)
    
    return Image.open(io.BytesIO(pix.tobytes("png"))).convert("RGBA")

def create_padded_image(img, target_width, target_height, padding=True):
    """
    Crea un lienzo del tamaño destino y centra la imagen dentro de él sin deformarla.
    Si padding es True, ocupa el 90% del lienzo. Si es False, ocupa el 100%.
    """
    scale = min(target_width / img.width, target_height / img.height)
    factor = 0.9 if padding else 1.0
    new_w = int(img.width * scale * factor)
    new_h = int(img.height * scale * factor)
    
    resized_img = img.resize((new_w, new_h), Image.Resampling.LANCZOS)
    
    # Lienzo transparente
    canvas = Image.new("RGBA", (target_width, target_height), (255, 255, 255, 0))
    
    # Centrar
    offset_x = (target_width - new_w) // 2
    offset_y = (target_height - new_h) // 2
    canvas.paste(resized_img, (offset_x, offset_y), resized_img)
    
    return canvas

def generate_icons(svg_path, output_dir):
    if not os.path.exists(svg_path):
        print(f"Error: No se encontró el archivo '{svg_path}'")
        return

    os.makedirs(output_dir, exist_ok=True)
    
    # 1. Procesar todos los archivos PNG (renderizamos desde el SVG para máxima calidad)
    print("Generando archivos PNG...")
    for filename, (width, height, needs_padding) in SIZES.items():
        output_path = os.path.join(output_dir, filename)
        
        # Renderizamos grande y adaptamos al formato rectangular/irregular sin deformar
        base_img = render_svg_to_pil(svg_path, max(width, height))
        final_img = create_padded_image(base_img, width, height, padding=needs_padding)
        final_img.save(output_path, "PNG")
            
        print(f" - Creado: {filename} ({width}x{height})")

    # 2. Generar el favicon.ico (contiene múltiples tamaños)
    print("\nGenerando favicon.ico...")
    ico_path = os.path.join(output_dir, "favicon.ico")
    ico_sizes = [(16, 16), (32, 32), (48, 48), (64, 64)]
    
    # Generamos la versión más grande para el ICO y le adjuntamos el resto
    base_ico_img = render_svg_to_pil(svg_path, 64)
    base_ico_img.save(ico_path, format="ICO", sizes=ico_sizes)
    print(f" - Creado: favicon.ico (con tamaños 16, 32, 48 y 64)")
    
    print(f"\n¡Éxito! Todos los iconos se han guardado en la carpeta '{output_dir}'.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generador de iconos a partir de un logo en SVG.")
    parser.add_argument("svg_file", help="Ruta al archivo SVG de entrada (ej: logo.svg)")
    parser.add_argument("-o", "--output", default="exports", help="Carpeta de salida (por defecto: 'exports')")
    
    args = parser.parse_args()
    generate_icons(args.svg_file, args.output)
