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
