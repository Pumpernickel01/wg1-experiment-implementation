import csv
import os
import sys
import io
import random
import re
from pathlib import Path

# Set UTF-8 encoding for console output if running as script
if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")


def discover_texts_in_folder(folder_path):
    """
    Discover available text stimuli from organized folder structure.
    Returns a dictionary mapping text names to their image files.
    """
    texts = {}

    if not os.path.exists(folder_path):
        print(f"  ⚠ Warning: Folder not found: {folder_path}")
        return texts

    # Get all subdirectories (each represents a text)
    for text_folder in os.listdir(folder_path):
        text_path = os.path.join(folder_path, text_folder)
        if not os.path.isdir(text_path):
            continue

        # Find all PNG images in this text folder
        # Sort naturally by page number (not alphabetically) to handle page_10, page_11 correctly
        def extract_page_num(filename):
            match = re.search(r'page_(\d+)_', filename)
            return int(match.group(1)) if match else 0

        image_files = sorted(
            [f for f in os.listdir(text_path) if f.endswith('.png')],
            key=extract_page_num
        )

        if image_files:
            # Extract text info from first image filename
            # Format: TextName_idX_page_Y_lt.png
            first_file = image_files[0]
            match = re.match(r'(.+?)_id(\d+)_page_\d+_lt\.png', first_file, re.IGNORECASE)

            if match:
                text_id = match.group(2)

                texts[text_folder] = {
                    'folder_name': text_folder,
                    'text_id': text_id,
                    'images': image_files,
                    'page_count': len(image_files)
                }

    return texts


