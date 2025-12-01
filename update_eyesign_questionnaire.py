"""
Script to create a properly structured EyeSign questionnaire Excel file
"""
import openpyxl
from pathlib import Path

# Read the source Excel file
source_file = Path(r'C:\Users\pauli\InoSportas\MultiplEYE\SignEYE\paulius-text\excel\EyeSign_questionnaire_questions_lt.xlsx')
wb = openpyxl.load_workbook(source_file)
ws = wb.active

# Define the complete question data with proper identifiers
questions_data = [
    # Row 0 is the header - leave as is
    # Questions 1-5 are already correct

    # Question 6 - Hearing status (fix identifier)
    {
        'row': 7,  # row index 6 + 1 for header
        'pq_question_identifier': 'hearing_status',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 7 - When lost hearing (fix identifier, conditional)
    {
        'row': 8,
        'pq_question_identifier': 'hearing_loss_timing',
        'pq_question_type': 1,  # Changed from 0 to 1 to match others
        'pq_answer_type': 'dropdown'
    },
    # Question 8 - Hearing aids usage (add identifier)
    {
        'row': 9,
        'pq_question_identifier': 'hearing_aids_usage',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 9 - Communication method (add identifier)
    {
        'row': 10,
        'pq_question_identifier': 'communication_method',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 10 - Sign language level (add identifier)
    {
        'row': 11,
        'pq_question_identifier': 'sign_language_level',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 11 - School type (add identifier)
    {
        'row': 12,
        'pq_question_identifier': 'school_type',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 12 - Language comprehension tools (add identifier)
    {
        'row': 13,
        'pq_question_identifier': 'comprehension_tools',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 13 - Childhood languages (add identifier) - this exists in the original system
    {
        'row': 14,
        'pq_question_identifier': 'childhood_languages',
        'pq_question_type': 1,
        'pq_answer_type': 'dropdown'
    },
    # Question 14 - Native language (add identifier) - free text
    {
        'row': 15,
        'pq_question_identifier': 'native_language_1',
        'pq_question_type': 1,
        'pq_answer_type': 'text'
    },
    # Question 15 - Other languages at home (add identifier) - free text
    {
        'row': 16,
        'pq_question_identifier': 'other_home_languages',
        'pq_question_type': 1,
        'pq_answer_type': 'text'
    },
    # Question 16 - Current language (add identifier) - free text
    {
        'row': 17,
        'pq_question_identifier': 'use_language',
        'pq_question_type': 1,
        'pq_answer_type': 'text'
    },
    # Question 17 - Reading time (add identifier) - free text or number
    {
        'row': 18,
        'pq_question_identifier': 'reading_time',
        'pq_question_type': 1,
        'pq_answer_type': 'text'
    }
]

# Column indices (0-indexed)
COL_PQ_QUESTION_TYPE = 13  # column N
COL_PQ_QUESTION_IDENTIFIER = 14  # column O
COL_PQ_ANSWER_TYPE = 15  # column P

# Update the Excel file
for question in questions_data:
    row_idx = question['row']
    ws.cell(row=row_idx, column=COL_PQ_QUESTION_TYPE + 1, value=question['pq_question_type'])
    ws.cell(row=row_idx, column=COL_PQ_QUESTION_IDENTIFIER + 1, value=question['pq_question_identifier'])
    ws.cell(row=row_idx, column=COL_PQ_ANSWER_TYPE + 1, value=question['pq_answer_type'])

# Save to the output location
output_file = Path(r'C:\Users\pauli\InoSportas\MultiplEYE\SignEYE\experiment_implementation\data\participant_questionnaire_LT_LT_1\eyesign_questionnaire_questions_lt.xlsx')
wb.save(output_file)
print(f"Saved updated questionnaire to: {output_file}")

# Print the updated data for verification
print("\nUpdated questions:")
for row_idx in range(1, 19):  # rows 1-18 (excluding header)
    question_no = ws.cell(row=row_idx + 1, column=1).value
    question_text = ws.cell(row=row_idx + 1, column=2).value
    question_identifier = ws.cell(row=row_idx + 1, column=COL_PQ_QUESTION_IDENTIFIER + 1).value
    print(f"{question_no}: {question_identifier} - {question_text}")
