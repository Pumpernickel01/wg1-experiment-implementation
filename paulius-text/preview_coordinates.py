"""
Preview and adjust familiarity rating highlight coordinates.
Shows the current highlight boxes overlaid on the familiarity rating images.
You can tweak the coordinates and see the changes in real-time.
"""

import cv2
import numpy as np
from pathlib import Path

# CURRENT COORDINATES FROM CONFIG FILE
# Edit these values to adjust the highlight positions
option_1 = (82.4, 288.3, 638.8, 321.3)
option_2 = (82.4, 381.3 - 4, 638.8, 414.3)
option_3 = (82.4, 474.3 - 6, 638.8, 507.3 - 6)
option_4 = (82.4, 567.3 - 8, 638.8, 600.3 - 8)
option_5 = (82.4, 660.3 - 10, 638.8, 693.3 - 10)
# Color for the rectangles (BGR format)
HIGHLIGHT_COLOR = (0, 255, 0)  # Green
LINE_WIDTH = 3


def draw_rectangles(image, options):
    """Draw rectangles on the image based on coordinates"""
    img_display = image.copy()

    for i, (x1, y1, x2, y2) in enumerate(options, 1):
        # Convert float to int
        x1, y1, x2, y2 = int(x1), int(y1), int(x2), int(y2)

        # Draw rectangle
        cv2.rectangle(img_display, (x1, y1), (x2, y2), HIGHLIGHT_COLOR, LINE_WIDTH)

        # Add label
        cv2.putText(
            img_display,
            f"Option {i}",
            (x1, y1 - 10),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.6,
            HIGHLIGHT_COLOR,
            2,
        )

    return img_display


def main():
    # Path to familiarity rating screens
    base_path = Path(
        "data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/participant_instructions_images_lt_lt_1"
    )

    # Test on multiple familiarity screens
    screens = [
        "familiarity_rating_screen_1_LT.png",
        "familiarity_rating_screen_2_LT.png",
        "familiarity_rating_screen_3_LT.png",
        "familiarity_rating_screen_4_LT.png",
        "familiarity_rating_screen_5_LT.png",
        "familiarity_rating_screen_6_LT.png",
    ]

    print("=" * 80)
    print("FAMILIARITY RATING COORDINATE PREVIEW")
    print("=" * 80)
    print("\nCurrent coordinates:")
    print(f"option_1 = {option_1}")
    print(f"option_2 = {option_2}")
    print(f"option_3 = {option_3}")
    print(f"option_4 = {option_4}")
    print(f"option_5 = {option_5}")
    print("\n" + "=" * 80)
    print("\nControls:")
    print("  SPACE - Next image")
    print("  B     - Previous image")
    print("  Q     - Quit")
    print("\nTo adjust coordinates:")
    print("  1. Close this window")
    print("  2. Edit the coordinates at the top of preview_coordinates.py")
    print("  3. Run the script again to see the changes")
    print("  4. When satisfied, copy the coordinates to config_lt_lt_Kaunas_1_2025.py")
    print("=" * 80)

    current_idx = 0

    while True:
        screen_name = screens[current_idx]
        image_path = base_path / screen_name

        if not image_path.exists():
            print(f"Warning: {image_path} not found, skipping...")
            current_idx = (current_idx + 1) % len(screens)
            continue

        # Load image
        image = cv2.imread(str(image_path))

        if image is None:
            print(f"Error: Could not load {image_path}")
            current_idx = (current_idx + 1) % len(screens)
            continue

        # Determine which options to show based on screen number
        # Screen 1 has only 3 options
        if "screen_1" in screen_name:
            options = [option_1, option_2, option_3]
        else:
            options = [option_1, option_2, option_3, option_4, option_5]

        # Draw rectangles
        img_display = draw_rectangles(image, options)

        # Add screen info
        cv2.putText(
            img_display,
            f"{screen_name} ({current_idx + 1}/{len(screens)})",
            (10, 30),
            cv2.FONT_HERSHEY_SIMPLEX,
            0.8,
            (255, 0, 0),
            2,
        )

        # Display
        cv2.imshow("Coordinate Preview", img_display)

        # Wait for key
        key = cv2.waitKey(0) & 0xFF

        if key == ord("q"):
            break
        elif key == ord(" "):  # Space - next image
            current_idx = (current_idx + 1) % len(screens)
        elif key == ord("b"):  # B - previous image
            current_idx = (current_idx - 1) % len(screens)

    cv2.destroyAllWindows()

    print("\n" + "=" * 80)
    print("FINAL COORDINATES TO COPY:")
    print("=" * 80)
    print(f"option_1 = {option_1}")
    print(f"option_2 = {option_2}")
    print(f"option_3 = {option_3}")
    print(f"option_4 = {option_4}")
    print(f"option_5 = {option_5}")
    print("\nPaste these into:")
    print(
        "experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/config/config_lt_lt_Kaunas_1_2025.py"
    )
    print("(Lines 57-61)")
    print("=" * 80)


if __name__ == "__main__":
    main()
