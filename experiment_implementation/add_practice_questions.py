"""
Script to add practice questions (07111 and 07131) to all question version CSVs
"""
import csv
import os
import shutil
from pathlib import Path

# Base directory
BASE_DIR = Path("data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/question_images_lt_lt_1")

# Practice question image files paths
PRACTICE_QUESTIONS_SOURCE = Path("data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/stimuli_images_lt_lt_1/PRACTICE_stimuli/questions")

# Define the two practice questions we need to add
# Question 07111
practice_q1 = {
    'item_id': 'MPRC_Lit_NorthWind_lt_07111',
    'stimulus_name': 'text',  # This matches the folder name in PRACTICE_stimuli
    'language_code': 'lt',
    'stimulus_id': 7,
    'snippet_no': 1,
    'condition_no': 1,
    'question_no': 1,
    'stimulus_text_without_annotated_spans': '',  # Empty for practice
    'stimulus_text_with_annotated_spans': '',  # Empty for practice
    'stimulus_type': 'practice',
    'condition_name': 'local',
    'question': 'Practice question 1',  # You can update this with actual question text
    'target': 'Correct answer',  # You can update this with actual answer
    'distractor_a': 'Distractor A',
    'distractor_b': 'Distractor B',
    'distractor_c': 'Distractor C',
    'target_span_target_distractor_a_text': '',
    'distractor_span_distractor_b_text': '',
    'target_key': 'left',
    'distractor_a_key': 'down',
    'distractor_b_key': 'up',
    'distractor_c_key': 'right'
}

# Question 07131
practice_q2 = {
    'item_id': 'MPRC_Lit_NorthWind_lt_07131',
    'stimulus_name': 'text',  # This matches the folder name in PRACTICE_stimuli
    'language_code': 'lt',
    'stimulus_id': 7,
    'snippet_no': 1,
    'condition_no': 3,
    'question_no': 1,
    'stimulus_text_without_annotated_spans': '',  # Empty for practice
    'stimulus_text_with_annotated_spans': '',  # Empty for practice
    'stimulus_type': 'practice',
    'condition_name': 'global',
    'question': 'Practice question 2',  # You can update this with actual question text
    'target': 'Correct answer',  # You can update this with actual answer
    'distractor_a': 'Distractor A',
    'distractor_b': 'Distractor B',
    'distractor_c': 'Distractor C',
    'target_span_target_distractor_a_text': '',
    'distractor_span_distractor_b_text': '',
    'target_key': 'right',
    'distractor_a_key': 'down',
    'distractor_b_key': 'left',
    'distractor_c_key': 'up'
}

def copy_practice_question_images():
    """Copy practice question images to all version folders"""
    source_dir = Path(PRACTICE_QUESTIONS_SOURCE)

    for version in range(1, 11):
        dest_dir = BASE_DIR / f"question_images_version_{version}"
        dest_dir.mkdir(parents=True, exist_ok=True)

        # Copy both question image files (using v1 for all versions for now)
        q1_source = source_dir / "Lit_NorthWind_id7_question_07111_lt_v1.png"
        q2_source = source_dir / "Lit_NorthWind_id7_question_07131_lt_v1.png"

        q1_dest = dest_dir / "Lit_NorthWind_id7_question_07111_lt.png"
        q2_dest = dest_dir / "Lit_NorthWind_id7_question_07131_lt.png"

        # Copy files if they don't exist
        if q1_source.exists() and not q1_dest.exists():
            shutil.copy(q1_source, q1_dest)
            print(f"Copied {q1_source.name} to {dest_dir}")

        if q2_source.exists() and not q2_dest.exists():
            shutil.copy(q2_source, q2_dest)
            print(f"Copied {q2_source.name} to {dest_dir}")

def add_practice_questions_to_csvs():
    """Add practice questions to all question version CSVs"""

    for version in range(1, 11):
        csv_path = BASE_DIR / f"question_images_version_{version}" / f"multipleye_comprehension_questions_lt_question_images_version_{version}_with_img_paths.csv"

        if not csv_path.exists():
            print(f"Warning: {csv_path} does not exist, skipping...")
            continue

        # Read the existing CSV
        rows = []
        headers = []
        practice_exists = False

        with open(csv_path, 'r', encoding='utf-8') as f:
            reader = csv.DictReader(f)
            headers = reader.fieldnames
            for row in reader:
                rows.append(row)
                if row.get('stimulus_id') == '7':
                    practice_exists = True

        if practice_exists:
            print(f"Practice questions already exist in version {version}, skipping...")
            continue

        # Create practice question rows with correct image paths
        q1 = practice_q1.copy()
        q1['question_img_path'] = f"data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/question_images_lt_lt_1/question_images_version_{version}/Lit_NorthWind_id7_question_07111_lt.png"
        q1['question_img_file'] = "Lit_NorthWind_id7_question_07111_lt.png"

        q2 = practice_q2.copy()
        q2['question_img_path'] = f"data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/question_images_lt_lt_1/question_images_version_{version}/Lit_NorthWind_id7_question_07131_lt.png"
        q2['question_img_file'] = "Lit_NorthWind_id7_question_07131_lt.png"

        # Add practice questions to the rows
        rows.append(q1)
        rows.append(q2)

        # Save the updated CSV
        with open(csv_path, 'w', encoding='utf-8', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=headers)
            writer.writeheader()
            writer.writerows(rows)

        print(f"Added practice questions to version {version}")

if __name__ == "__main__":
    print("=" * 80)
    print("Adding Practice Questions to Question CSVs")
    print("=" * 80)
    print()

    print("Step 1: Copying practice question images...")
    copy_practice_question_images()
    print()

    print("Step 2: Adding practice questions to CSVs...")
    add_practice_questions_to_csvs()
    print()

    print("=" * 80)
    print("DONE!")
    print("=" * 80)
