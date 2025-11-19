import csv
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# CSV file path
CSV_FILE = "../experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/multipleye_stimuli_experiment_lt_lt_1_with_img_paths.csv"

# ID mapping: old ID -> new ID
ID_MAPPING = {
    "10": "4",  # Arg_PISACowsMilk
    "11": "5",  # Arg_PISARapaNui
    "12": "6",  # PopSci_Caveman
}

def fix_csv():
    """Fix the original CSV file to use correct IDs that match actual image files."""
    print("=" * 80)
    print("Fixing original CSV file with correct IDs...")
    print("=" * 80)

    # Read the CSV
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        content = f.read()

    # Replace all instances of old IDs with new IDs in filenames
    for old_id, new_id in ID_MAPPING.items():
        # Replace in image filenames
        content = content.replace(f"_id{old_id}_page_", f"_id{new_id}_page_")
        print(f"  ✓ Replaced id{old_id} with id{new_id}")

    # Write back the fixed content
    with open(CSV_FILE, 'w', encoding='utf-8', newline='') as f:
        f.write(content)

    print(f"\n✓ CSV file updated: {CSV_FILE}")
    print("=" * 80)

if __name__ == "__main__":
    try:
        fix_csv()
        print("\nSUCCESS! The CSV file now uses the correct IDs that match your image files.")
        print("You can now run your experiment!")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