def generate_experiment_csv(
    human_stimuli_dir,
    machine_stimuli_dir,
    output_csv_path,
    human_stimuli_relative_path,
    machine_stimuli_relative_path,
    practice_stimuli_dir=None,
    practice_stimuli_relative_path=None,
    verbose=True
):
    """
    Generate a randomized experiment CSV that:
    1. If practice_stimuli_dir provided: randomly selects 1 HUMAN and 1 MACHINE practice text
    2. Randomly selects 2 texts from HUMAN_stimuli
    3. Randomly selects 2 texts from MACHINE_stimuli
    4. Randomizes the order of the 4 experiment texts
    5. Creates paths pointing to images in the organized folders
    Practice texts (if any) are shown first, followed by randomized experiment texts.
    """
    if verbose:
        print("=" * 80)
        print("Discovering available texts...")
        print("=" * 80)

    # Discover texts in both folders
    human_texts = discover_texts_in_folder(human_stimuli_dir)
    machine_texts = discover_texts_in_folder(machine_stimuli_dir)

    if not human_texts:
        if verbose:
            print(f"  ✗ ERROR: No texts found in {human_stimuli_dir}")
        return False

    if not machine_texts:
        if verbose:
            print(f"  ✗ ERROR: No texts found in {machine_stimuli_dir}")
        return False

    if verbose:
        print(f"\nFound {len(human_texts)} HUMAN texts: {', '.join(human_texts.keys())}")
        print(f"Found {len(machine_texts)} MACHINE texts: {', '.join(machine_texts.keys())}")

    # Discover practice texts if directory provided
    practice_texts = {}
    if practice_stimuli_dir and os.path.exists(practice_stimuli_dir):
        practice_texts = discover_texts_in_folder(practice_stimuli_dir)
        if verbose and practice_texts:
            print(f"\nFound {len(practice_texts)} PRACTICE texts: {', '.join(practice_texts.keys())}")

    # Verify we have enough texts
    if len(human_texts) < 2:
        if verbose:
            print(f"\n  ✗ ERROR: Need at least 2 texts in HUMAN_stimuli folder, found {len(human_texts)}")
        return False

    if len(machine_texts) < 2:
        if verbose:
            print(f"\n  ✗ ERROR: Need at least 2 texts in MACHINE_stimuli folder, found {len(machine_texts)}")
        return False

    if verbose:
        print("\n" + "=" * 80)
        print("Generating randomized experiment order...")
        print("=" * 80)

    # Create list of selected stimuli with their source information
    stimuli_list = []

    # Add practice texts first if available
    # Support both single practice text and multiple practice texts
    if practice_texts and len(practice_texts) >= 1:
        # For single practice text: use it directly
        # For multiple practice texts: randomly select 1 (changed from 2)
        num_practice_texts = 1
        if len(practice_texts) >= num_practice_texts:
            practice_text_names = random.sample(list(practice_texts.keys()), num_practice_texts)
        else:
            practice_text_names = list(practice_texts.keys())

        if verbose:
            print("\nSelected practice text (shown first):")

        for idx, text_name in enumerate(practice_text_names, 1):
            stimuli_list.append({
                'name': text_name,
                'source': 'PRACTICE',
                'info': practice_texts[text_name],
                'base_path': practice_stimuli_relative_path,
                'stimulus_type': 'practice'
            })
            if verbose:
                print(f"  {idx}. {text_name} (PRACTICE, {practice_texts[text_name]['page_count']} pages)")

    # Get all unique text names (should be the same in both folders)
    all_text_names = list(human_texts.keys())

    # Verify we have enough unique texts
    if len(all_text_names) < 4:
        if verbose:
            print(f"\n  ✗ ERROR: Need at least 4 unique texts, found only {len(all_text_names)}")
        return False

    # Randomly select 4 UNIQUE text names (no duplicates)
    selected_text_names = random.sample(all_text_names, 4)

    # Randomly decide which 2 will be HUMAN and which 2 will be MACHINE
    # This ensures no text appears twice (once as HUMAN and once as MACHINE)
    random.shuffle(selected_text_names)
    human_texts_names = selected_text_names[:2]  # First 2 are HUMAN
    machine_texts_names = selected_text_names[2:]  # Last 2 are MACHINE

    # Create list of experiment stimuli (will be appended after practice)
    experiment_stimuli_list = []

    for text_name in human_texts_names:
        experiment_stimuli_list.append({
            'name': text_name,
            'source': 'HUMAN',
            'info': human_texts[text_name],
            'base_path': human_stimuli_relative_path,
            'stimulus_type': 'experiment'
        })

    for text_name in machine_texts_names:
        experiment_stimuli_list.append({
            'name': text_name,
            'source': 'MACHINE',
            'info': machine_texts[text_name],
            'base_path': machine_stimuli_relative_path,
            'stimulus_type': 'experiment'
        })

    # Randomize the order of experiment texts
    random.shuffle(experiment_stimuli_list)

    # Add experiment texts after practice texts
    stimuli_list.extend(experiment_stimuli_list)

    if verbose:
        print("\nRandomized experiment texts (shown after practice):")
        for idx, stim in enumerate(experiment_stimuli_list, 1):
            print(f"  {idx}. {stim['name']} ({stim['source']}, {stim['info']['page_count']} pages)")

        print("\n" + "=" * 80)
        print("Final order (practice texts first, then experiment texts):")
        print("=" * 80)
        for idx, stim in enumerate(stimuli_list, 1):
            stim_type = stim.get('stimulus_type', 'experiment')
            print(f"  {idx}. {stim['name']} ({stim['source']}, {stim['info']['page_count']} pages) - {stim_type.upper()}")

    # Define CSV field structure
    fieldnames = ['experiment_order', 'source_type', 'stimulus_id', 'stimulus_name', 'stimulus_type']

    # Add page image path and file columns (up to 23 pages)
    for i in range(1, 24):
        fieldnames.append(f'page_{i}_img_path')
        fieldnames.append(f'page_{i}_img_file')

    # Create rows for the experiment CSV
    experiment_rows = []

    for order_num, stim in enumerate(stimuli_list, 1):
        # Create a new row with basic information
        row = {
            'experiment_order': order_num,
            'source_type': stim['source'],
            'stimulus_name': stim['name'],
            'stimulus_id': stim['info']['text_id'],
            'stimulus_type': stim.get('stimulus_type', 'experiment')  # Use stimulus type from dict
        }

        # Add image paths to point to organized folders
        for i, image_file in enumerate(stim['info']['images'], start=1):
            path_col = f'page_{i}_img_path'
            file_col = f'page_{i}_img_file'

            new_path = f"{stim['base_path']}/{stim['name']}/{image_file}"
            row[path_col] = new_path
            row[file_col] = image_file

        # Set unused page columns to empty
        for i in range(len(stim['info']['images']) + 1, 24):
            row[f'page_{i}_img_path'] = ''
            row[f'page_{i}_img_file'] = ''

        experiment_rows.append(row)

    # Write experiment CSV
    with open(output_csv_path, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(experiment_rows)

    if verbose:
        print("\n" + "=" * 80)
        print("SUCCESS!")
        print("=" * 80)
        print(f"\nGenerated: {output_csv_path}")
        print(f"\nThis CSV contains:")
        if practice_texts and len(practice_texts) >= 1:
            print(f"  - 1 PRACTICE text (shown first)")
        print(f"  - 2 randomly selected HUMAN texts")
        print(f"  - 2 randomly selected MACHINE texts")
        print(f"  - All 4 experiment texts in random order (after practice)")
        print(f"  - Image paths pointing to organized folders")
        print("\n" + "=" * 80)

    # Return the experiment rows for tracking purposes
    return experiment_rows


def main():
    # Paths for standalone script execution
    BASE_DIR = "../experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025"
    HUMAN_STIMULI_DIR = f"{BASE_DIR}/stimuli_images_lt_lt_1/HUMAN_stimuli"
    MACHINE_STIMULI_DIR = f"{BASE_DIR}/stimuli_images_lt_lt_1/MACHINE_stimuli"
    PRACTICE_STIMULI_DIR = f"{BASE_DIR}/stimuli_images_lt_lt_1/PRACTICE_stimuli"
    EXPERIMENT_CSV = f"{BASE_DIR}/multipleye_stimuli_experiment_lt_lt_1_with_img_paths.csv"
    HUMAN_STIMULI_PATH = "data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/stimuli_images_lt_lt_1/HUMAN_stimuli"
    MACHINE_STIMULI_PATH = "data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/stimuli_images_lt_lt_1/MACHINE_stimuli"
    PRACTICE_STIMULI_PATH = "data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/stimuli_images_lt_lt_1/PRACTICE_stimuli"

    print("\n" + "=" * 80)
    print("MultiplEYE Experiment CSV Generator")
    print("=" * 80)
    print("\nThis script will:")
    print("1. Scan PRACTICE_stimuli folder for practice text (if available)")
    print("2. Scan HUMAN_stimuli and MACHINE_stimuli folders for available texts")
    print("3. Select 1 practice text (if available)")
    print("4. Randomly select 2 texts from HUMAN folder")
    print("5. Randomly select 2 texts from MACHINE folder")
    print("6. Randomize the order of the 4 experiment texts")
    print("7. Generate experiment CSV with practice text first, then randomized experiment texts")
    print("\n*** RUN THIS BEFORE EACH PARTICIPANT FOR NEW RANDOMIZATION ***")
    print("\nNote: Text images in HUMAN_stimuli and MACHINE_stimuli folders")
    print("      are permanent and should NOT be modified by this script.")
    print("=" * 80)
    print()

    try:
        success = generate_experiment_csv(
            HUMAN_STIMULI_DIR,
            MACHINE_STIMULI_DIR,
            EXPERIMENT_CSV,
            HUMAN_STIMULI_PATH,
            MACHINE_STIMULI_PATH,
            practice_stimuli_dir=PRACTICE_STIMULI_DIR,
            practice_stimuli_relative_path=PRACTICE_STIMULI_PATH,
            verbose=True
        )

        if not success:
            print("\n" + "=" * 80)
            print("SETUP INSTRUCTIONS")
            print("=" * 80)
            print("\nMake sure these folders exist with text subfolders:")
            print(f"  {HUMAN_STIMULI_DIR}/")
            print(f"    ├── Ins_HumanRights/")
            print(f"    │   ├── Ins_HumanRights_id2_page_1_lt.png")
            print(f"    │   ├── Ins_HumanRights_id2_page_2_lt.png")
            print(f"    │   └── ...")
            print(f"    ├── Arg_PISACowsMilk/")
            print(f"    └── ...")
            print()
            print(f"  {MACHINE_STIMULI_DIR}/")
            print(f"    ├── Ins_HumanRights/")
            print(f"    ├── Arg_PISACowsMilk/")
            print(f"    └── ...")
            print("=" * 80)

    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()


if __name__ == "__main__":
    main()
