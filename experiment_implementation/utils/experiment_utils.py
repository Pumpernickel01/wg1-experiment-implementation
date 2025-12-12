from __future__ import annotations

import argparse
import os
import random
from enum import Enum
from pathlib import Path

import constants
import pandas as pd


class SessionMode(Enum):
    TEST = 'test'
    MINIMAL = 'minimal'
    ADDITIONAL = 'additional'
    CORE = 'core'
    PILOT = 'pilot'


class ValidateParticipantIDAction(argparse.Action):

    def __init__(self, option_strings, dest, **kwargs):

        super().__init__(option_strings, dest, **kwargs)

    def __call__(self, parser, namespace, values, option_string=None):

        try:
            values = int(values)
        except ValueError:
            raise TypeError(
                'The participant ID must be an number. It cannot contain other symbols.',
            )

        # check whether the participant ID is already used (i.e. a folder with the same ID already exists)
        if os.path.isdir(f'{constants.RESULT_FOLDER_PATH}/core_dataset/{values}'):
            raise OSError(
                f'There is already a folder with the participant ID {values}. '
                f'Please check if the participant ID is correct. '
                f'If the ID is correct, make sure to rename the existing folder to e.g. "ID_test_run" (if it was '
                f'a test run).',
            )

        setattr(namespace, self.dest, values)


def create_results_folder(dataset) -> None:
    if not os.path.isdir(f'{constants.RESULT_FOLDER_PATH}/{dataset}/'):
        os.makedirs(f'{constants.RESULT_FOLDER_PATH}/{dataset}/')


def read_image_configuration(config_path: str) -> dict:
    image_config = {}

    with open(config_path, 'r', encoding='utf8') as configfile:
        for line in configfile:
            if line.startswith('RESOLUTION'):
                image_config['RESOLUTION'] = eval(line.split('=')[1])
            elif line.startswith('SCREEN_SIZE_CM'):
                image_config['SCREEN_SIZE_CM'] = eval(line.split('=')[1])
            elif line.startswith('DISTANCE_CM'):
                image_config['DISTANCE_CM'] = eval(line.split('=')[1])
            elif line.startswith('SCRIPT_DIRECTION'):
                image_config['SCRIPT_DIRECTION'] = eval(line.split('=')[1])
            elif line.startswith('LAB_NUMBER'):
                image_config['LAB_NUMBER'] = eval(line.split('=')[1])

    return image_config


def assign_random_question_version() -> int:
    """
    Randomly assign a question version (1-10) for this participant.
    Each version has a different layout of question images.

    Returns:
        int: Random version number between 1 and 10
    """
    return random.randint(1, 10)


