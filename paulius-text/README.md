# EyeSign Image Generation Scripts

This folder contains scripts for generating all images needed for the EyeSign experiment.

## Scripts

### 1. `generate_all_instruction_images.py`
**Generates all instruction screen images in one run**

#### Usage
```bash
cd paulius-text
python generate_all_instruction_images.py
```

#### What it does
- Generates instruction screens from Excel file
- Generates welcome and final screens (if templates available)
- Automatically adjusts font/spacing for text-heavy screens
- Outputs all images to `generated_images/instruction_screens/`

#### Output
- **16 instruction images** organized in one folder

#### Image Specifications

**Standard Instruction Screens:**
- Font: 24px JetBrainsMono-Regular
- Line spacing: 99px (24px + 75px)
- Size: 1366 x 1042 pixels

**Text-Heavy Screens** (instruction_screen_1, instruction_screen_2, instruction_screen_3):
- Font: 20px (smaller for better fit)
- Line spacing: 70px (20px + 50px)
- Automatically applied to fit more text

**Welcome/Final Screens:**
- Font: 36px main, 28px subtitle
- Requires template files in `welcome_final_og/`

---

### 2. `generate_eyesign_stimuli_images.py`
**Generates stimuli images from HUMAN and MACHINE Excel files**

#### Usage
```bash
cd paulius-text
python generate_eyesign_stimuli_images.py
```

#### What it does
- Reads HUMAN_EyeSign_stimuli_experiment_lt.xlsx
- Reads MACHINE_EyeSign_stimuli_experiment_lt.xlsx
- Generates images for each page of text
- Organizes images by source (HUMAN/MACHINE) and stimulus name

#### Output
- **84 total images** (42 HUMAN + 42 MACHINE)
- Organized structure:
  ```
  generated_images/
  ├── HUMAN_stimuli/
  │   ├── Ins_HumanRights/ (8 images)
  │   ├── Arg_PISACowsMilk/ (13 images)
  │   ├── Arg_PISARapaNui/ (13 images)
  │   └── PopSci_Caveman/ (8 images)
  └── MACHINE_stimuli/
      ├── Ins_HumanRights/ (8 images)
      ├── Arg_PISACowsMilk/ (13 images)
      ├── Arg_PISARapaNui/ (13 images)
      └── PopSci_Caveman/ (8 images)
  ```

#### Image Specifications
- Font: 24px JetBrainsMono-Regular
- Line spacing: 99px (24px + 75px)
- Size: 1366 x 1042 pixels
- Background: RGB(231, 230, 230)
- Text color: Black RGB(0, 0, 0)
- Margins: L=95px, R=77px, T=93px, B=122px
- Fixation dot in bottom right corner

---

## Common Features

Both scripts include:
- **UTF-8 encoding** for Lithuanian text
- **Bold text support** using `**text**` syntax
- **Automatic text wrapping** to fit within margins
- **Paragraph preservation**
- **Fixation dots** in bottom right corner
- **Detailed console output** showing progress

## Folder Structure

```
paulius-text/
├── excel/
│   ├── HUMAN_EyeSign_stimuli_experiment_lt.xlsx
│   ├── MACHINE_EyeSign_stimuli_experiment_lt.xlsx
│   └── eyesign_participant_instructions_lt.xlsx
├── fonts/
│   ├── JetBrainsMono-Regular.ttf
│   └── JetBrainsMono-Bold.ttf
├── welcome_final_og/
│   ├── welcome_screen_lt.png (template)
│   └── final_screen_lt.png (template)
├── generated_images/
│   ├── instruction_screens/ (16 images)
│   ├── HUMAN_stimuli/ (42 images in subfolders)
│   └── MACHINE_stimuli/ (42 images in subfolders)
└── scripts (this folder)
```

## Requirements

- Python 3.x
- PIL (Pillow)
- openpyxl

Install dependencies:
```bash
pip install Pillow openpyxl
```

## Notes

- **Consistent spacing**: Line spacing (99px) matches across instruction and stimuli images
- **Smart font sizing**: Text-heavy instruction screens automatically use smaller font
- **Organized output**: Images organized in logical folder structures
- **Error handling**: Gracefully handles missing templates or files
