"""
Text Stimuli PNG Image Generator

This script generates PNG images for text stimuli (reading passages) with configurable parameters.
Supports \n for new line characters to create paragraph breaks.

Usage:
    Modify the CONFIGURATION section below, then run:
    python generate_text_images.py
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ============================================================================
# CONFIGURATION - Modify these values as needed
# ============================================================================

# Text content - use \n for new lines/paragraph breaks
TEXT_CONTENT = """Karvės pienas - Įžanga\nKai kuriose šalyse, pvz., Jungtinėse Amerikos Valstijose, gerti karvės pieną yra įprastas reiškinys.\nĮsivaizduokite, kad trys mokiniai Ana, Kristoferis ir Semas susitinka vienoje kavinukėje Jungtinėse Amerikos Valstijose. Jos savininkas neseniai iškabino lentelę su užrašu „Nuo balandžio 5 d. pas mus nebegalėsite užsisakyti karvės pieno. Vietoje jo galėsime pasiūlyti pieno pakaitalą, pagamintą iš sojos.“\nAna, Kristoferis ir Semas susidomi, kodėl kavinėje nebebus galima užsisakyti karvės pieno, todėl Ana savo išmaniojo telefono interneto naršyklės paieškos laukelyje įrašo „karvės pienas“. Draugai perskaito pirmąjį rastą šaltinį ir pradeda jį aptarinėti."""

# Output settings
OUTPUT_FILENAME = "Arg_PISACowsMilk_id4_page_1_lt .png"
OUTPUT_DIR = "generated_images/text_stimuli/HUMAN/CowsMilk"

# Font settings
FONT_SIZE = 24  # Font size in pixels
LINE_SPACING = 3.6  # Multiplier for line height (1.0 = single space, 1.5 = 1.5x, etc.)
FONT_PATH = "fonts/JetBrainsMono-Regular.ttf"

# Image dimensions
IMAGE_WIDTH = 1366  # Output image width in pixels
IMAGE_HEIGHT = 1042  # Output image height in pixels

# Colors (RGB tuples)
BACKGROUND_COLOR = (231, 230, 230)  # Light gray
TEXT_COLOR = (0, 0, 0)  # Black

# Text positioning offsets (in pixels)
HORIZONTAL_OFFSET = 10  # Positive = move right, Negative = move left
VERTICAL_OFFSET = 0  # Positive = move down, Negative = move up

# Margins (in pixels)
MARGIN_LEFT = 110
MARGIN_RIGHT = 120
MARGIN_TOP = 93
MARGIN_BOTTOM = 10

# Fixation dot settings (black dot with white middle in bottom right)
ENABLE_FIXATION_DOT = True  # Set to False to disable the dot
DOT_OUTER_RADIUS = 9  # Radius of black outer circle (in pixels)
DOT_INNER_RADIUS = 3  # Radius of white inner circle (in pixels)
DOT_X_OFFSET = 100  # Distance from right edge (in pixels)
DOT_Y_OFFSET = 80  # Distance from bottom edge (in pixels)
DOT_OUTER_COLOR = (0, 0, 0)  # Black
DOT_INNER_COLOR = (255, 255, 255)  # White

# ============================================================================
# SCRIPT LOGIC - Do not modify below unless you know what you're doing
# ============================================================================


def wrap_text(text, font, max_width):
    """
    Wrap text to fit within a maximum width.
    Handles \n as explicit line breaks.
    """
    lines = []

    # First split by explicit newlines
    paragraphs = text.split("\n")

    for paragraph in paragraphs:
        if not paragraph.strip():
            # Empty line (blank line between paragraphs)
            lines.append("")
            continue

        words = paragraph.split()
        if not words:
            lines.append("")
            continue

        current_line = words[0]

        for word in words[1:]:
            test_line = current_line + " " + word
            bbox = font.getbbox(test_line)
            width = bbox[2] - bbox[0]

            if width <= max_width:
                current_line = test_line
            else:
                lines.append(current_line)
                current_line = word

        lines.append(current_line)

    return lines


def generate_text_image(
    text=TEXT_CONTENT,
    output_path=None,
    font_size=FONT_SIZE,
    line_spacing=LINE_SPACING,
    h_offset=HORIZONTAL_OFFSET,
    v_offset=VERTICAL_OFFSET,
    font_path=FONT_PATH,
    image_width=IMAGE_WIDTH,
    image_height=IMAGE_HEIGHT,
    bg_color=BACKGROUND_COLOR,
    text_color=TEXT_COLOR,
    margin_left=MARGIN_LEFT,
    margin_right=MARGIN_RIGHT,
    margin_top=MARGIN_TOP,
    margin_bottom=MARGIN_BOTTOM,
    enable_fixation_dot=ENABLE_FIXATION_DOT,
    dot_outer_radius=DOT_OUTER_RADIUS,
    dot_inner_radius=DOT_INNER_RADIUS,
    dot_x_offset=DOT_X_OFFSET,
    dot_y_offset=DOT_Y_OFFSET,
    dot_outer_color=DOT_OUTER_COLOR,
    dot_inner_color=DOT_INNER_COLOR,
):
    """
    Generate a text image with the specified parameters.

    Args:
        text: The text content (use \n for new lines)
        output_path: Full path for output file (if None, uses OUTPUT_DIR/OUTPUT_FILENAME)
        font_size: Font size in pixels
        line_spacing: Line height multiplier
        h_offset: Horizontal offset (positive=right, negative=left)
        v_offset: Vertical offset (positive=down, negative=up)
        font_path: Path to the font file
        image_width: Image width in pixels
        image_height: Image height in pixels
        bg_color: Background color (RGB tuple)
        text_color: Text color (RGB tuple)
        margin_left: Left margin in pixels
        margin_right: Right margin in pixels
        margin_top: Top margin in pixels
        margin_bottom: Bottom margin in pixels

    Returns:
        Path to the generated image
    """

    # Set default output path if not provided
    if output_path is None:
        output_path = os.path.join(OUTPUT_DIR, OUTPUT_FILENAME)

    # Ensure output directory exists
    output_dir = os.path.dirname(output_path)
    if output_dir and not os.path.exists(output_dir):
        os.makedirs(output_dir)

    # Load font
    try:
        font = ImageFont.truetype(font_path, font_size)
    except OSError:
        print(f"Warning: Could not load font '{font_path}'. Using default font.")
        font = ImageFont.load_default()

    # Create image
    image = Image.new("RGB", (image_width, image_height), bg_color)
    draw = ImageDraw.Draw(image)

    # Calculate text area
    text_area_width = image_width - margin_left - margin_right
    text_area_height = image_height - margin_top - margin_bottom

    # Wrap text
    lines = wrap_text(text, font, text_area_width)

    # Calculate line height
    sample_bbox = font.getbbox("Ag")
    base_line_height = sample_bbox[3] - sample_bbox[1]
    line_height = int(base_line_height * line_spacing)

    # Calculate starting position
    start_x = margin_left + h_offset
    start_y = margin_top + v_offset

    # Draw text
    y = start_y
    for line in lines:
        if y + line_height > image_height - margin_bottom:
            print(f"Warning: Text exceeds image boundaries at line: '{line[:30]}...'")
            break

        draw.text((start_x, y), line, font=font, fill=text_color)
        y += line_height

    # Draw fixation dot (black dot with white middle in bottom right corner)
    if enable_fixation_dot:
        # Calculate dot position (bottom right corner)
        dot_center_x = image_width - dot_x_offset
        dot_center_y = image_height - dot_y_offset

        # Draw outer black circle
        outer_bbox = [
            dot_center_x - dot_outer_radius,
            dot_center_y - dot_outer_radius,
            dot_center_x + dot_outer_radius,
            dot_center_y + dot_outer_radius,
        ]
        draw.ellipse(outer_bbox, fill=dot_outer_color)

        # Draw inner white circle
        inner_bbox = [
            dot_center_x - dot_inner_radius,
            dot_center_y - dot_inner_radius,
            dot_center_x + dot_inner_radius,
            dot_center_y + dot_inner_radius,
        ]
        draw.ellipse(inner_bbox, fill=dot_inner_color)

    # Save image
    image.save(output_path, "PNG")
    print(f"Image saved to: {output_path}")

    return output_path


def main():
    """Main function - generates image with current configuration."""
    print("=" * 60)
    print("Text Stimuli PNG Image Generator")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Font size: {FONT_SIZE}px")
    print(f"  Line spacing: {LINE_SPACING}x")
    print(f"  Horizontal offset: {HORIZONTAL_OFFSET}px")
    print(f"  Vertical offset: {VERTICAL_OFFSET}px")
    print(f"  Image size: {IMAGE_WIDTH}x{IMAGE_HEIGHT}px")
    print(f"  Output: {OUTPUT_DIR}/{OUTPUT_FILENAME}")
    print()

    generate_text_image()

    print("\nDone!")


if __name__ == "__main__":
    main()
