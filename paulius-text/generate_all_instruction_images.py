from PIL import Image, ImageDraw, ImageFont
import textwrap
from openpyxl import load_workbook
import os
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Configuration - matching stimuli images
FIX_DOT_X = 57.75
FIX_DOT_Y = 116.25
FONT_SIZE = 24
LINE_SPACING_EXTRA = 75  # Extra spacing added to font size (matching stimuli)
FONT_SIZE_MAIN = 36  # Larger for main text (welcome/final screens)
FONT_SIZE_SUB = 28  # Smaller for subtitle (welcome/final screens)
FONT = "fonts/JetBrainsMono-Regular.ttf"
FONT_BOLD = "fonts/JetBrainsMono-Bold.ttf"
FGC = (0, 0, 0)  # Black text
IMAGE_BGC = (231, 230, 230)  # Light gray background
IMAGE_WIDTH_PX = 1366
IMAGE_HEIGHT_PX = 1042
MIN_MARGIN_LEFT_PX = 95
MIN_MARGIN_RIGHT_PX = 77
MIN_MARGIN_TOP_PX = 93
MIN_MARGIN_BOTTOM_PX = 122
MAX_CHARS_PER_LINE = 82

# File paths
EXCEL_FILE = "excel/eyesign_participant_instructions_lt.xlsx"
OUTPUT_DIR = "generated_images/instruction_screens"

# Create output directory if it doesn't exist
os.makedirs(OUTPUT_DIR, exist_ok=True)


def parse_bold_text(text):
    """Parse text and return segments with their bold status."""
    segments = []
    current_pos = 0

    while current_pos < len(text):
        # Find next bold marker
        bold_start = text.find("**", current_pos)

        if bold_start == -1:
            # No more bold text, add remaining text
            if current_pos < len(text):
                segments.append((text[current_pos:], False))
            break

        # Add text before bold marker
        if bold_start > current_pos:
            segments.append((text[current_pos:bold_start], False))

        # Find closing bold marker
        bold_end = text.find("**", bold_start + 2)

        if bold_end == -1:
            # No closing marker, treat ** as regular text
            segments.append((text[bold_start:], False))
            break

        # Add bold text (without the ** markers)
        bold_text = text[bold_start + 2 : bold_end]
        if bold_text:  # Only add if there's actual text
            segments.append((bold_text, True))

        current_pos = bold_end + 2

    return segments


def draw_line_with_formatting(draw, x, y, line_text, font_regular, font_bold, color):
    """Draw a line of text with mixed regular and bold formatting."""
    segments = parse_bold_text(line_text)
    current_x = x

    for text_segment, is_bold in segments:
        font = font_bold if is_bold else font_regular
        draw.text((current_x, y), text_segment, font=font, fill=color)
        # Calculate width of the text we just drew to position next segment
        bbox = draw.textbbox((current_x, y), text_segment, font=font)
        current_x = bbox[2]  # Right edge of the bounding box


def is_list_item(line):
    """Check if a line is a list item (starts with number or dash)."""
    stripped = line.strip()
    # Check for numbered lists (1 -, 2 -, etc.) or bullet points (- )
    if not stripped:
        return False
    # Numbered list
    if (
        len(stripped) >= 3
        and stripped[0].isdigit()
        and stripped[1:3] in [" -", " –", ". "]
    ):
        return True
    # Bullet point
    if stripped.startswith("- "):
        return True
    return False


