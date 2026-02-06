# Maze Video Dataset - Setup Summary

## What Was Created

A complete maze video dataset structure compatible with the DiffSynth-Studio training pipeline, modeled after the COCO video dataset format.

### Directory Structure

```
data/maze_video_dataset/
├── README.md                          # Comprehensive documentation
├── SETUP_INSTRUCTIONS.md              # Step-by-step setup guide
├── SUMMARY.md                         # This file
├── dataset_infos.json                 # Dataset metadata for HuggingFace
├── generate_metadata.py               # Main conversion script
├── generate_metadata_sample.py        # Test script for small samples
│
├── Training Scripts:
├── train_maze.sh                      # Train on all sizes (LoRA)
├── train_maze_full.sh                 # Full parameter training
├── train_maze_3x3.sh                  # Train only on 3x3 mazes
├── train_maze_5x5.sh                  # Train only on 5x5 mazes
├── train_maze_curriculum.sh           # Curriculum learning strategy
│
├── Metadata Files (Generated):
├── metadata.csv                       # All 61,921 mazes
├── metadata_3x3.csv                   # 1,921 mazes
├── metadata_5x5.csv                   # 20,000 mazes
├── metadata_7x7.csv                   # 20,000 mazes
├── metadata_9x9.csv                   # 20,000 mazes
├── metadata_test.csv                  # Test split (~6,192 mazes)
├── metadata_full.csv                  # Extended metadata with source paths
│
└── Image Directories (Generated):
    ├── 3x3/                           # Symlinks/copies to maze images
    ├── 5x5/
    ├── 7x7/
    └── 9x9/
```

## Dataset Format

### CSV Columns

| Column | Description | Example |
|--------|-------------|---------|
| `prompt` | Full maze-solving prompt from DeepMind paper | "Create a 2D animation..." |
| `reference_image` | Path to unsolved maze | `3x3/maze_000001_reference.png` |
| `ground_truth_image` | Path to solved maze | `3x3/maze_000001_goal.png` |
| `maze_size` | Size of maze | `3x3` |
| `video_path` | Optional solution video | `/blob_1/.../solution.mp4` or empty |

### Prompt Template

Based on DeepMind's research on video generators as zero-shot learners:

- Describes maze animation requirements
- Specifies smooth circle movement along white paths
- Ensures no crossing of black walls
- Static camera, top-down view
- No glitches or artifacts

## Source Dataset

**Location**: `/blob_1/muaz/datasets/maze_dataset`

**Structure**: 
```
size_3/gen_dfs/maze_XXXXXX/
  ├── reference.png    # Starting state
  ├── goal.png         # Solved state
  ├── metadata.json    # Maze properties
  ├── solution.mp4     # Optional video
  └── frames/          # Optional intermediate frames
```

**Statistics**:
- 3x3: 1,921 mazes
- 5x5: 20,000 mazes
- 7x7: 20,000 mazes
- 9x9: 20,000 mazes
- **Total**: 61,921 mazes

## Training Strategies

### 1. Quick Start (3x3 only)

For rapid prototyping and testing:

```bash
bash train_maze_3x3.sh
```

**When to use**: Initial experimentation, testing pipeline

### 2. Size-Specific Training

Train on specific maze complexity:

```bash
bash train_maze_3x3.sh  # Easy mazes
bash train_maze_5x5.sh  # Medium mazes
```

**When to use**: Analyzing size-specific performance

### 3. All Sizes at Once

Train on the entire dataset:

```bash
bash train_maze.sh
```

**When to use**: When you have sufficient compute and want generalization

### 4. Curriculum Learning (Recommended)

Progressive training from easy to hard:

```bash
bash train_maze_curriculum.sh
```

**When to use**: Best results, systematic difficulty progression

**Strategy**:
1. Train on 3x3 (5 epochs) - Learn basics
2. Fine-tune on 5x5 (3 epochs) - Add complexity
3. Train on all sizes (10 epochs) - Full generalization

### 5. Full Parameter Training

For maximum model capacity:

```bash
bash train_maze_full.sh
```

**When to use**: When LoRA is insufficient, need maximum adaptation

