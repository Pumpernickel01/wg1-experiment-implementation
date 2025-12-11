"""
Familiarity Rating Screen PNG Image Generator

This script generates PNG images for familiarity rating screens with question and answer options.
The screens have a specific layout with a question at the top and answer options below.

Supports:
- \n for new line characters in question text
- Configurable number of options (3, 4, 5, or 6)
- Separate styling for question and options

Usage:
    Modify the CONFIGURATION section below, then run:
    python generate_familiarity_screen_images.py
"""

from PIL import Image, ImageDraw, ImageFont
import os

# ============================================================================
# CONFIGURATION - Modify these values as needed
# ============================================================================

# Question and options
QUESTION_TEXT = "Skaitydamas tekstą jaučiausi susierzinęs ar įsitempęs."
OPTIONS = [
    "visiškai sutinku",
    "sutinku",
    "nei sutinku, nei nesutinku",
    "nesutinku",
    "visiškai nesutinku",
]

# Output settings
OUTPUT_FILENAME = "familiarity_rating_screen_6.png"
OUTPUT_DIR = "generated_images/familiarity_screens"

# Font settings
QUESTION_FONT_SIZE = 24  # Font size for question text
OPTION_FONT_SIZE = 24  # Font size for answer options
LINE_SPACING = 3.8  # Multiplier for line height
FONT_PATH = "fonts/JetBrainsMono-Regular.ttf"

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
MARGIN_BOTTOM = 100

# Option layout settings
OPTION_VERTICAL_START = 290  # Y position where options start (from top)
OPTION_SPACING = 90  # Vertical spacing between options
OPTION_BULLET = "- "  # Prefix for each option (e.g., "- ", "• ", "1. ")
OPTION_NUMBERING = False  # If True, number options (1., 2., 3., etc.)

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
    paragraphs = text.split("\n")

    for paragraph in paragraphs:
        if not paragraph.strip():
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