def generate_instruction_image(text, screen_name):
    """Generate an instruction screen image with the given text."""
    # Create image
    img = Image.new("RGB", (IMAGE_WIDTH_PX, IMAGE_HEIGHT_PX), IMAGE_BGC)
    draw = ImageDraw.Draw(img)

    # Text-heavy screens need smaller font and line spacing
    TEXT_HEAVY_SCREENS = [
        "instruction_screen_1",
        "instruction_screen_2",
        "instruction_screen_3",
    ]
    is_text_heavy = screen_name in TEXT_HEAVY_SCREENS

    # Adjust font size and line spacing for text-heavy screens
    if is_text_heavy:
        current_font_size = 20  # Smaller font for text-heavy screens
        current_line_spacing = 50  # Smaller line spacing
    else:
        current_font_size = FONT_SIZE
        current_line_spacing = LINE_SPACING_EXTRA

    # Load fonts
    try:
        font_regular = ImageFont.truetype(FONT, current_font_size)
        font_bold = ImageFont.truetype(FONT_BOLD, current_font_size)
    except Exception as e:
        print(f"  ⚠ Font file not found: {e}")
        print("  Using default font instead")
        font_regular = ImageFont.load_default()
        font_bold = font_regular

    # Define screens with selectable lists and their option positions
    # These Y positions are the top of the text, calculated to center text within highlight boxes
    LIST_SCREENS = {
        "familiarity_rating_screen_1": {
            "option_positions": [290, 383, 476],  # Y positions for 3 options
        },
        "familiarity_rating_screen_2": {
            "option_positions": [290, 383, 476, 569, 662],  # Y positions for 5 options
        },
        "subject_difficulty_screen": {
            "option_positions": [290, 383, 476, 569, 662],  # Y positions for 5 options
        },
    }

    # Process text - handle paragraphs and lists
    # First, split by double newlines (paragraphs)
    paragraphs = text.split("\n\n")
    wrapped_lines = []

    for paragraph in paragraphs:
        if not paragraph.strip():
            continue

        # Check if paragraph contains list items
        lines = paragraph.split("\n")

        # If all lines are list items, keep them separate
        if all(is_list_item(line) or not line.strip() for line in lines):
            for line in lines:
                if line.strip():
                    # Don't wrap list items, keep them as-is
                    wrapped_lines.append(line)
            wrapped_lines.append("")  # Add spacing after list
        else:
            # Regular paragraph - wrap it
            # But preserve single newlines that indicate list items
            paragraph_has_lists = any(is_list_item(line) for line in lines)

            if paragraph_has_lists:
                # Handle mixed content (text with embedded lists)
                for line in lines:
                    if is_list_item(line):
                        wrapped_lines.append(line)
                    elif line.strip():
                        # Wrap non-list text
                        wrapped = textwrap.wrap(line, width=MAX_CHARS_PER_LINE)
                        wrapped_lines.extend(wrapped)
                wrapped_lines.append("")
            else:
                # Pure text paragraph - wrap normally
                wrapped = textwrap.wrap(paragraph, width=MAX_CHARS_PER_LINE)
                wrapped_lines.extend(wrapped)
                wrapped_lines.append("")

    # Remove last empty line if exists
    if wrapped_lines and wrapped_lines[-1] == "":
        wrapped_lines.pop()

    # Check if this is a screen with positioned list items
    is_list_screen = screen_name in LIST_SCREENS

    # Draw text
    y_position = MIN_MARGIN_TOP_PX
    line_height = current_font_size + current_line_spacing  # Line spacing
    paragraph_spacing = line_height * 0.1  # Paragraph spacing

    if is_list_screen:
        # For list screens, we need to position list items at specific Y coordinates
        option_positions = LIST_SCREENS[screen_name]["option_positions"]
        option_index = 0
        list_started = False

        for line in wrapped_lines:
            if line:  # Only draw non-empty lines
                # Check if this is a list item
                if is_list_item(line):
                    list_started = True
                    # Use the predefined position for this option
                    if option_index < len(option_positions):
                        y_position = option_positions[option_index]
                        option_index += 1
                    draw_line_with_formatting(
                        draw,
                        MIN_MARGIN_LEFT_PX,
                        y_position,
                        line,
                        font_regular,
                        font_bold,
                        FGC,
                    )
                else:
                    # Regular text before the list
                    draw_line_with_formatting(
                        draw,
                        MIN_MARGIN_LEFT_PX,
                        y_position,
                        line,
                        font_regular,
                        font_bold,
                        FGC,
                    )
                    if not list_started:
                        y_position += line_height
            else:  # Empty line (paragraph break)
                if not list_started:
                    y_position += paragraph_spacing
    else:
        # Original behavior for non-list screens
        for line in wrapped_lines:
            if line:  # Only draw non-empty lines
                draw_line_with_formatting(
                    draw,
                    MIN_MARGIN_LEFT_PX,
                    y_position,
                    line,
                    font_regular,
                    font_bold,
                    FGC,
                )
                y_position += line_height
            else:  # Empty line (paragraph break) - use larger spacing
                y_position += paragraph_spacing

    # Calculate dot position (bottom right corner)
    dot_center_x = IMAGE_WIDTH_PX - MIN_MARGIN_RIGHT_PX - FIX_DOT_X + 40
    dot_center_y = IMAGE_HEIGHT_PX - MIN_MARGIN_BOTTOM_PX - FIX_DOT_Y + 160

    # Draw dot with white center
    dot_outer_radius = 8
    dot_inner_radius = 3

    # Draw outer black circle
    draw.ellipse(
        [
            dot_center_x - dot_outer_radius,
            dot_center_y - dot_outer_radius,
            dot_center_x + dot_outer_radius,
            dot_center_y + dot_outer_radius,
        ],
        fill=FGC,
    )

    # Draw inner white circle
    draw.ellipse(
        [
            dot_center_x - dot_inner_radius,
            dot_center_y - dot_inner_radius,
            dot_center_x + dot_inner_radius,
            dot_center_y + dot_inner_radius,
        ],
        fill=(255, 255, 255),
    )

    # Save image
    output_path = os.path.join(OUTPUT_DIR, f"{screen_name}_lt.png")
    img.save(output_path)

    return output_path, len([l for l in wrapped_lines if l]), is_text_heavy


