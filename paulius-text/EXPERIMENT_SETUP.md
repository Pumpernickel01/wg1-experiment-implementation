# EyeSign Experiment Setup Guide

## Overview
This system manages randomized experiments with HUMAN and MACHINE-generated text stimuli, ensuring:
- **4 texts per experiment**: 2 HUMAN + 2 MACHINE
- **No duplicate content**: If HUMAN Arg_PISACowsMilk is shown, MACHINE Arg_PISACowsMilk won't be
- **Random order**: Texts appear in random order while maintaining 2:2 balance

## Generated Files

### 1. Image Files

#### Instruction Screens
Location: `paulius-text/generated_images/instruction_screens/`
- 16 instruction screen images
- Includes welcome, instruction, and final screens
- Special handling for text-heavy screens (smaller font)

#### HUMAN Stimuli
Location: `paulius-text/generated_images/HUMAN_stimuli/`
```
HUMAN_stimuli/
├── Ins_HumanRights/ (8 pages)
├── Arg_PISACowsMilk/ (13 pages)
├── Arg_PISARapaNui/ (13 pages)
└── PopSci_Caveman/ (8 pages)
```

#### MACHINE Stimuli
Location: `paulius-text/generated_images/MACHINE_stimuli/`
```
MACHINE_stimuli/
├── Ins_HumanRights/ (8 pages)
├── Arg_PISACowsMilk/ (13 pages)
├── Arg_PISARapaNui/ (13 pages)
└── PopSci_Caveman/ (8 pages)
```

### 2. CSV Files

#### Instruction CSV (Updated)
File: `experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/multipleye_participant_instructions_lt_with_img_paths.csv`
- Contains all instruction screens with correct paths
- Points to `../../paulius-text/generated_images/instruction_screens/`

#### HUMAN Stimuli CSV
File: `experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/HUMAN_stimuli_lt_with_img_paths.csv`
- Contains 4 HUMAN-generated text stimuli
- All paths point to HUMAN images

#### MACHINE Stimuli CSV
File: `experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/MACHINE_stimuli_lt_with_img_paths.csv`
- Contains 4 MACHINE-generated text stimuli
- All paths point to MACHINE images

#### Experiment Order CSV
File: `experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/experiment_stimuli_order.csv`
- Randomized order of 4 texts (2 HUMAN, 2 MACHINE)
- No duplicate content across sources
- Example:
  ```csv
  order,stimulus_name,source,csv_file,stimulus_id
  1,PopSci_Caveman,HUMAN,../.../ HUMAN_stimuli_lt_with_img_paths.csv,6
  2,Arg_PISACowsMilk,MACHINE,../.../ MACHINE_stimuli_lt_with_img_paths.csv,4
  3,Ins_HumanRights,MACHINE,../.../ MACHINE_stimuli_lt_with_img_paths.csv,2
  4,Arg_PISARapaNui,HUMAN,../.../ HUMAN_stimuli_lt_with_img_paths.csv,5
  ```

## How to Use

### Initial Setup (Run Once)

1. **Generate all images:**
   ```bash
   cd paulius-text

   # Generate instruction images
   python generate_all_instruction_images.py

   # Generate stimuli images
   python generate_eyesign_stimuli_images.py
   ```

2. **Create experiment CSVs:**
   ```bash
   cd paulius-text
   python create_experiment_csvs.py
   ```

   This will:
   - Update instruction paths
   - Create HUMAN_stimuli_lt_with_img_paths.csv
   - Create MACHINE_stimuli_lt_with_img_paths.csv
   - Generate experiment_stimuli_order.csv (randomized)

### For Each New Experiment Run (IMPORTANT!)

**Run this BEFORE EACH PARTICIPANT** to generate a new randomized order:
```bash
cd paulius-text
python create_experiment_csvs.py
```

This creates a fresh `experiment_stimuli_order.csv` with:
- **Completely random order** (HUMAN/MACHINE positions are randomized)
- Always 2 HUMAN + 2 MACHINE texts
- All 4 texts are different (no content duplicates)

**Example random orders:**
- Run 1: HUMAN, HUMAN, MACHINE, MACHINE
- Run 2: HUMAN, MACHINE, HUMAN, MACHINE
- Run 3: MACHINE, MACHINE, HUMAN, HUMAN
- Run 4: MACHINE, HUMAN, MACHINE, HUMAN
- etc. (many possible arrangements)

### In Your Experiment Software

Your experiment code should:

1. **Read the experiment order:**
   ```python
   import csv

   with open('experiment_stimuli_order.csv') as f:
       reader = csv.DictReader(f)
       experiment_order = list(reader)
   ```

2. **For each stimulus in order:**
   ```python
   for stimulus in experiment_order:
       # Get the appropriate CSV file
       csv_file = stimulus['csv_file']
       stimulus_id = stimulus['stimulus_id']
       stimulus_name = stimulus['stimulus_name']
       source = stimulus['source']  # 'HUMAN' or 'MACHINE'

       # Load the stimulus from the appropriate CSV
       with open(csv_file) as f:
           reader = csv.DictReader(f)
           for row in reader:
               if row['stimulus_id'] == stimulus_id:
                   # This row contains all pages for this stimulus
                   # Access pages: row['page_1_img_path'], etc.
                   break

       # Display the stimulus pages...
   ```

## Available Texts

| Text Name | Type | Pages | IDs (CSV→Generated) |
|-----------|------|-------|---------------------|
| Ins_HumanRights | Instructional | 8 | 2→2 |
| Arg_PISACowsMilk | Argumentative | 13 | 10→4 |
| Arg_PISARapaNui | Argumentative | 13 | 11→5 |
| PopSci_Caveman | Popular Science | 8 | 12→6 |

## Experiment Logic

### Selection Algorithm (Fully Randomized)
1. Select all 4 available texts (all are unique)
2. Randomly assign 2 texts as HUMAN and 2 texts as MACHINE
3. Shuffle the entire list to randomize presentation order
4. Result: 4 unique texts, 2 HUMAN + 2 MACHINE, in completely random order ✓

**Key Points:**
- All 4 texts are always different (no content duplication)
- HUMAN/MACHINE assignment is random for each text
- Presentation order is random
- Always balanced: exactly 2 HUMAN and 2 MACHINE

### Example Valid Orders (from actual runs)
- ✓ HUMAN(Ins_HumanRights), HUMAN(Arg_PISACowsMilk), MACHINE(PopSci_Caveman), MACHINE(Arg_PISARapaNui)
- ✓ HUMAN(Arg_PISACowsMilk), MACHINE(Arg_PISARapaNui), HUMAN(PopSci_Caveman), MACHINE(Ins_HumanRights)
- ✓ HUMAN(Arg_PISARapaNui), MACHINE(Arg_PISACowsMilk), MACHINE(PopSci_Caveman), HUMAN(Ins_HumanRights)
- ✓ Any arrangement of 4 unique texts with 2 HUMAN and 2 MACHINE

### Example Invalid Orders
- ✗ HUMAN(Arg_PISACowsMilk), HUMAN(Arg_PISACowsMilk), MACHINE(B), MACHINE(C) - duplicate content
- ✗ HUMAN(Arg_PISACowsMilk), MACHINE(Arg_PISACowsMilk), HUMAN(B), MACHINE(C) - same content different source
- ✗ HUMAN(A), HUMAN(B), HUMAN(C), MACHINE(D) - wrong balance (3 HUMAN, 1 MACHINE)

## Image Specifications

### Standard Stimuli
- Size: 1366 x 1042 px
- Font: JetBrainsMono 24px
- Line spacing: 99px (24 + 75)
- Background: RGB(231, 230, 230)

### Text-Heavy Instructions
Screens: `instruction_screen_1`, `instruction_screen_2`, `instruction_screen_3`
- Font: JetBrainsMono 20px (smaller)
- Line spacing: 70px (20 + 50)

## Troubleshooting

### Generate New Random Order
```bash
cd paulius-text
python create_experiment_csvs.py
```

### Regenerate Images
```bash
cd paulius-text
python generate_all_instruction_images.py
python generate_eyesign_stimuli_images.py
```

### Verify File Structure
```bash
# Check images exist
ls paulius-text/generated_images/HUMAN_stimuli/
ls paulius-text/generated_images/MACHINE_stimuli/
ls paulius-text/generated_images/instruction_screens/

# Check CSVs exist
ls experiment_implementation/data/stimuli_MultiplEYE_LT_LT_Kaunas_1_2025/*.csv
```

## Notes

- **Practice stimulus** (Lit_NorthWind, ID 7) is included in both CSV files but not in randomized experiment order
- Each experiment run should generate a fresh `experiment_stimuli_order.csv` for true randomization
- Image paths are relative from the `experiment_implementation/data` folder
- The system maintains 2:2 balance automatically - no manual checks needed