def generate_familiarity_image(
    question=QUESTION_TEXT,
    options=OPTIONS,
    output_path=None,
    question_font_size=QUESTION_FONT_SIZE,
    option_font_size=OPTION_FONT_SIZE,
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
    option_vertical_start=OPTION_VERTICAL_START,
    option_spacing=OPTION_SPACING,
    option_bullet=OPTION_BULLET,
    option_numbering=OPTION_NUMBERING,
    enable_fixation_dot=ENABLE_FIXATION_DOT,
    dot_outer_radius=DOT_OUTER_RADIUS,
    dot_inner_radius=DOT_INNER_RADIUS,
    dot_x_offset=DOT_X_OFFSET,
    dot_y_offset=DOT_Y_OFFSET,
    dot_outer_color=DOT_OUTER_COLOR,
    dot_inner_color=DOT_INNER_COLOR,
):
    """
    Generate a familiarity rating screen image with the specified parameters.

    Args:
        question: The question text (use \n for new lines)
        options: List of answer options
        output_path: Full path for output file
        question_font_size: Font size for question in pixels
        option_font_size: Font size for options in pixels
        line_spacing: Line height multiplier
        h_offset: Horizontal offset
        v_offset: Vertical offset
        font_path: Path to the font file
        image_width: Image width in pixels
        image_height: Image height in pixels
        bg_color: Background color (RGB tuple)
        text_color: Text color (RGB tuple)
        margin_left: Left margin in pixels
        margin_right: Right margin in pixels
        margin_top: Top margin in pixels
        margin_bottom: Bottom margin in pixels
        option_vertical_start: Y position where options start
        option_spacing: Vertical spacing between options
        option_bullet: Prefix for each option
        option_numbering: If True, number options instead of using bullet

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
        question_font = ImageFont.truetype(font_path, question_font_size)
        option_font = ImageFont.truetype(font_path, option_font_size)
    except OSError:
        print(f"Warning: Could not load font '{font_path}'. Using default font.")
        question_font = ImageFont.load_default()
        option_font = ImageFont.load_default()

    # Create image
    image = Image.new("RGB", (image_width, image_height), bg_color)
    draw = ImageDraw.Draw(image)

    # Calculate text area
    text_area_width = image_width - margin_left - margin_right

    # Wrap question text
    question_lines = wrap_text(question, question_font, text_area_width)

    # Calculate line heights
    q_sample_bbox = question_font.getbbox("Ag")
    q_line_height = int((q_sample_bbox[3] - q_sample_bbox[1]) * line_spacing)

    o_sample_bbox = option_font.getbbox("Ag")
    o_line_height = int((o_sample_bbox[3] - o_sample_bbox[1]) * line_spacing)

    # Starting positions
    start_x = margin_left + h_offset
    question_y = margin_top + v_offset

    # Draw question
    for line in question_lines:
        draw.text((start_x, question_y), line, font=question_font, fill=text_color)
        question_y += q_line_height

    # Draw options
    option_y = option_vertical_start + v_offset

    for i, option in enumerate(options):
        # Create prefix
        if option_numbering:
            prefix = f"{i + 1}. "
        else:
            prefix = option_bullet

        option_text = prefix + option

        # Wrap option text if needed
        option_lines = wrap_text(option_text, option_font, text_area_width)

        for line in option_lines:
            if option_y + o_line_height > image_height - margin_bottom:
                print(f"Warning: Options exceed image boundaries")
                break
            draw.text((start_x, option_y), line, font=option_font, fill=text_color)
            option_y += o_line_height

        # Add spacing after each option
        option_y += option_spacing - o_line_height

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
# PREDEFINED FAMILIARITY RATING SCREENS
# ============================================================================

FAMILIARITY_SCREENS = {
    "familiarity_rating_screen_1": {
        "question": "Ar esate skaitę šį tekstą arba klausęsi jo anksčiau?",
        "options": ["Taip", "Ne", "Neprisimenu"],
    },
    "familiarity_rating_screen_2": {
        "question": "Įvertinkite, kaip gerai jau žinojote šio teksto turinį. Apytiksliai kaip gerai?",
        "options": ["1 – 0 %", "2 – 25 %", "3 – 50 %", "4 – 75 %", "5 – 100 %"],
    },
    "familiarity_rating_screen_3": {
        "question": "Tekstas yra suprantamas ir aiškus.",
        "options": [
            "visiškai sutinku",
            "sutinku",
            "nei sutinku, nei nesutinku",
            "nesutinku",
            "visiškai nesutinku",
        ],
    },
    "familiarity_rating_screen_4": {
        "question": "Tekstas yra sklandus ir skamba natūraliai.",
        "options": [
            "visiškai sutinku",
            "sutinku",
            "nei sutinku, nei nesutinku",
            "nesutinku",
            "visiškai nesutinku",
        ],
    },
    "familiarity_rating_screen_5": {
        "question": "Šio teksto skaitymas ir supratimas pareikalavo daug pastangų.",
        "options": [
            "visiškai sutinku",
            "sutinku",
            "nei sutinku, nei nesutinku",
            "nesutinku",
            "visiškai nesutinku",
        ],
    },
    "familiarity_rating_screen_6": {
        "question": "Skaitydamas tekstą jaučiausi susierzinęs ar įsitempęs.",
        "options": [
            "visiškai sutinku",
            "sutinku",
            "nei sutinku, nei nesutinku",
            "nesutinku",
            "visiškai nesutinku",
        ],
    },
}


def generate_all_familiarity_screens(output_dir=OUTPUT_DIR, **kwargs):
    """
    Generate all 6 familiarity rating screens.

    Args:
        output_dir: Directory to save images
        **kwargs: Additional parameters to pass to generate_familiarity_image
    """
    print("Generating all familiarity rating screens...")

    for screen_name, screen_data in FAMILIARITY_SCREENS.items():
        output_path = os.path.join(output_dir, f"{screen_name}_lt.png")
        generate_familiarity_image(
            question=screen_data["question"],
            options=screen_data["options"],
            output_path=output_path,
            **kwargs,
        )

    print(f"\nAll {len(FAMILIARITY_SCREENS)} familiarity screens generated!")


def main():
    """Main function - generates image with current configuration."""
    print("=" * 60)
    print("Familiarity Rating Screen PNG Image Generator")
    print("=" * 60)
    print(f"\nConfiguration:")
    print(f"  Question font size: {QUESTION_FONT_SIZE}px")
    print(f"  Option font size: {OPTION_FONT_SIZE}px")
    print(f"  Line spacing: {LINE_SPACING}x")
    print(f"  Horizontal offset: {HORIZONTAL_OFFSET}px")
    print(f"  Vertical offset: {VERTICAL_OFFSET}px")
    print(f"  Option spacing: {OPTION_SPACING}px")
    print(f"  Image size: {IMAGE_WIDTH}x{IMAGE_HEIGHT}px")
    print(f"  Output: {OUTPUT_DIR}/{OUTPUT_FILENAME}")
    print()

    generate_familiarity_image()

    print("\nDone!")
    print("\nTo generate all predefined familiarity screens, call:")
    print("  generate_all_familiarity_screens()")
    print("\nOr generate a specific screen:")
    print("  screen_data = FAMILIARITY_SCREENS['familiarity_rating_screen_3']")
    print(
        "  generate_familiarity_image(question=screen_data['question'], options=screen_data['options'], ...)"
    )


if __name__ == "__main__":
    main()