def generate_welcome_screen():
    """Generate the welcome screen with custom font and color."""
    # Check if template exists
    if not os.path.exists("welcome_final_og/welcome_screen_lt.png"):
        print("  ⚠ Template not found: welcome_final_og/welcome_screen_lt.png")
        return None

    # Load the original image
    img = Image.open("welcome_final_og/welcome_screen_lt.png")
    draw = ImageDraw.Draw(img)

    # Load fonts
    try:
        font_main = ImageFont.truetype(FONT, FONT_SIZE_MAIN)
        font_sub = ImageFont.truetype(FONT, FONT_SIZE_SUB)
    except Exception as e:
        print(f"  ⚠ Font file not found: {e}")
        return None

    # Clear the text area (draw a rectangle over the blue text)
    text_bg_color = IMAGE_BGC
    draw.rectangle([100, 380, 1266, 680], fill=text_bg_color)

    # Text to write
    title = "Sveiki dalyvaujantys EyeSign tyrime"
    subtitle = "Kai būsite pasirengę, paspauskite tarpo klavišą,\n          kad pamatytumėte instrukcijas."

    # Calculate text positions (centered)
    img_width = img.width

    # Get text bounding boxes for centering
    title_bbox = draw.textbbox((0, 0), title, font=font_main)
    title_width = title_bbox[2] - title_bbox[0]
    title_x = (img_width - title_width) // 2
    title_y = 400

    subtitle_bbox = draw.textbbox((0, 0), subtitle, font=font_sub)
    subtitle_width = subtitle_bbox[2] - subtitle_bbox[0]
    subtitle_x = (img_width - subtitle_width) // 2
    subtitle_y = 560

    # Draw the text
    draw.text((title_x, title_y), title, font=font_main, fill=FGC)
    draw.text((subtitle_x, subtitle_y), subtitle, font=font_sub, fill=FGC)

    # Save the image
    output_path = os.path.join(OUTPUT_DIR, "welcome_screen_lt.png")
    img.save(output_path)

    return output_path


def generate_final_screen():
    """Generate the final screen with custom font and color."""
    # Check if template exists
    if not os.path.exists("welcome_final_og/final_screen_lt.png"):
        print("  ⚠ Template not found: welcome_final_og/final_screen_lt.png")
        return None

    # Load the original image
    img = Image.open("welcome_final_og/final_screen_lt.png")
    draw = ImageDraw.Draw(img)

    # Load fonts
    try:
        font_main = ImageFont.truetype(FONT, FONT_SIZE_MAIN)
    except Exception as e:
        print(f"  ⚠ Font file not found: {e}")
        return None

    # Clear the text area (draw a rectangle over the blue text)
    text_bg_color = IMAGE_BGC
    draw.rectangle([100, 430, 1266, 900], fill=text_bg_color)

    # Text to write
    line1 = "Ačiū!"
    line2 = "Jūs baigėte skaityti!"

    # Calculate text positions (centered)
    img_width = img.width

    # Get text bounding boxes for centering
    line1_bbox = draw.textbbox((0, 0), line1, font=font_main)
    line1_width = line1_bbox[2] - line1_bbox[0]
    line1_x = (img_width - line1_width) // 2
    line1_y = 480

    line2_bbox = draw.textbbox((0, 0), line2, font=font_main)
    line2_width = line2_bbox[2] - line2_bbox[0]
    line2_x = (img_width - line2_width) // 2
    line2_y = 650

    # Draw the text
    draw.text((line1_x, line1_y), line1, font=font_main, fill=FGC)
    draw.text((line2_x, line2_y), line2, font=font_main, fill=FGC)

    # Save the image
    output_path = os.path.join(OUTPUT_DIR, "final_screen_lt.png")
    img.save(output_path)

    return output_path