## Model Parameters

### Default Settings

- **Image size**: 256x256 (maze resolution)
- **Frames**: 49 (for video generation)
- **Learning rate**: 1e-4 (LoRA), 1e-5 (full)
- **LoRA rank**: 32
- **Epochs**: 5-10 depending on strategy

### Customization

Edit training scripts to adjust:
- `--height`, `--width`: Change resolution
- `--num_frames`: Number of video frames
- `--learning_rate`: Training speed
- `--lora_rank`: Model capacity (higher = more powerful, more memory)
- `--dataset_repeat`: Repeat dataset per epoch

## Quick Start Guide

### Step 1: Generate Dataset

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
python generate_metadata.py --symlink
```

**Time**: ~5-10 minutes for 61,921 mazes

### Step 2: Verify Setup

```bash
# Check metadata files were created
ls -lh metadata*.csv

# Check sample images
ls 3x3/ | head
ls 5x5/ | head

# View first few rows
head -n 3 metadata_3x3.csv
```

### Step 3: Start Training

```bash
# Option A: Quick test on 3x3
bash train_maze_3x3.sh

# Option B: Full curriculum learning
bash train_maze_curriculum.sh
```

### Step 4: Monitor Training

- Check output logs
- Use TensorBoard if configured
- Run validation script to test outputs

### Step 5: Validation

After training, validate on test set:

```bash
python examples/wanvideo/model_training/validate_ground_truth.py \
  ./models/train/Wan2.2-TI2V-5B_maze_lora/epoch-9.safetensors \
  data/maze_video_dataset/metadata_test.csv \
  ./validation_outputs/maze \
  10
```

## Comparison with COCO Dataset

| Aspect | COCO Dataset | Maze Dataset |
|--------|--------------|--------------|
| **Domain** | Natural images | Maze solving |
| **Task** | Scene transformation | Path animation |
| **Resolution** | 480x832 | 256x256 |
| **Prompt** | Short description | Detailed constraints |
| **Splits** | Few sizes | 4 size categories |
| **Count** | ~1,300 | ~61,921 |
| **Curriculum** | No | Yes (by size) |

## Files and Scripts Reference

### Python Scripts

1. **generate_metadata.py**: Main conversion script
   - Scans source dataset
   - Generates metadata CSV files
   - Creates symlinks/copies images
   - Splits train/test sets

2. **generate_metadata_sample.py**: Test script
   - Processes only 10 mazes per size
   - Quick validation before full run
   - Useful for debugging

### Shell Scripts

1. **train_maze.sh**: Standard LoRA training on all sizes
2. **train_maze_full.sh**: Full parameter training
3. **train_maze_3x3.sh**: Size-specific training (3x3)
4. **train_maze_5x5.sh**: Size-specific training (5x5)
5. **train_maze_curriculum.sh**: Progressive difficulty training

### Documentation

1. **README.md**: Comprehensive guide (similar to COCO README)
2. **SETUP_INSTRUCTIONS.md**: Step-by-step setup details
3. **SUMMARY.md**: This overview document

## Next Steps

1. **Complete data generation**: Wait for `generate_metadata.py` to finish
2. **Verify dataset**: Check metadata.csv and sample images
3. **Choose training strategy**: Start with 3x3 or use curriculum learning
4. **Monitor training**: Watch for convergence and quality
5. **Evaluate results**: Use validation script on test set
6. **Iterate**: Adjust hyperparameters based on results

## Troubleshooting

See SETUP_INSTRUCTIONS.md for common issues and solutions.

## Key Differences from COCO

1. **Multiple difficulty levels**: 4 maze sizes for curriculum learning
2. **Structured prompt**: Detailed constraints from research paper
3. **Larger dataset**: 60k+ samples vs ~1k
4. **Symlink support**: Efficient storage for large dataset
5. **Size-specific training**: Dedicated scripts for each size

## Credits

- **Dataset format**: Inspired by COCO video dataset structure
- **Prompt template**: From DeepMind research paper on video generators
- **Source data**: Custom maze generation with DFS algorithm
- **Framework**: DiffSynth-Studio Wan video model training pipeline