def log_participant_text_assignment(participant_id: int, session_mode: SessionMode,
                                   experiment_rows: list, session_date: str,
                                   question_version: int) -> None:
    """
    Log which texts (name, ID, source) were assigned to this participant.
    This creates/updates an Excel file tracking which of the 8 possible texts each participant reads.

    Args:
        participant_id: The participant's ID
        session_mode: The session mode (test, minimal, pilot, core)
        experiment_rows: List of dictionaries containing experiment data
        session_date: Date of the session
        question_version: The question version (1-10) assigned to this participant
    """
    # Path to the tracking Excel file - saved in eye_tracking_data directory
    eye_tracking_dir = constants.EXP_ROOT_PATH / f'data/eye_tracking_data_{constants.LANGUAGE}_{constants.COUNTRY_CODE}_{constants.LAB_NUMBER}'
    # Create directory if it doesn't exist
    eye_tracking_dir.mkdir(parents=True, exist_ok=True)
    tracking_excel_path = eye_tracking_dir / 'participant_text_assignments.xlsx'

    # Prepare the row data
    row_data = {
        'participant_id': participant_id,
        'session_mode': session_mode.value,
        'session_date': session_date,
        'question_version': question_version,
    }

    # Filter out practice trials - they're just introduction and shouldn't be tracked
    experiment_only_rows = [row for row in experiment_rows if row.get('stimulus_type') != 'practice']

    # Add data for each trial (only actual experiment trials, not practice)
    for i, exp_row in enumerate(experiment_only_rows, 1):
        row_data[f'trial_{i}_text_name'] = exp_row['stimulus_name']
        row_data[f'trial_{i}_text_id'] = exp_row['stimulus_id']
        row_data[f'trial_{i}_source'] = exp_row['source_type']

    # Check if file exists
    file_exists = tracking_excel_path.exists()

    # Check if we need to remove any existing entry for this participant+session_mode combination
    if file_exists:
        existing_df = pd.read_excel(tracking_excel_path, engine='openpyxl')
        # Remove entry only if BOTH participant_id AND session_mode match
        # This allows same ID to be used across different session types (test vs core/pilot)
        mask = (existing_df['participant_id'] == participant_id) & (existing_df['session_mode'] == session_mode.value)
        if mask.any():
            existing_df = existing_df[~mask]
            # Write back without the old entry
            existing_df.to_excel(tracking_excel_path, index=False, engine='openpyxl')

    # Append the new assignment
    fieldnames = ['participant_id', 'session_mode', 'session_date', 'question_version',
                  'trial_1_text_name', 'trial_1_text_id', 'trial_1_source',
                  'trial_2_text_name', 'trial_2_text_id', 'trial_2_source',
                  'trial_3_text_name', 'trial_3_text_id', 'trial_3_source',
                  'trial_4_text_name', 'trial_4_text_id', 'trial_4_source']

    # Read existing data or create new dataframe
    if file_exists:
        df = pd.read_excel(tracking_excel_path, engine='openpyxl')
        # Append new row
        new_row_df = pd.DataFrame([row_data])
        df = pd.concat([df, new_row_df], ignore_index=True)
    else:
        # Create new dataframe with proper column order
        df = pd.DataFrame([row_data], columns=fieldnames)

    # Write to Excel
    df.to_excel(tracking_excel_path, index=False, engine='openpyxl')

    print(f"\n✓ Logged text assignments for participant {participant_id} to {tracking_excel_path}")


def _adjust_column_widths(excel_path: str) -> None:
    """
    Auto-adjust column widths in an Excel file to fit the content.

    Args:
        excel_path: Path to the Excel file
    """
    from openpyxl import load_workbook
    from openpyxl.utils import get_column_letter

    wb = load_workbook(excel_path)
    ws = wb.active

    # Iterate through all columns
    for column in ws.columns:
        max_length = 0
        column_letter = get_column_letter(column[0].column)

        for cell in column:
            try:
                # Get the length of the cell value
                if cell.value:
                    cell_length = len(str(cell.value))
                    if cell_length > max_length:
                        max_length = cell_length
            except:
                pass

        # Set column width with some padding (add 2 for padding)
        # Limit maximum width to 100 to avoid extremely wide columns
        adjusted_width = min(max_length + 2, 100)
        ws.column_dimensions[column_letter].width = adjusted_width

    wb.save(excel_path)


