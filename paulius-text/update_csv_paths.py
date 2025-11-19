import csv
import os
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# Path to generated images (relative from experiment_implementation folder)
INSTRUCTION_IMAGES_PATH = "../paulius-text/generated_images/instruction_screens"
HUMAN_STIMULI_PATH = "../paulius-text/generated_images/HUMAN_stimuli"
MACHINE_STIMULI_PATH = "../paulius-text/generated_images/MACHINE_stimuli"

# CSV file paths
INSTRUCTION_CSV = "experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/multipleye_participant_instructions_lt_with_img_paths.csv"
STIMULI_CSV = "experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/multipleye_stimuli_experiment_lt_lt_1_with_img_paths.csv"

# Mapping between old stimulus IDs and new stimulus IDs based on names
# CSV ID -> Generated ID mapping
STIMULUS_ID_MAPPING = {
    "2": "2",   # Ins_HumanRights
    "10": "4",  # Arg_PISACowsMilk
    "11": "5",  # Arg_PISARapaNui
    "12": "6",  # PopSci_Caveman
    "7": "7",   # Lit_NorthWind (if exists)
}


def update_instruction_csv():
    """Update the instruction images CSV with new paths."""
    print("=" * 80)
    print("Updating instruction images CSV...")
    print("=" * 80)

    # Read the CSV
    with open(INSTRUCTION_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    # Update each row
    updated_count = 0
    for row in rows:
        screen_name = row['instruction_screen_name']
        img_filename = row['instruction_screen_img_name']

        if img_filename:
            # Update the path to point to new location
            new_path = f"{INSTRUCTION_IMAGES_PATH}/{img_filename}"
            old_path = row['instruction_screen_img_path']

            if old_path != new_path:
                row['instruction_screen_img_path'] = new_path
                updated_count += 1
                print(f"✓ Updated: {screen_name}")
                print(f"  Old: {old_path}")
                print(f"  New: {new_path}")

    # Write back to CSV
    with open(INSTRUCTION_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"\nTotal paths updated: {updated_count}")
    print(f"CSV saved: {INSTRUCTION_CSV}\n")


def update_stimuli_csv(use_human=True):
    """Update the stimuli images CSV with new paths.

    Args:
        use_human: If True, use HUMAN stimuli paths, otherwise use MACHINE stimuli paths
    """
    source_type = "HUMAN" if use_human else "MACHINE"
    stimuli_base_path = HUMAN_STIMULI_PATH if use_human else MACHINE_STIMULI_PATH

    print("=" * 80)
    print(f"Updating stimuli images CSV ({source_type})...")
    print("=" * 80)

    # Read the CSV
    with open(STIMULI_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        rows = list(reader)
        fieldnames = reader.fieldnames

    # Update each row
    updated_count = 0
    for row in rows:
        stimulus_id = row['stimulus_id']
        stimulus_name = row['stimulus_name']

        # Get the new ID based on mapping
        new_id = STIMULUS_ID_MAPPING.get(stimulus_id, stimulus_id)

        # Update all page image paths
        for i in range(1, 24):  # pages 1-23
            path_col = f'page_{i}_img_path'
            file_col = f'page_{i}_img_file'

            if path_col in row and row[path_col]:
                old_filename = row[file_col]

                # Build new filename with correct ID
                # Format: StimulusName_idX_page_Y_lt.png
                new_filename = f"{stimulus_name}_id{new_id}_page_{i}_lt.png"
                new_path = f"{stimuli_base_path}/{stimulus_name}/{new_filename}"

                old_path = row[path_col]
                if old_path != new_path:
                    row[path_col] = new_path
                    row[file_col] = new_filename
                    updated_count += 1

    # Write back to CSV
    with open(STIMULI_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)

    print(f"Total paths updated: {updated_count}")
    print(f"CSV saved: {STIMULI_CSV}\n")


def main():
    print("\n" + "=" * 80)
    print("CSV Path Updater for EyeSign Images")
    print("=" * 80)
    print()

    # Update instruction CSV
    try:
        update_instruction_csv()
    except Exception as e:
        print(f"✗ Error updating instruction CSV: {e}")
        import traceback
        traceback.print_exc()

    # Ask user which stimuli to use (HUMAN or MACHINE)
    print("=" * 80)
    print("Which stimuli images do you want to use for the experiment?")
    print("1. HUMAN - Human-generated text")
    print("2. MACHINE - Machine-generated text")
    print("=" * 80)

    choice = input("Enter choice (1 or 2): ").strip()

    use_human = choice == "1"

    # Update stimuli CSV
    try:
        update_stimuli_csv(use_human=use_human)
    except Exception as e:
        print(f"✗ Error updating stimuli CSV: {e}")
        import traceback
        traceback.print_exc()

    print("=" * 80)
    print("All done!")
    print("=" * 80)


if __name__ == "__main__":
    main()