# Main execution
if __name__ == "__main__":
    print("=" * 80)
    print("EyeSign Instruction Images Generator")
    print("=" * 80)
    print(f"\nImage configuration:")
    print(f"  Size: {IMAGE_WIDTH_PX}x{IMAGE_HEIGHT_PX}px")
    print(f"  Font: {FONT} (size {FONT_SIZE})")
    print(
        f"  Line spacing: {FONT_SIZE + LINE_SPACING_EXTRA}px (font + {LINE_SPACING_EXTRA}px)"
    )
    print(f"  Background: RGB{IMAGE_BGC}")
    print(f"  Text color: RGB{FGC}")
    print(f"  Output directory: {OUTPUT_DIR}")
    print()

    total_images = 0

    # Part 1: Generate instruction screens from Excel
    print("=" * 80)
    print("Part 1: Generating instruction screens from Excel")
    print("=" * 80)
    print(f"Reading Excel file: {EXCEL_FILE}\n")

    try:
        wb = load_workbook(EXCEL_FILE)
        ws = wb.active

        print(f"Sheet name: {ws.title}\n")

        for row in ws.iter_rows(min_row=2, values_only=True):  # Skip header row
            screen_id, screen_name, screen_text, comment = row

            # Skip rows with no screen name
            if not screen_name:
                continue

            # Handle empty_screen specially - generate blank image
            if screen_name == "empty_screen":
                # Create a blank image with just background color
                img = Image.new("RGB", (IMAGE_WIDTH_PX, IMAGE_HEIGHT_PX), IMAGE_BGC)
                output_path = os.path.join(OUTPUT_DIR, f"{screen_name}_lt.png")
                img.save(output_path)
                total_images += 1

                print(f"✓ Generated: {os.path.basename(output_path)}")
                print(f"  Screen ID: {screen_id}")
                print(f"  Screen name: {screen_name}")
                print(f"  Note: Blank screen (no content)")
                print()
                continue

            # Handle fixation_screen specially - generate image with dot in top left
            if screen_name == "fixation_screen":
                # Create a blank image with background color
                img = Image.new("RGB", (IMAGE_WIDTH_PX, IMAGE_HEIGHT_PX), IMAGE_BGC)
                draw = ImageDraw.Draw(img)

                # Calculate dot position (top left corner)
                dot_center_x = MIN_MARGIN_LEFT_PX + FIX_DOT_X - 50
                dot_center_y = MIN_MARGIN_TOP_PX + FIX_DOT_Y - 100

                # Draw dot with white center (same as regular instruction screens)
                dot_outer_radius = 8
                dot_inner_radius = 3

                # Draw outer black circle
                draw.ellipse(
                    [
                        dot_center_x - dot_outer_radius,
                        dot_center_y - dot_outer_radius,
                        dot_center_x + dot_outer_radius,
                        dot_center_y + dot_outer_radius,
                    ],
                    fill=FGC,
                )

                # Draw inner white circle
                draw.ellipse(
                    [
                        dot_center_x - dot_inner_radius,
                        dot_center_y - dot_inner_radius,
                        dot_center_x + dot_inner_radius,
                        dot_center_y + dot_inner_radius,
                    ],
                    fill=(255, 255, 255),
                )

                output_path = os.path.join(OUTPUT_DIR, f"{screen_name}_lt.png")
                img.save(output_path)
                total_images += 1

                print(f"✓ Generated: {os.path.basename(output_path)}")
                print(f"  Screen ID: {screen_id}")
                print(f"  Screen name: {screen_name}")
                print(f"  Note: Fixation dot in top left corner")
                print()
                continue

            # Skip rows with no text
            if not screen_text:
                continue

            # Generate image
            output_path, num_lines, is_text_heavy = generate_instruction_image(
                screen_text, screen_name
            )
            total_images += 1

            print(f"✓ Generated: {os.path.basename(output_path)}")
            print(f"  Screen ID: {screen_id}")
            print(f"  Screen name: {screen_name}")
            print(f"  Text lines: {num_lines}")
            if is_text_heavy:
                print(
                    f"  Note: Using smaller font (20px) and spacing (70px) for text-heavy screen"
                )
            print()

        print(f"Instruction screens complete: {total_images} images\n")

    except Exception as e:
        print(f"✗ Error processing Excel file: {e}")
        import traceback

        traceback.print_exc()

    # Part 2: Generate welcome and final screens
    print("=" * 80)
    print("Part 2: Generating welcome and final screens")
    print("=" * 80)
    print()

    try:
        # Generate welcome screen
        welcome_path = generate_welcome_screen()
        if welcome_path:
            total_images += 1
            print(f"✓ Generated: {os.path.basename(welcome_path)}")
        else:
            print("✗ Failed to generate welcome screen")

        # Generate final screen
        final_path = generate_final_screen()
        if final_path:
            total_images += 1
            print(f"✓ Generated: {os.path.basename(final_path)}")
        else:
            print("✗ Failed to generate final screen")

    except Exception as e:
        print(f"✗ Error generating welcome/final screens: {e}")
        import traceback

        traceback.print_exc()

    print()
    print("=" * 80)
    print(f"All done! Generated {total_images} instruction images.")
    print(f"Output directory: {OUTPUT_DIR}")
    print("=" * 80)