def _reorder_excel_columns(df: pd.DataFrame) -> pd.DataFrame:
    """
    Reorder Excel columns in a logical order:
    1. participant_id, session_mode, session_date, question_version
    2. For each trial (1-4): text_name, text_id, source, familiarity ratings, question answers
    3. Questionnaire answers (pq_*) at the end
    """
    # Define the base columns that should come first
    base_cols = ['participant_id', 'session_mode', 'session_date', 'question_version']

    # Build ordered column list
    ordered_cols = []

    # Add base columns that exist
    for col in base_cols:
        if col in df.columns:
            ordered_cols.append(col)

    # Add trial columns in order (trials 1-4)
    for trial_nr in range(1, 5):
        # Trial info columns
        trial_info_cols = [
            f'trial_{trial_nr}_text_name',
            f'trial_{trial_nr}_text_id',
            f'trial_{trial_nr}_source',
        ]
        for col in trial_info_cols:
            if col in df.columns:
                ordered_cols.append(col)

        # Familiarity rating columns (1-6, with labels)
        for fam_nr in range(1, 7):
            fam_col = f'trial_{trial_nr}_familiarity_{fam_nr}'
            fam_label_col = f'trial_{trial_nr}_familiarity_{fam_nr}_label'
            if fam_col in df.columns:
                ordered_cols.append(fam_col)
            if fam_label_col in df.columns:
                ordered_cols.append(fam_label_col)

        # Question answer columns (1-3 questions per trial)
        for q_nr in range(1, 4):
            q_cols = [
                f'trial_{trial_nr}_q{q_nr}_key',
                f'trial_{trial_nr}_q{q_nr}_correct',
                f'trial_{trial_nr}_q{q_nr}_answer_type',
                f'trial_{trial_nr}_q{q_nr}_answer_text',
                f'trial_{trial_nr}_q{q_nr}_correct_answer',
            ]
            for col in q_cols:
                if col in df.columns:
                    ordered_cols.append(col)

    # Add questionnaire columns (pq_*) at the end
    # Sort them numerically by extracting question numbers
    pq_cols = [col for col in df.columns if col.startswith('pq_')]

    def pq_sort_key(col_name):
        """Extract question number for proper numerical sorting"""
        import re
        # Try to find a number in the column name (e.g., pq_question_1, pq_question_10)
        match = re.search(r'question_(\d+)', col_name)
        if match:
            # Return tuple: (question_number, full_column_name)
            # This sorts by question number first, then by column name for ties
            return (int(match.group(1)), col_name)
        else:
            # For non-question columns (like pq_other_field), sort alphabetically at the end
            return (999999, col_name)

    pq_cols_sorted = sorted(pq_cols, key=pq_sort_key)
    ordered_cols.extend(pq_cols_sorted)

    # Add any remaining columns that weren't explicitly ordered
    remaining_cols = [col for col in df.columns if col not in ordered_cols]
    ordered_cols.extend(remaining_cols)

    return df[ordered_cols]


