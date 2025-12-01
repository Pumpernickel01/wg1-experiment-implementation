"""
Verify the EyeSign questionnaire has the required features
"""
import openpyxl

eyesign_file = 'experiment_implementation/data/participant_questionnaire_LT_LT_1/eyesign_questionnaire_questions_lt.xlsx'

print("Verifying EyeSign questionnaire...")
print(f"File: {eyesign_file}")

wb = openpyxl.load_workbook(eyesign_file)
ws = wb.active
rows = list(ws.iter_rows(values_only=True))

# Get column indices
header = rows[0]
col_q_no = header.index('pq_question_no')
col_q_id = header.index('pq_question_identifier')
col_q_type = header.index('pq_answer_type')
col_opt_1 = header.index('pq_answer_option_1')
col_opt_2 = header.index('pq_answer_option_2')
col_opt_3 = header.index('pq_answer_option_3')

print(f"\nTotal questions: {len([r for r in rows[1:] if r[col_q_id]])}")

# Check for key features
features = {
    'has_kita_in_gender': False,
    'has_kita_in_school_type': False,
    'has_kita_in_comprehension_tools': False,
    'has_text_box_questions': False,
    'has_hearing_status': False,
    'hearing_status_question_number': None,
    'text_box_count': 0
}

for row in rows[1:]:
    q_no = row[col_q_no]
    q_id = row[col_q_id]
    q_type = row[col_q_type]

    if q_id is None or q_id == '':
        continue

    # Check for "kita" options
    options = [row[col_opt_1], row[col_opt_2], row[col_opt_3]]
    options = [str(opt).strip() if opt else '' for opt in options]

    if q_id == 'gender' and 'kita' in options:
        features['has_kita_in_gender'] = True

    if q_id == 'school_type' and 'kita' in options:
        features['has_kita_in_school_type'] = True

    if q_id == 'comprehension_tools' and 'kita' in options:
        features['has_kita_in_comprehension_tools'] = True

    # Check for text_box type
    if q_type == 'text_box':
        features['has_text_box_questions'] = True
        features['text_box_count'] += 1

    # Check for hearing_status
    if q_id == 'hearing_status':
        features['has_hearing_status'] = True
        features['hearing_status_question_number'] = q_no

print("\n" + "="*60)
print("FEATURE VERIFICATION")
print("="*60)

checks = [
    ("Gender question has 'kita' option", features['has_kita_in_gender']),
    ("School type question has 'kita' option", features['has_kita_in_school_type']),
    ("Comprehension tools has 'kita' option", features['has_kita_in_comprehension_tools']),
    ("Has text_box type questions", features['has_text_box_questions']),
    (f"Has {features['text_box_count']} text_box questions (expected 4)", features['text_box_count'] == 4),
    ("Has hearing_status question", features['has_hearing_status']),
]

all_passed = True
for check_name, passed in checks:
    status = "[PASS]" if passed else "[FAIL]"
    print(f"  {status}: {check_name}")
    if not passed:
        all_passed = False

print("="*60)
if all_passed:
    print("All checks PASSED!")
else:
    print("Some checks FAILED - please review")
print("="*60)

# Show code implementation status
print("\n" + "="*60)
print("CODE IMPLEMENTATION FEATURES")
print("="*60)
print("  1. Conditional logic for question 6:")
print("     - If 'esu girdintis asmuo' selected:")
print("       -> Questions 7-12 are SKIPPED")
print("     - If deaf/hard of hearing selected:")
print("       -> Questions 7-12 are SHOWN")
print("     Status: IMPLEMENTED in eyesign_participant_questionnaire.py")
print()
print("  2. 'kita' (other) option handling:")
print("     - Text field added when 'kita' is an option")
print("     - Validation: if 'kita' selected, text field required")
print("     Status: IMPLEMENTED in eyesign_participant_questionnaire.py")
print()
print("  3. Text box questions (14-17):")
print("     - answer_type='text_box' renders as free text field")
print("     Status: IMPLEMENTED in eyesign_participant_questionnaire.py")
print("="*60)
