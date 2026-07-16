# 2026-07-02 Project Conversation Progress Log

## Purpose

This folder records what was done during each project conversation so the project history can be reviewed later for reports, papers, resumes, and implementation planning.

## Conversation Summary

### 1. Project Positioning

We analyzed the current FPGA digit OCR project and identified its current status:

- The project already has a rule-based visual OCR pipeline for seven-segment digits.
- The core method is scanline feature extraction plus LUT classification.
- The existing project has both Python verification and RTL implementation.
- The project is currently closer to an interpretable lightweight vision algorithm than a deep-learning OCR system.

Main conclusion:

- Current foundation is solid for FPGA and interpretable vision.
- To reach paper-level and AI-project value, the project needs dataset expansion, robustness evaluation, automatic feature optimization, ML/CNN baselines, quantization, and FPGA deployment comparison.

### 2. Completed Requirement Analysis

We listed what had already been completed:

- Synthetic seven-segment digit image generation.
- Grayscale and binarization pipeline.
- Scanline transition feature extraction.
- Five-dimensional feature vector with side-bias disambiguation.
- LUT-based 0-9 digit classifier.
- RTL top pipeline.
- Basic testbenches and Vivado project structure.

We also listed missing parts:

- Realistic or augmented dataset.
- Automatic scanline/feature optimization.
- Traditional ML and Tiny CNN baselines.
- Quantization and FPGA-friendly model deployment.
- ROI detection.
- Camera or board-level full system integration.
- Paper-level metrics and experiments.

### 3. Long-Term Planning

We planned the ultimate project direction:

```text
complex/real digit images
-> visual preprocessing
-> automatic feature optimization
-> traditional ML / Tiny CNN comparison
-> quantization and compression
-> FPGA deployment
-> paper-level evaluation
```

Recommended final topic:

```text
Lightweight FPGA-oriented digit OCR with interpretable visual features and hardware-software co-design
```

### 4. Visual Algorithm Stage Started

We added visual-algorithm tooling:

- `python_tools/augment_digits.py`
  - Generates deterministic augmented PGM images.
  - Includes shift, contrast change, salt-and-pepper noise, and center occlusion.

- `python_tools/threshold_test.py`
  - Evaluates recognition accuracy across binarization thresholds.

- `python_tools/scanline_optimize.py`
  - Searches better upper/lower horizontal scanlines and middle vertical scanline.

Generated output:

- `data/augmented_images`
- `data/threshold_eval.csv`
- `data/scanline_search.csv`

Key result:

- Fixed scanline LUT reached 76% accuracy on the augmented set.
- Best searched scanline candidate:

```text
upper_y = 55
lower_y = 165
middle_x = 70
```

### 5. Batch Evaluation and Error Analysis

We added:

- `python_tools/evaluate_scanline.py`

It can generate:

- prediction details
- summary by digit
- summary by variant
- confusion matrix
- error sample table

Results:

| Method | Accuracy | Invalid |
|---|---:|---:|
| Default scanline LUT | 76.00% | 23 |
| Optimized scanline LUT | 81.00% | 19 |

Main finding:

- Shift, contrast change, and center occlusion were mostly manageable.
- Salt-and-pepper noise caused many invalid features because isolated noisy pixels increased transition counts.

### 6. Denoising Visual Algorithm Added

We added a 3x3 binary majority filter option to:

- `python_tools/evaluate_scanline.py`

Command used:

```powershell
python python_tools\evaluate_scanline.py --upper-y 55 --lower-y 165 --middle-x 70 --denoise --output-prefix data\scanline_eval_optimized_denoise
```

Result:

| Method | Accuracy | Invalid |
|---|---:|---:|
| Optimized scanline LUT + 3x3 majority filter | 100.00% | 0 |

This showed that simple FPGA-friendly denoising can greatly improve robustness on the current augmented dataset.

### 7. RTL Denoising Stage

We moved the 3x3 majority filter idea into RTL:

- Added `rtl/majority3x3.v`
- Added `tb/tb_majority3x3.v`
- Updated `rtl/top.v`
- Updated `tb/tb_top.v`
- Updated `project_1/project_1.xpr`

Updated top pipeline:

```text
grayscale -> binarize -> majority3x3 -> scanline_feature -> digit_lut
```

The scanline parameters in `top.v` were changed to:

```text
upper_y = 55
lower_y = 165
middle_x = 70
```

Important note:

- The command-line environment did not provide `iverilog`, `xvlog`, or `xsim`.
- RTL simulation still needs to be run inside Vivado.

### 8. Documentation Added

We added or updated:

- `docs/实验记录/第3阶段_视觉算法鲁棒性评估.md`
- `docs/conversation_logs/2026-07-02_progress_log.md`

## Recommended Next Step

The next practical step is Vivado verification:

1. Add or confirm the following files in Vivado:
   - `rtl/majority3x3.v`
   - `tb/tb_majority3x3.v`
   - updated `rtl/top.v`
   - updated `tb/tb_top.v`

2. Run `tb_majority3x3` simulation.

3. Run `tb_top` simulation.

4. Synthesize `top`.

5. Record FPGA resource comparison before and after adding `majority3x3`:
   - LUT
   - FF
   - BRAM
   - DSP
   - Fmax

## Next Conversation Logging Rule

For future project work, create a new markdown file under:

```text
docs/conversation_logs
```

The filename should include the date and a short topic name.
