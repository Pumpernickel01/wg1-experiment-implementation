import argparse
import json
import os.path
from pprint import pprint

import pandas as pd
from PyQt6 import QtGui, QtWidgets
from psychopy import gui

import constants
from utils.experiment_utils import update_participant_questionnaire
from start_multipleye_session import SessionMode


class EyeSignParticipantQuestionnaire:
    """
    Simplified questionnaire for EyeSign experiment focusing on hearing status and sign language proficiency.
    """

    def __init__(self, participant_identifier: int, results_folder: str, session_mode: SessionMode = None):
        self.instructions, self.questions = self.load_data()
        self.participant_id = participant_identifier
        self.pq_data = {}
        self.confirmation_data = {}
        self.results_folder = results_folder
        self.session_mode = session_mode

    def load_data(self):
        """
        Load questionnaire instructions and questions from Excel files.
        Questions are indexed by question number (pq_question_no) for easier tracking.
        """
        # Read the instructions to a dictionary
        pq_instructions_dict = pd.read_excel(
            constants.PQ_PARTICIPANT_INSTRUCTIONS_XLSX,
            index_col='pq_instructions'
        ).to_dict(orient='dict')
        pq_instructions_dict = pq_instructions_dict['pq_text']

        # Read questions using question number as index
        pq_questions = pd.read_excel(constants.PQ_QUESTIONS_XLSX, index_col='pq_question_no').fillna('')
        pq_questions = pq_questions.to_dict(orient='index')

        return pq_instructions_dict, pq_questions

    def run_questionnaire(self):
        """
        Run the EyeSign questionnaire with conditional flow based on hearing status.
        Questions are now referenced by their question number (1-17) for easier tracking.
        """
        # Page 1: Questions 1-3 (Demographics)
        self._show_questions(
            self.instructions['pq_initial_message'],
            [1, 2, 3],  # gender, education, age
            button=self.instructions['pq_next_button'],
        )

        # Page 2: Questions 4-5 (Physical state)
        self._show_questions(
            '',
            [4, 5],  # eyewear, tiredness
            button=self.instructions['pq_next_button'],
        )

        # Page 3: Question 6 (BRANCHING POINT - Hearing status)
        self._show_questions(
            '',
            [6],  # hearing status
            button=self.instructions['pq_next_button'],
        )

        # Check hearing status for conditional branching
        # Question 6 is stored with key 'question_6' in pq_data
        hearing_status = self.pq_data.get('question_6', '')
        is_hearing_person = 'esu girdintis asmuo' in hearing_status.lower()

        # Conditional: Only show questions 7-12 if NOT a hearing person
        if not is_hearing_person:
            # Page 4: Questions 7-9 (Hearing details)
            self._show_questions(
                '',
                [7, 8, 9],  # when lost hearing, hearing aids, communication method
                button=self.instructions['pq_next_button'],
            )

            # Page 5: Questions 10-12 (Sign language and education)
            self._show_questions(
                '',
                [10, 11, 12],  # sign language level, school type, comprehension tools
                button=self.instructions['pq_next_button'],
            )

        # Page 6: Question 13 (Language background - ALWAYS shown)
        self._show_questions(
            '',
            [13],  # childhood languages
            button=self.instructions['pq_next_button'],
        )

        # Page 7: Questions 14-15 (Native languages)
        self._show_questions(
            '',
            [14, 15],  # native language, other home languages
            button=self.instructions['pq_next_button'],
        )

        # Page 8: Questions 16-17 (Current usage - FINAL PAGE)
        self._show_questions(
            '',
            [16, 17],  # current language use, reading time
            button=self.instructions['pq_submit_button'],
        )

        # Save data
        self._save_data()

        # Show goodbye message
        gui.infoDlg(prompt=self.instructions['pq_final_message'])

    def _save_data(self):
        """
        Save questionnaire data to JSON file and to the tracking Excel.
        """
        result_file_name = (
            f'/{self.participant_id}_{constants.LANGUAGE}_'
            f'{constants.COUNTRY_CODE}_{constants.LAB_NUMBER}_eyesign_pq_data'
        )

        result_file_path = self.results_folder + result_file_name + '.json'

        with open(result_file_path, 'w', encoding='utf8') as f:
            json.dump(self.pq_data, f, indent=4, ensure_ascii=False)

        print(f"Saved questionnaire data to: {result_file_path}")

        # Also save to the tracking Excel if session_mode is available
        if self.session_mode:
            update_participant_questionnaire(self.participant_id, self.session_mode, self.pq_data)

    def _show_questions(
        self,
        instructions: str,
        questions: list,
        button: str,
        existing_data: dict = None,
        keys: list = None,
        option_labels: list[tuple[str, str]] = None,
        option_type: str = None,
        optional: bool = False,
        confirmed: bool = False,
        recalled: bool = False
    ) -> None:
        """
        Show the questions in a dialog box and save the answers to the pq_data dictionary.

        Parameters:
        -----------
        instructions: str
            the instructions for the questionnaire
        questions: list
            the identifiers of the questions to be shown
        button: str
            the button text
        existing_data: dict
            the answers to the questions that have already been answered
        keys: list
            in case that the keys that should be used for the final data are not the same
            as the question identifiers
        option_labels: list[tuple(str, str)]
            labels for additional free text options together with their identifiers
        option_type: str
            the type of the additional options, either 'text' or 'checkbox'
        optional: bool
            whether the questions are optional or not
        confirmed: bool
            whether the answers have been confirmed or not
        recalled: bool
            whether the questions are being recalled or not
        """
        if (option_type is None and option_labels is not None) or \
           (option_type is not None and option_labels is None):
            raise ValueError('If option labels are passed, the option type must be specified.')

        if existing_data is None:
            existing_data = {}

        # Dialog size
        DIALOG_W = int(constants.IMAGE_WIDTH_PX)
        DIALOG_H = int(constants.IMAGE_HEIGHT_PX * 0.7)
        TOP_LEFT = (10, 10)

        pq_gui = gui.Dlg(
            title=self.instructions['pq_title'],
            pos=TOP_LEFT,
            size=(800, 900),
        )

        # Set dialog size
        pq_gui.setMinimumWidth(DIALOG_W)
        pq_gui.setMaximumWidth(DIALOG_W)
        pq_gui.setMinimumHeight(DIALOG_H)
        pq_gui.setMaximumHeight(DIALOG_H)

        try:
            pq_gui.cancelBtn.setHidden(True)
            pq_gui.okBtn.setText(button)
        except AttributeError:
            pass

        # Add instructions
        font = QtGui.QFont(*constants.PQ_FONT_BOLD)
        font.setBold(True)
        initial_text = pq_gui.addText(instructions)
        initial_text.setFont(font)

        if not recalled:
            if keys is None:
                # Create keys in format 'question_N' for question numbers
                keys = [f'question_{q}' if isinstance(q, int) else q for q in questions]
            questions = list(zip(questions, keys))

        if not existing_data:
            pq_data = {}
        else:
            pq_data = existing_data

        # Track questions with "kita" option for validation
        kita_questions = {}

        # Add questions
        for question_id, question_key in questions:
            answer_type = self.questions[question_id]["pq_answer_type"]

            # Collect options
            if answer_type == 'interval':
                interval = self.questions[question_id]["pq_answer_option_1"].split(';')
                options = list(range(int(interval[0]), int(interval[1]) + 1))
                has_kita = False
            elif answer_type == 'dropdown':
                options = []
                has_kita = False
                for i in range(1, 11):
                    option = self.questions[question_id].get(f'pq_answer_option_{i}', '').strip()
                    if option:
                        options.append(option)
                        if option.lower() == 'kita':
                            has_kita = True
            elif answer_type == 'text_box':
                # Text box type - free text field
                options = []
                has_kita = False
            else:
                # other types
                options = []
                has_kita = False

            # Add field
            if len(options) > 0:
                if len(options) > 1:
                    options.insert(0, '')

                question_text = pq_gui.addField(
                    question_key,
                    label=self.questions[question_id]["pq_question_text"],
                    choices=options,
                    initial=existing_data.get(question_key, ''),
                    tip=self.questions[question_id].get("pq_question_help", '')
                )
                question_text.setFont(QtGui.QFont(*constants.PQ_FONT_BOLD))

                # If "kita" is an option, add a text field for specification
                if has_kita:
                    kita_key = f"{question_key}_kita_specify"
                    kita_questions[question_key] = kita_key
                    # Add text field directly below the dropdown
                    kita_text_field = pq_gui.addField(
                        kita_key,
                        label="Prašome patikslinti:",
                        initial=existing_data.get(kita_key, '')
                    )
            else:
                # Free text field (for text_box type)
                question_text_label = pq_gui.addText(self.questions[question_id]["pq_question_text"])
                question_text_label.setFont(QtGui.QFont(*constants.PQ_FONT_BOLD))
                pq_gui.addField(question_key, label='', initial=existing_data.get(question_key, ''))

            # Add help text if available
            help_text_str = self.questions[question_id].get("pq_question_help", '')
            if help_text_str:
                help_text = pq_gui.addText(help_text_str)
                help_text.setFont(QtGui.QFont(*constants.PQ_FONT_ITALIC, italic=True))

            # Additional options
            if option_labels:
                for option_label, option_key in option_labels:
                    if option_type == 'checkbox':
                        pq_gui.addField(option_key, label=option_label, initial=False)
                    else:
                        pq_gui.addField(option_key, label=option_label)

        pq_gui.addText('')
        pq_gui.addText('')
        pq_gui.addField(key='confirm_answer', label=self.instructions['pq_confirm_answers'], initial=False)

        # Hide default text
        pq_gui.layout.itemAtPosition(0, 0).widget().hide()

        # Set font for all fields
        num_rows = pq_gui.layout.rowCount()
        num_cols = pq_gui.layout.columnCount()

        for row in range(2, num_rows):
            for col in range(num_cols):
                item = pq_gui.layout.itemAtPosition(row, col)
                if item and not item.widget().font().family() == constants.PQ_FONT_ITALIC[0]:
                    item.widget().setFont(QtGui.QFont(*constants.PQ_FONT))

        # Set fixed widths
        FIXED_INPUT_WIDTH = 300
        for row in range(pq_gui.layout.rowCount()):
            input_item = pq_gui.layout.itemAtPosition(row, 1)
            if input_item is None:
                continue
            input_widget = input_item.widget()
            if input_widget:
                input_widget.setFixedWidth(FIXED_INPUT_WIDTH)

        available_label_width = DIALOG_W - FIXED_INPUT_WIDTH - 100

        for row in range(pq_gui.layout.rowCount()):
            label_item = pq_gui.layout.itemAtPosition(row, 0)
            if label_item is None:
                continue
            label_widget = label_item.widget()
            if isinstance(label_widget, QtWidgets.QLabel):
                label_widget.setWordWrap(True)
                label_widget.setMaximumWidth(available_label_width)

        pq_gui.layout.setColumnStretch(0, 1)
        pq_gui.layout.setColumnStretch(1, 0)

        # Handle dynamic visibility of "kita" specification fields
        # Find the input widgets and set up visibility based on dropdown selection
        kita_field_widgets = {}
        for question_key, kita_key in kita_questions.items():
            # Find the kita specification field widgets (label and input)
            for row in range(pq_gui.layout.rowCount()):
                label_item = pq_gui.layout.itemAtPosition(row, 0)
                input_item = pq_gui.layout.itemAtPosition(row, 1)

                if label_item and input_item:
                    label_widget = label_item.widget()
                    input_widget = input_item.widget()

                    # Check if this is the kita specification field by looking at the label text
                    if isinstance(label_widget, QtWidgets.QLabel):
                        if label_widget.text() == "Prašome patikslinti:":
                            # Store the widgets for this kita field
                            kita_field_widgets[kita_key] = {
                                'label': label_widget,
                                'input': input_widget,
                                'row': row
                            }

                            # Find the corresponding question dropdown
                            # Look backwards from current row to find the question dropdown
                            question_dropdown = None
                            for prev_row in range(row - 1, -1, -1):
                                prev_input_item = pq_gui.layout.itemAtPosition(prev_row, 1)
                                if prev_input_item:
                                    prev_widget = prev_input_item.widget()
                                    # Check if it's a ComboBox (dropdown)
                                    if isinstance(prev_widget, QtWidgets.QComboBox):
                                        question_dropdown = prev_widget
                                        break

                            if question_dropdown:
                                # Set initial visibility based on current selection
                                current_value = existing_data.get(question_key, '')
                                is_kita_selected = current_value.lower() == 'kita'
                                label_widget.setVisible(is_kita_selected)
                                input_widget.setVisible(is_kita_selected)

                                # Create a callback to show/hide the field when dropdown changes
                                def make_kita_callback(dropdown, lbl, inp):
                                    def on_change(index):
                                        selected_text = dropdown.currentText()
                                        should_show = selected_text.lower() == 'kita'
                                        lbl.setVisible(should_show)
                                        inp.setVisible(should_show)
                                    return on_change

                                question_dropdown.currentIndexChanged.connect(
                                    make_kita_callback(question_dropdown, label_widget, input_widget)
                                )

        # Show dialog
        ok_data = pq_gui.show()
        answers_confirmed = pq_gui.data['confirm_answer']

        pq_data.update(ok_data)

        if pq_gui.OK:
            # Validation
            if not optional:
                for key, value in pq_data.items():
                    if key != 'confirm_answer' and not key.endswith('_kita_specify') and value == '':
                        gui.warnDlg(
                            prompt=self.instructions['pq_answer_all'],
                            title=self.instructions['pq_error_title']
                        )
                        self._show_questions(
                            self.instructions['pq_answer_all'] + ' ' + instructions,
                            questions,
                            button=button,
                            existing_data=pq_data,
                            keys=keys,
                            option_labels=option_labels,
                            option_type=option_type,
                            confirmed=answers_confirmed,
                            recalled=True,
                            optional=optional
                        )
                        return

                # Validate "kita" fields - if "kita" is selected, specification must be filled
                for question_key, kita_key in kita_questions.items():
                    if pq_data.get(question_key, '').lower() == 'kita':
                        if not pq_data.get(kita_key, '').strip():
                            gui.warnDlg(
                                prompt="Prašome patikslinti savo atsakymą kai pasirenkate 'kita'.",
                                title=self.instructions['pq_error_title']
                            )
                            self._show_questions(
                                instructions,
                                questions,
                                button=button,
                                existing_data=pq_data,
                                keys=keys,
                                option_labels=option_labels,
                                option_type=option_type,
                                confirmed=answers_confirmed,
                                recalled=True,
                                optional=optional
                            )
                            return

            if not answers_confirmed:
                gui.warnDlg(
                    prompt=self.instructions['pq_confirmation'],
                    title=self.instructions['pq_error_title']
                )
                self._show_questions(
                    self.instructions['pq_answer_all'] + ' ' + instructions,
                    questions,
                    button=button,
                    existing_data=pq_data,
                    keys=keys,
                    option_labels=option_labels,
                    option_type=option_type,
                    confirmed=answers_confirmed,
                    recalled=True,
                    optional=optional
                )
                return

            # Clean up: remove kita_specify fields if kita was not selected
            for question_key, kita_key in kita_questions.items():
                if pq_data.get(question_key, '').lower() != 'kita':
                    # Remove the kita_specify field from the data if kita wasn't selected
                    pq_data.pop(kita_key, None)

            # Update the dictionary
            self.pq_data.update(pq_data)
            self._save_data()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description='Run the EyeSign participant questionnaire.')
    parser.add_argument(
        '--participant_id',
        type=int,
        default=1,
        help='The ID of the participant. Default is 1.',
    )

    args = parser.parse_args()
    participant_id = args.participant_id

    participant_id_str = str(participant_id)

    # participant id should always be 3 digits long
    while len(participant_id_str) < 3:
        participant_id_str = "0" + participant_id_str

    # create res folder
    os.makedirs('test_eyesign_pq', exist_ok=True)

    pq = EyeSignParticipantQuestionnaire(participant_id, 'test_eyesign_pq')
    pq.run_questionnaire()
