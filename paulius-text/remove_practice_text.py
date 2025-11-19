import csv
import sys
import io

# Set UTF-8 encoding for console output
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

# CSV file path
CSV_FILE = "../experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/multipleye_stimuli_experiment_lt_lt_1_with_img_paths.csv"

def remove_practice_text():
    """Remove the Lit_NorthWind practice text from the CSV file."""
    print("=" * 80)
    print("Removing practice text (Lit_NorthWind) from CSV...")
    print("=" * 80)

    # Read the CSV
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames
        rows = list(reader)

    print(f"Before: {len(rows)} rows")
    for row in rows:
        print(f"  - ID {row['stimulus_id']}: {row['stimulus_name']} ({row['stimulus_type']})")

    # Filter out the practice text (Lit_NorthWind, ID 7)
    filtered_rows = [row for row in rows if row['stimulus_id'] != '7']

    print(f"\nAfter: {len(filtered_rows)} rows")
    for row in filtered_rows:
        print(f"  - ID {row['stimulus_id']}: {row['stimulus_name']} ({row['stimulus_type']})")

    # Write back to CSV
    with open(CSV_FILE, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(filtered_rows)

    print(f"\n✓ CSV file updated: {CSV_FILE}")
    print("=" * 80)

if __name__ == "__main__":
    try:
        remove_practice_text()
        print("\nSUCCESS! Practice text removed from CSV file.")
        print("You can now run your experiment!")
    except Exception as e:
        print(f"\n✗ Error: {e}")
        import traceback
        traceback.print_exc()
