"""
Instruction Screen PNG Image Generator

This script generates PNG images for instruction screens (welcome, consent, instruction_1/2/3, etc.)
with configurable parameters.

Supports:
- \n for new line characters to create paragraph breaks
- **bold** text markers for bold text

Usage:
    Modify the CONFIGURATION section below, then run:
    python generate_instruction_screen_images.py
"""

from PIL import Image, ImageDraw, ImageFont
import os
import re

# ============================================================================
# CONFIGURATION - Modify these values as needed
# ============================================================================

# Text content - use \n for new lines/paragraph breaks, **text** for bold
TEXT_CONTENT = """Skaitysite keletą skirtingų tipų tekstų ir atsakysite į teksto suvokimo klausimus. Tekstai skiriasi savo turiniu ir išdėstymu. Kai kurie iš jų yra ilgesni, kiti – trumpesni. Tekstuose gali būti neįprastų žodžių, o patys tekstai yra skirtingų stilių ir sudėtingumo. Gali būti, kad jums sunkiai seksis suprasti kai kuriuos tekstų aspektus, tačiau tai natūralu. Klausimai taip pat yra įvairūs. Kai kurie yra sudėtingesni, o kiti gali būti lengvesni.\nKiekvieną tekstą skaitykite natūraliai, taip, kaip paprastai skaitote. Skaitykite tyliai. Kiekvieną tekstą skaitykite vieną kartą.\nNorėdami tęsti, pažiūrėkite į juodą tašką apatiniame dešiniajame ekrano kampe ir paspauskite tarpo klavišą."""

# Output settings
OUTPUT_FILENAME = "instruction_screen_1_LT.png"
OUTPUT_DIR = "generated_images/instruction_screens"

# Font settings
FONT_SIZE = 24  # Font size in pixels (40-42px recommended)
LINE_SPACING = 3.8  # Multiplier for line height
FONT_REGULAR_PATH = "fonts/JetBrainsMono-Regular.ttf"
FONT_BOLD_PATH = "fonts/JetBrainsMono-Bold.ttf"

# Image dimensions
IMAGE_WIDTH = 1366  # Output image width in pixels
IMAGE_HEIGHT = 1042  # Output image height in pixels

# Colors (RGB tuples)
BACKGROUND_COLOR = (231, 230, 230)  # Light gray
TEXT_COLOR = (0, 0, 0)  # Black

# Text positioning offsets (in pixels)
HORIZONTAL_OFFSET = 0  # Positive = move right, Negative = move left
VERTICAL_OFFSET = 0  # Positive = move down, Negative = move up

# Margins (in pixels)
MARGIN_LEFT = 85
MARGIN_RIGHT = 85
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


def parse_text_with_formatting(text):
    """
    Parse text and extract formatting information.
    Returns a list of (text, is_bold) tuples for each segment.
    """
    # Pattern to match **bold** text
    pattern = r"\*\*(.+?)\*\*"

    segments = []
    last_end = 0

    for match in re.finditer(pattern, text):
        # Add text before the bold section
        if match.start() > last_end:
            segments.append((text[last_end : match.start()], False))
        # Add the bold text
        segments.append((match.group(1), True))
        last_end = match.end()

    # Add remaining text
    if last_end < len(text):
        segments.append((text[last_end:], False))

    return segments


def wrap_text_with_formatting(text, font_regular, font_bold, max_width):
    """
    Wrap text to fit within a maximum width, preserving formatting.
    Handles \n as explicit line breaks.
    Returns list of lines, where each line is a list of (text, is_bold) segments.
    """
    lines = []

    # First split by explicit newlines
    paragraphs = text.split("\n")

    for paragraph in paragraphs:
        if not paragraph.strip():
            # Empty line (blank line between paragraphs)
            lines.append([("", False)])
            continue

        # Parse formatting in this paragraph
        segments = parse_text_with_formatting(paragraph)

        current_line = []
        current_width = 0

        for segment_text, is_bold in segments:
            font = font_bold if is_bold else font_regular
            words = segment_text.split()

            for word in words:
                word_bbox = font.getbbox(word + " ")
                word_width = word_bbox[2] - word_bbox[0]

                if current_width + word_width <= max_width:
                    if current_line and current_line[-1][1] == is_bold:
                        # Same formatting, append to last segment
                        current_line[-1] = (current_line[-1][0] + word + " ", is_bold)
                    else:
                        current_line.append((word + " ", is_bold))
                    current_width += word_width
                else:
                    # Start new line
                    if current_line:
                        lines.append(current_line)
                    current_line = [(word + " ", is_bold)]
                    word_bbox = font.getbbox(word + " ")
                    current_width = word_bbox[2] - word_bbox[0]

        if current_line:
            lines.append(current_line)

    return lines