def update_participant_answers(participant_id: int, session_mode: SessionMode, trial_answers: dict) -> None:
    """
    Update the participant's row in the tracking Excel with their trial answers
    (familiarity ratings and comprehension question answers).

    Args:
        participant_id: The participant's ID
        session_mode: The session mode (core/pilot/test)
        trial_answers: Dictionary with trial answers in format:
            {trial_nr: {'stimulus_name': str, 'familiarity_1': int, ..., 'familiarity_6': int,
                        'questions': [{'question_number': int, 'answer': str, 'correct': bool}, ...]}}
    """
    eye_tracking_dir = constants.EXP_ROOT_PATH / f'data/eye_tracking_data_{constants.LANGUAGE}_{constants.COUNTRY_CODE}_{constants.LAB_NUMBER}'
    tracking_excel_path = eye_tracking_dir / 'participant_text_assignments.xlsx'

    if not tracking_excel_path.exists():
        print(f"Warning: Tracking Excel file not found at {tracking_excel_path}")
        return

    # Read existing data
    df = pd.read_excel(tracking_excel_path, engine='openpyxl')

    # Convert participant_id to int for comparison (in case it's passed as string like "001")
    try:
        participant_id_int = int(participant_id)
    except (ValueError, TypeError):
        participant_id_int = participant_id

    # Find the row for this participant and session mode
    mask = (df['participant_id'] == participant_id_int) & (df['session_mode'] == session_mode.value)
    if not mask.any():
        print(f"Warning: No entry found for participant {participant_id} with session mode {session_mode.value}")
        return

    row_idx = df[mask].index[0]

    # Familiarity rating labels mapping
    # Screen 1 has 3 options (Yes/No/Don't remember)
    familiarity_1_labels = {1: 'Taip', 2: 'Ne', 3: 'Neprisimenu'}
    # Screen 2 has percentage options
    familiarity_2_labels = {1: '0%', 2: '25%', 3: '50%', 4: '75%', 5: '100%'}
    # Screens 3-6 have 5-point Likert scale
    likert_labels = {
        1: 'visiškai sutinku',
        2: 'sutinku',
        3: 'nei sutinku, nei nesutinku',
        4: 'nesutinku',
        5: 'visiškai nesutinku'
    }

    # Add columns for each trial's answers
    for trial_nr, trial_data in trial_answers.items():
        # Add familiarity ratings with both number and text label
        for i in range(1, 7):
            rating_value = trial_data.get(f'familiarity_{i}', '')
            df.loc[row_idx, f'trial_{trial_nr}_familiarity_{i}'] = rating_value

            # Add text label based on which familiarity screen
            if rating_value != '' and rating_value is not None:
                if i == 1:
                    label = familiarity_1_labels.get(rating_value, '')
                elif i == 2:
                    label = familiarity_2_labels.get(rating_value, '')
                else:
                    label = likert_labels.get(rating_value, '')
                df.loc[row_idx, f'trial_{trial_nr}_familiarity_{i}_label'] = label

        # Add question answers (up to 3 questions per trial)
        for q_idx, q_data in enumerate(trial_data.get('questions', []), 1):
            # Save direction key pressed
            df.loc[row_idx, f'trial_{trial_nr}_q{q_idx}_key'] = q_data.get('answer_key', q_data.get('answer', ''))
            # Save whether correct
            df.loc[row_idx, f'trial_{trial_nr}_q{q_idx}_correct'] = q_data.get('correct', '')
            # Save the answer type (target, distractor_a, distractor_b, distractor_c)
            df.loc[row_idx, f'trial_{trial_nr}_q{q_idx}_answer_type'] = q_data.get('answer_type', '')
            # Save the answer text (what the participant chose)
            df.loc[row_idx, f'trial_{trial_nr}_q{q_idx}_answer_text'] = q_data.get('answer_text', '')
            # Save the correct answer text
            df.loc[row_idx, f'trial_{trial_nr}_q{q_idx}_correct_answer'] = q_data.get('correct_answer_text', '')

    # Reorder columns in logical order
    df = _reorder_excel_columns(df)

    # Write back to Excel
    df.to_excel(tracking_excel_path, index=False, engine='openpyxl')

    # Auto-adjust column widths
    _adjust_column_widths(tracking_excel_path)

    print(f"\n✓ Updated answers for participant {participant_id} in {tracking_excel_path}")


def update_participant_questionnaire(participant_id: int, session_mode: SessionMode, questionnaire_data: dict) -> None:
    """
    Update the participant's row in the tracking Excel with their questionnaire answers.

    Args:
        participant_id: The participant's ID
        session_mode: The session mode (core/pilot/test)
        questionnaire_data: Dictionary with questionnaire answers
    """
    eye_tracking_dir = constants.EXP_ROOT_PATH / f'data/eye_tracking_data_{constants.LANGUAGE}_{constants.COUNTRY_CODE}_{constants.LAB_NUMBER}'
    tracking_excel_path = eye_tracking_dir / 'participant_text_assignments.xlsx'

    if not tracking_excel_path.exists():
        print(f"Warning: Tracking Excel file not found at {tracking_excel_path}")
        return

    # Read existing data
    df = pd.read_excel(tracking_excel_path, engine='openpyxl')

    # Convert participant_id to int for comparison (in case it's passed as string like "001")
    try:
        participant_id_int = int(participant_id)
    except (ValueError, TypeError):
        participant_id_int = participant_id

    # Find the row for this participant and session mode
    mask = (df['participant_id'] == participant_id_int) & (df['session_mode'] == session_mode.value)
    if not mask.any():
        print(f"Warning: No entry found for participant {participant_id} with session mode {session_mode.value}")
        return

    row_idx = df[mask].index[0]

    # Add questionnaire answers with 'pq_' prefix
    for key, value in questionnaire_data.items():
        col_name = f'pq_{key}'
        df.loc[row_idx, col_name] = value

    # Reorder columns in logical order (questionnaire at the end)
    df = _reorder_excel_columns(df)

    # Write back to Excel
    df.to_excel(tracking_excel_path, index=False, engine='openpyxl')

    # Auto-adjust column widths
    _adjust_column_widths(tracking_excel_path)

    print(f"\n✓ Updated questionnaire answers for participant {participant_id} in {tracking_excel_path}")


