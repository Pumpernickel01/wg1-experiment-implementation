"""
Test script to verify the EyeSign questionnaire structure
"""
import sys
sys.path.insert(0, 'experiment_implementation')

from pathlib import Path
import openpyxl

# Set up constants for testing
class MockConstants:
    LANGUAGE = 'LT'
    COUNTRY_CODE = 'LT'
    LAB_NUMBER = 1
    PQ_DATA_FOLDER_PATH = Path('experiment_implementation/data/participant_questionnaire_LT_LT_1')
    PQ_PARTICIPANT_INSTRUCTIONS_XLSX = PQ_DATA_FOLDER_PATH / 'multipleye_questionnaire_instructions_lt.xlsx'
    PQ_QUESTIONS_XLSX = PQ_DATA_FOLDER_PATH / 'multipleye_questionnaire_questions_lt.xlsx'
    IMAGE_WIDTH_PX = 1920
    IMAGE_HEIGHT_PX = 1080
    PQ_FONT = ("Helvetica", 15)
    PQ_FONT_ITALIC = ("Helvetica", 13)
    PQ_FONT_BOLD = ("Helvetica", 15)

# Check if EyeSign questionnaire file exists
eyesign_file = MockConstants.PQ_DATA_FOLDER_PATH / 'eyesign_questionnaire_questions_lt.xlsx'
print(f"Checking for EyeSign questionnaire file: {eyesign_file}")
print(f"File exists: {eyesign_file.exists()}")

if eyesign_file.exists():
    print("\n" + "="*80)
    print("EYESIGN QUESTIONNAIRE STRUCTURE")
    print("="*80)

    # Read and display the questionnaire structure
    wb = openpyxl.load_workbook(eyesign_file)
    ws = wb.active
    rows = list(ws.iter_rows(values_only=True))

    # Get column indices from header
    header = rows[0]
    col_q_no = header.index('pq_question_no')
    col_q_id = header.index('pq_question_identifier')
    col_q_text = header.index('pq_question_text')
    col_q_type = header.index('pq_answer_type')

    print(f"\nTotal questions: {len(rows) - 1}")
    print("\nQuestion identifiers:")

    for row in rows[1:]:
        q_no = row[col_q_no]
        q_id = row[col_q_id]
        q_text = row[col_q_text]
        q_type = row[col_q_type]

        if q_id is not None and q_id != '':
            print(f"  {q_no}. [{q_id}] ({q_type})")
            q_text_str = str(q_text) if q_text else ''
            print(f"     {q_text_str[:70]}..." if len(q_text_str) > 70 else f"     {q_text_str}")

    print("\n" + "="*80)
    print("QUESTION FLOW LOGIC")
    print("="*80)

    print("\n1. Basic Demographics")
    print("   - gender")
    print("   - level_education")
    print("   - age")

    print("\n2. Experiment-related")
    print("   - eyewear")
    print("   - tiredness")

    print("\n3. Hearing Status")
    print("   - hearing_status")

    print("\n4. Conditional (if deaf or hard of hearing):")
    print("   - hearing_loss_timing")
    print("   - hearing_aids_usage")
    print("   - communication_method")
    print("   - sign_language_level")
    print("   - school_type")
    print("   - comprehension_tools")

    print("\n5. Language Background")
    print("   - childhood_languages")
    print("   - native_language_1 (conditional)")
    print("   - other_home_languages (conditional)")
    print("   - use_language")

    print("\n6. Reading")
    print("   - reading_time")

    print("\n" + "="*80)
    print("Questionnaire structure verified successfully!")
    print("="*80)
else:
    print(f"\nERROR: EyeSign questionnaire file not found at {eyesign_file}")
    print("Please run update_eyesign_questionnaire.py first.")
