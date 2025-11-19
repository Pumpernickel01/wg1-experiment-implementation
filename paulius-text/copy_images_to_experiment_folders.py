import os
import shutil
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Source folders (generated images)
HUMAN_SOURCE = "generated_images/HUMAN_stimuli"
MACHINE_SOURCE = "generated_images/MACHINE_stimuli"
INSTRUCTION_SOURCE = "generated_images/instruction_screens"

# Destination folders (experiment data)
STIMULI_DEST = "../experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/stimuli_images_lt_lt_1"
INSTRUCTION_DEST = "../experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/participant_instructions_images_lt_lt_1"

# Available stimuli
AVAILABLE_TEXTS = [
    {"name": "Ins_HumanRights", "generated_id": "2"},
    {"name": "Arg_PISACowsMilk", "generated_id": "4"},
    {"name": "Arg_PISARapaNui", "generated_id": "5"},
    {"name": "PopSci_Caveman", "generated_id": "6"},
]


def copy_stimuli_images():
    """Copy stimuli images from generated folders to experiment folder with correct naming."""
    print("=" * 80)
    print("Copying stimuli images to experiment folder...")
    print("=" * 80)

    # Create destination folder if it doesn't exist
    os.makedirs(STIMULI_DEST, exist_ok=True)

    total_copied = 0

    # Copy from both HUMAN and MACHINE sources
    for source_type, source_base in [("HUMAN", HUMAN_SOURCE), ("MACHINE", MACHINE_SOURCE)]:
        print(f"\nCopying {source_type} stimuli...")

        for text_info in AVAILABLE_TEXTS:
            text_name = text_info['name']
            text_id = text_info['generated_id']

            source_folder = os.path.join(source_base, text_name)

            if not os.path.exists(source_folder):
                print(f"  ⚠ Folder not found: {source_folder}")
                continue

            # Get all PNG files in this folder
            files = [f for f in os.listdir(source_folder) if f.endswith('.png')]

            for filename in files:
                # Source file with proper capitalization
                source_file = os.path.join(source_folder, filename)

                # Destination file with lowercase naming (what experiment expects)
                # Convert: Ins_HumanRights_id2_page_1_lt.png -> ins_humanrights_id2_page_1_lt.png
                dest_filename = filename.lower()
                dest_file = os.path.join(STIMULI_DEST, dest_filename)

                # Copy the file
                shutil.copy2(source_file, dest_file)
                total_copied += 1

            print(f"  ✓ Copied {text_name} ({len(files)} files)")

    print(f"\nTotal stimuli images copied: {total_copied}")


def copy_instruction_images():
    """Copy instruction images to experiment folder."""
    print("\n" + "=" * 80)
    print("Copying instruction images to experiment folder...")
    print("=" * 80)

    # Create destination folder if it doesn't exist
    os.makedirs(INSTRUCTION_DEST, exist_ok=True)

    if not os.path.exists(INSTRUCTION_SOURCE):
        print(f"  ⚠ Source folder not found: {INSTRUCTION_SOURCE}")
        return 0

    # Get all PNG files
    files = [f for f in os.listdir(INSTRUCTION_SOURCE) if f.endswith('.png')]

    copied = 0
    for filename in files:
        source_file = os.path.join(INSTRUCTION_SOURCE, filename)
        dest_file = os.path.join(INSTRUCTION_DEST, filename)

        shutil.copy2(source_file, dest_file)
        copied += 1

    print(f"  ✓ Copied {copied} instruction images")

    return copied


def main():
    print("\n" + "=" * 80)
    print("Copy Generated Images to Experiment Folders")
    print("=" * 80)
    print("\nThis script will copy images from paulius-text/generated_images/")
    print("to the experiment data folders with correct naming.")
    print("=" * 80)
    print()

    try:
        # Copy stimuli images
        copy_stimuli_images()

        # Copy instruction images
        copy_instruction_images()

        print("\n" + "=" * 80)
        print("SUCCESS! All images copied to experiment folders.")
        print("=" * 80)
        print(f"\nImages are now in:")
        print(f"  - {STIMULI_DEST}")
        print(f"  - {INSTRUCTION_DEST}")
        print("\nYou can now run the experiment!")
        print("=" * 80)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
