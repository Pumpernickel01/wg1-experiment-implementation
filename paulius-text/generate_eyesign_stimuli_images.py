from PIL import Image, ImageDraw, ImageFont
import textwrap
from openpyxl import load_workbook
import os
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Configuration - same parameters as existing stimuli images
FIX_DOT_X = 57.75
FIX_DOT_Y = 116.25
FONT_SIZE = 24
LINE_SPACING_EXTRA = 75  # Extra spacing added to font size (increased from 40)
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

# Excel files to process
EXCEL_FILES = [
    {
        "path": "excel/HUMAN_EyeSign_stimuli_experiment_lt.xlsx",
        "output_dir": "generated_images/HUMAN_stimuli",
    },
    {
        "path": "excel/MACHINE_EyeSign_stimuli_experiment_lt.xlsx",
        "output_dir": "generated_images/MACHINE_stimuli",
    },
]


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


def wrap_text_preserve_paragraphs(text):
    """Wrap text while preserving paragraph breaks."""
    if not text:
        return []

    # Split by double newlines (paragraphs)
    paragraphs = text.split("\n\n")
    wrapped_lines = []

    for paragraph in paragraphs:
        if not paragraph.strip():
            continue

        # Wrap the paragraph
        wrapped = textwrap.wrap(paragraph.strip(), width=MAX_CHARS_PER_LINE)
        wrapped_lines.extend(wrapped)
        wrapped_lines.append("")  # Add empty line between paragraphs

    # Remove last empty line if exists
    if wrapped_lines and wrapped_lines[-1] == "":
        wrapped_lines.pop()

    return wrapped_lines


def generate_stimulus_image(text, output_path):
    """Generate a stimulus image with the given text."""
    # Create image
    img = Image.new("RGB", (IMAGE_WIDTH_PX, IMAGE_HEIGHT_PX), IMAGE_BGC)
    draw = ImageDraw.Draw(img)

    # Load fonts
    try:
        font_regular = ImageFont.truetype(FONT, FONT_SIZE)
        font_bold = ImageFont.truetype(FONT_BOLD, FONT_SIZE)
    except Exception as e:
        print(f"  ⚠ Font file not found: {e}")
        print("  Using default font instead")
        font_regular = ImageFont.load_default()
        font_bold = font_regular

    # Wrap text
    wrapped_lines = wrap_text_preserve_paragraphs(text)

    # Draw text
    y_position = MIN_MARGIN_TOP_PX
    line_height = FONT_SIZE + LINE_SPACING_EXTRA  # Line spacing
    paragraph_spacing = line_height * 0.1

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
        else:  # Empty line (paragraph break)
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
    img.save(output_path)
    return len([l for l in wrapped_lines if l])


def process_excel_file(excel_path, output_dir):
    """Process an Excel file and generate all stimulus images."""
    print(f"\nProcessing: {excel_path}")
    print(f"Output directory: {output_dir}")

    # Create output directory if it doesn't exist
    os.makedirs(output_dir, exist_ok=True)

    # Read Excel file
    wb = load_workbook(excel_path)
    ws = wb.active

    # Get column headers
    headers = [cell.value for cell in ws[1]]

    # Find page columns (page_1, page_2, etc.)
    page_columns = []
    for idx, header in enumerate(headers):
        if header and header.startswith("page_"):
            page_columns.append((idx, header))

    print(f"Found {len(page_columns)} page columns")
    print()

    images_generated = 0
    total_pages = 0

    # Process each row (stimulus)
    for row in ws.iter_rows(min_row=2, values_only=True):
        if not row or not row[0]:  # Skip empty rows
            continue

        stimulus_id = row[0]
        stimulus_name = row[1] if len(row) > 1 else ""
        stimulus_type = row[2] if len(row) > 2 else ""

        print(f"Processing stimulus:")
        print(f"  ID: {stimulus_id}")
        print(f"  Name: {stimulus_name}")
        print(f"  Type: {stimulus_type}")

        # Create subfolder for this stimulus
        stimulus_folder = os.path.join(output_dir, stimulus_name)
        os.makedirs(stimulus_folder, exist_ok=True)
        print(f"  Folder: {stimulus_folder}")

        # Process each page
        pages_for_stimulus = 0
        for col_idx, col_name in page_columns:
            if col_idx < len(row) and row[col_idx]:
                page_text = row[col_idx]
                page_num = col_name.replace("page_", "")

                # Generate image filename: name_idX_page_Y_lt.png
                # Example: human_text_1_id1_page_1_lt.png
                image_filename = (
                    f"{stimulus_name}_id{stimulus_id}_page_{page_num}_lt.png"
                )
                output_path = os.path.join(stimulus_folder, image_filename)

                # Generate image
                num_lines = generate_stimulus_image(page_text, output_path)
                images_generated += 1
                pages_for_stimulus += 1
                total_pages += 1

                print(f"  ✓ Generated: {image_filename} ({num_lines} lines)")

        print(f"  Total pages for this stimulus: {pages_for_stimulus}")
        print()

    print(f"Summary for {excel_path}:")
    print(f"  Total images generated: {images_generated}")
    print(f"  Total pages processed: {total_pages}")

    return images_generated


# Main execution
if __name__ == "__main__":
    print("=" * 80)
    print("EyeSign Stimuli Image Generator")
    print("=" * 80)
    print(f"\nImage configuration:")
    print(f"  Size: {IMAGE_WIDTH_PX}x{IMAGE_HEIGHT_PX}px")
    print(f"  Font: {FONT} (size {FONT_SIZE})")
    print(
        f"  Line spacing: {FONT_SIZE + LINE_SPACING_EXTRA}px (font + {LINE_SPACING_EXTRA}px)"
    )
    print(f"  Background: RGB{IMAGE_BGC}")
    print(f"  Text color: RGB{FGC}")
    print(
        f"  Margins: L={MIN_MARGIN_LEFT_PX}, R={MIN_MARGIN_RIGHT_PX}, "
        f"T={MIN_MARGIN_TOP_PX}, B={MIN_MARGIN_BOTTOM_PX}"
    )
    print(f"  Max chars per line: {MAX_CHARS_PER_LINE}")

    total_images = 0

    # Process each Excel file
    for file_info in EXCEL_FILES:
        excel_path = file_info["path"]
        output_dir = file_info["output_dir"]

        if not os.path.exists(excel_path):
            print(f"\n⚠ Warning: File not found: {excel_path}")
            continue

        try:
            images = process_excel_file(excel_path, output_dir)
            total_images += images
        except Exception as e:
            print(f"\n✗ Error processing {excel_path}: {e}")
            import traceback

            traceback.print_exc()

    print("\n" + "=" * 80)
    print(f"All done! Generated {total_images} images total.")
    print("=" * 80)