def generate_instruction_image(
    text=TEXT_CONTENT,
    output_path=None,
    font_size=FONT_SIZE,
    line_spacing=LINE_SPACING,
    h_offset=HORIZONTAL_OFFSET,
    v_offset=VERTICAL_OFFSET,
    font_regular_path=FONT_REGULAR_PATH,
    font_bold_path=FONT_BOLD_PATH,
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
    Generate an instruction screen image with the specified parameters.

    Args:
        text: The text content (use \n for new lines, **text** for bold)
        output_path: Full path for output file (if None, uses OUTPUT_DIR/OUTPUT_FILENAME)
        font_size: Font size in pixels
        line_spacing: Line height multiplier
        h_offset: Horizontal offset (positive=right, negative=left)
        v_offset: Vertical offset (positive=down, negative=up)
        font_regular_path: Path to the regular font file
        font_bold_path: Path to the bold font file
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

    # Load fonts
    try:
        font_regular = ImageFont.truetype(font_regular_path, font_size)
    except OSError:
        print(
            f"Warning: Could not load regular font '{font_regular_path}'. Using default."
        )
        font_regular = ImageFont.load_default()

    try:
        font_bold = ImageFont.truetype(font_bold_path, font_size)
    except OSError:
        print(
            f"Warning: Could not load bold font '{font_bold_path}'. Using regular font for bold."
        )
        font_bold = font_regular

    # Create image
    image = Image.new("RGB", (image_width, image_height), bg_color)
    draw = ImageDraw.Draw(image)

    # Calculate text area
    text_area_width = image_width - margin_left - margin_right

    # Wrap text with formatting
    lines = wrap_text_with_formatting(text, font_regular, font_bold, text_area_width)

    # Calculate line height
    sample_bbox = font_regular.getbbox("Ag")
    base_line_height = sample_bbox[3] - sample_bbox[1]
    line_height = int(base_line_height * line_spacing)

    # Calculate starting position
    start_x = margin_left + h_offset
    start_y = margin_top + v_offset

    # Draw text
    y = start_y
    for line_segments in lines:
        if y + line_height > image_height - margin_bottom:
            print(f"Warning: Text exceeds image boundaries")
            break

        x = start_x
        for segment_text, is_bold in line_segments:
            font = font_bold if is_bold else font_regular
            draw.text((x, y), segment_text, font=font, fill=text_color)
            bbox = font.getbbox(segment_text)
            x += bbox[2] - bbox[0]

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


# ============================================================================
# PREDEFINED INSTRUCTION SCREENS - Uncomment the one you want to generate
# ============================================================================

# These are the Lithuanian instruction screen texts from the experiment
INSTRUCTION_SCREENS = {
    "instruction_screen_1": """Skaitysite keletą skirtingų tipų tekstų ir atsakysite į teksto suvokimo klausimus. Tekstai skiriasi savo turiniu ir išdėstymu. Kai kurie iš jų yra ilgesni, kiti – trumpesni. Tekstuose gali būti neįprastų žodžių, o patys tekstai yra skirtingų stilių ir sudėtingumo. Gali būti, kad jums sunkiai seksis suprasti kai kuriuos tekstų aspektus, tačiau tai natūralu. Klausimai taip pat yra įvairūs. Kai kurie tekstai yra sudėtingesni, o kiti gali būti lengvesni.

Kiekvieną tekstą skaitykite natūraliai, taip, kaip paprastai skaitote. Skaitykite tyliai.

Norėdami tęsti, pažiūrėkite į juodą tašką apatiniame dešiniajame ekrano kampe ir paspauskite **tarpo klavišą**.""",
    "instruction_screen_2": """Tekstai bus paskirstyti per kelis lapus. Prieš atsirandant kiekvienai naujai teksto daliai ekrane, viršutiniame kairiajame ekrano kampe matysite juodą tašką su baltu viduriu. Norėdami pereiti į kitą lapą, turite nukreipti akis į baltą taško centrą. Naudosime tai akių sekimo tikslumui patikrinti. Jei tikslumas bus žemas, gali tekti iš naujo sukalibruoti akių sekimo įrenginį. Eksperimento vykdytojas pasakys, ar to reikia. Jei ne, automatiškai pereisite prie kito teksto.

Baigę skaityti tekstą kiekviename lape, atlikite tą pačią procedūrą, kad keliautumėte toliau. Pažvelkite į **juodą tašką** apatiniame dešiniajame ekrano kampe. Žiūrėdami į šį tašką, paspauskite **tarpo klavišą** ir tuomet atsiras kitas lapas. **Atkreipkite dėmesį, kad negalėsite grįžti į jau perskaitytą lapą.**

Norėdami pereiti į kitą lapą, atlikite anksčiau nurodytą procedūrą.""",
    "instruction_screen_3": """Po kiekvieno teksto jums bus pateikti keli teksto suvokimo klausimai. Kiekvienas klausimas bus pateiktas atskirame lape kartu su keturiais atsakymų variantais. **Teisingas atsakymas yra tik vienas.** Pasirinkite teisingą atsakymo variantą naudodami klaviatūros rodyklių klavišus. Atsakymas, kurį pasirinksite, paryškės. Kai pasirinksite jus tenkinantį atsakymą, paspauskite tarpo klavišą, kad patvirtintumėte pasirinkimą.""",
}


def main():
    """Main function - generates image with current configuration."""
    print("=" * 60)
    print("Instruction Screen PNG Image Generator")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Font size: {FONT_SIZE}px")
    print(f"  Line spacing: {LINE_SPACING}x")
    print(f"  Horizontal offset: {HORIZONTAL_OFFSET}px")
    print(f"  Vertical offset: {VERTICAL_OFFSET}px")
    print(f"  Image size: {IMAGE_WIDTH}x{IMAGE_HEIGHT}px")
    print(f"  Output: {OUTPUT_DIR}/{OUTPUT_FILENAME}")
    print()

    generate_instruction_image()

    print("\nDone!")
    print("\nTo generate predefined instruction screens, you can call:")
    print(
        "  generate_instruction_image(text=INSTRUCTION_SCREENS['instruction_screen_1'], output_path='...')"
    )


if __name__ == "__main__":
    main()
