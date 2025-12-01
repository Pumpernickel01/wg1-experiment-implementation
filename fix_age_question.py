import openpyxl

# Load the Excel file
wb = openpyxl.load_workbook('experiment_implementation/data/participant_questionnaire_LT_LT_1/eyesign_questionnaire_questions_lt.xlsx')
ws = wb.active

# Find the age question (row 4, question 3)
# Change answer_type from 'interval' to 'dropdown'
# Row 4, column 16 (pq_answer_type)
ws.cell(row=4, column=16).value = 'dropdown'

# Save the file
wb.save('eyesign_questionnaire_questions_lt_fixed.xlsx')
print('Fixed age question answer_type from interval to dropdown')
print('Saved to: eyesign_questionnaire_questions_lt_fixed.xlsx')