def check_participant_already_exists(participant_id: int, dataset_type: str,
                                     participant_result_folder: str, session_mode: SessionMode) -> None:
    """
    Check if a participant already has data collected for this specific session mode.
    Raises ValueError if participant already exists with completed data.
    """
    relative_exp_result_path = f'{constants.RESULT_FOLDER_PATH}/{dataset_type.lower()}/{participant_result_folder}'

    # Check if the folder exists first
    if not os.path.exists(relative_exp_result_path):
        # No folder exists, participant hasn't run before
        return

    # Folder exists - check if there's any completed data
    # We check for completed_stimuli.csv instead of requiring EDF file
    completed_csv_path = f'{relative_exp_result_path}/logfiles/completed_stimuli.csv'
    if not os.path.exists(completed_csv_path):
        # Folder exists but no data was collected, safe to proceed
        return

    # Check if any trials were actually completed
    try:
        completed_df = pd.read_csv(completed_csv_path, sep=',', encoding='utf8')
        # If there are any completed trials (completed=1), block reuse
        if not completed_df.empty and (completed_df['completed'] == 1).any():
            raise ValueError(
                f'You already ran an experiment with participant ID {participant_id}. '
                f'Please check the participant ID or choose another one. '
                f'If you need to continue an interrupted session, use the "Continue Session" option.'
            )
    except (pd.errors.EmptyDataError, KeyError):
        # File exists but is empty or malformed, safe to proceed
        return


def determine_last_stimulus(relative_exp_result_path: str) -> tuple[pd.DataFrame, str, int | None, str | None] | None:
    csv_path = f'{relative_exp_result_path}/logfiles/completed_stimuli.csv'
    if os.path.isfile(csv_path):
        completed_stimuli_df = pd.read_csv(csv_path, sep=',', encoding='utf8')

    # if the file does not exist or is empty, we return None as the experiment was interrupted before
    # anything could happen and restart the session from the beginning with the same ID
    else:
        return None
    if completed_stimuli_df.empty:
        # should not happen but you never know
        return None

    if not len(list(Path(relative_exp_result_path).glob('*.edf'))) == 1:
        raise FileNotFoundError(f'Continue session: No EDF file found in the {relative_exp_result_path}. '
                                f'Please check the path. '
                                f'You HAVE to copy the edf file from the host PC otherwise it will be overwritten.')

    # if the file is empty, we return None
    try:
        last_row = completed_stimuli_df.iloc[-1]
    except IndexError:
        return completed_stimuli_df, csv_path, None, None

    if last_row['completed'] == 'restart':
        new_exp_path = last_row['stimulus_name']
        return determine_last_stimulus(new_exp_path)

    if last_row['completed'] == 1:
        return completed_stimuli_df, csv_path, last_row['stimulus_id'], last_row['trial_id']
    # in case that the last stimulus has not been completed, we need to go back one stimulus
    elif last_row['completed'] == 0:
        # if the first stimulus was started but not completed we will start afresh
        try:
            second_last_row = completed_stimuli_df.iloc[-2]
        except IndexError:
            return completed_stimuli_df, csv_path, None, None

        return completed_stimuli_df, csv_path, second_last_row['stimulus_id'], second_last_row['trial_id']


def check_if_testing_images() -> bool:
    """
    Check if the images are for testing purposes.
    """
    # in the stimulus version files if there are only 10 versions or less these are the testing images,
    # there need to be 250 for the piloting and the real experiment

    num_versions = constants.NUM_VERSIONS

    if num_versions <= 10:
        return True

    elif num_versions == 250:
        return False
