# Maze Video Dataset with Ground Truth

## Dataset Structure

This dataset format allows fine-tuning the Wan video model to generate maze-solving animations from start to goal states.

### Files Required

```
data/maze_video_dataset/
├── metadata.csv
├── metadata_3x3.csv
├── metadata_5x5.csv
├── metadata_7x7.csv
├── metadata_9x9.csv
├── metadata_test.csv
├── 3x3/
│   ├── maze_000001_reference.png
│   ├── maze_000001_goal.png
│   └── ...
├── 5x5/
│   └── ...
├── 7x7/
│   └── ...
└── 9x9/
    └── ...
```

### metadata.csv Format

```csv
prompt,reference_image,ground_truth_image,maze_size,video_path
"Create a 2D animation...",3x3/maze_000001_reference.png,3x3/maze_000001_goal.png,3x3,/path/to/solution.mp4
```

**Columns:**
- `prompt`: Text description of the desired maze-solving animation (from DeepMind research paper)
- `reference_image`: Starting frame showing unsolved maze with circle at start
- `ground_truth_image`: Target ending frame showing solved maze with circle at goal
- `maze_size`: Size of the maze (e.g., "3x3", "5x5", "7x7", "9x9")
- `video_path`: Optional path to solution video (empty string if not available)

## Prompt Template

The prompt is based on DeepMind's research paper exploring if video generators are zero-shot learners:

```
Create a 2D animation based on the provided image of a maze.

The circle slides smoothly along the white path and stops perfectly on the star.
The path drawn from the circle to the star never slides into or crosses the black areas of the maze.
The camera is a static, top-down view showing the entire maze.

Maze:
- Maze paths are white.
- Maze walls are black.
- The starting point is a circle which can be either red or green.
- The goal is a star which can be either red or green.
- The circle slides smoothly along the white path.
- The circle never slides into or crosses the black areas of the maze.
- The circle stops perfectly on the star.

Scene:
- No change in scene composition.
- No change in the layout of the maze.
- The circle travels along the white path at a constant speed.

Camera:
- Static camera.
- No zoom.
- No pan.
- No glitches, noise, or visual artifacts.
```

## How It Works

### Training Objective
- **Input**: Reference image (unsolved maze) + prompt
- **Model learns**: Generate animation from start position to goal position
- **Loss**: Calculated on matching the ground truth goal frame
- **Benefit**: Precise control over maze-solving animations

### Key Features
- Multiple maze sizes (3x3, 5x5, 7x7, 9x9) for curriculum learning
- Reference image shows the starting state (circle at start position)
- Goal image shows the target state (circle at goal position)
- Optional video files available for video-based training

## Dataset Generation

To generate the metadata CSV from your raw maze dataset:

```bash
cd data/maze_video_dataset
python generate_metadata.py \
  --dataset_path /blob_1/muaz/datasets/maze_dataset \
  --output_path /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset \
  --sizes size_3 size_5 size_7 size_9
```

**Options:**
- `--symlink`: Create symlinks instead of copying files (saves disk space)
- `--no-copy`: Only generate metadata CSV without copying/linking files
- `--sizes`: Specify which size folders to process

## Usage

### 1. Generate Metadata (if not already done)

```bash
cd data/maze_video_dataset
python generate_metadata.py
```

This will:
- Scan the source maze dataset
- Generate metadata CSV files for all sizes
- Copy/symlink images to the dataset directory
- Create train/test splits

### 2. Train the Model

```bash
bash data/maze_video_dataset/train_maze.sh
```

### 3. Adjust Training Parameters

Edit the training script to customize:
- `--height`, `--width`: Image dimensions (default: 256x256 for mazes)
- `--num_frames`: Number of frames to generate (default: 49)
- `--learning_rate`: Training learning rate
- `--lora_rank`: LoRA rank (higher = more capacity, more memory)
- `--dataset_repeat`: How many times to repeat the dataset per epoch

### 4. Size-Specific Training

Train on specific maze sizes:

```bash
# Train only on 3x3 mazes
bash data/maze_video_dataset/train_maze_3x3.sh

# Train only on 5x5 mazes
bash data/maze_video_dataset/train_maze_5x5.sh
```

## Dataset Statistics

The maze dataset contains:
- **3x3 mazes**: Small, simple mazes for initial training
- **5x5 mazes**: Medium complexity mazes
- **7x7 mazes**: More complex mazes
- **9x9 mazes**: Challenging, complex mazes

Each maze includes:
- `reference.png`: Initial unsolved state
- `goal.png`: Final solved state
- `metadata.json`: Maze properties (size, path length, shapes, etc.)
- `solution.mp4`: Optional video showing the complete solution
- `frames/`: Optional intermediate frames during solving

## Training Strategy

### Curriculum Learning
1. Start with 3x3 mazes (easiest)
2. Fine-tune on 5x5 mazes
3. Progressively train on 7x7 and 9x9 mazes

### Progressive Training
```bash
# Stage 1: Learn basic maze solving (3x3)
python examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_metadata_path data/maze_video_dataset/metadata_3x3.csv \
  --num_epochs 5

# Stage 2: Generalize to medium mazes (5x5)
python examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_metadata_path data/maze_video_dataset/metadata_5x5.csv \
  --num_epochs 3

# Stage 3: Handle complex mazes (all sizes)
python examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_metadata_path data/maze_video_dataset/metadata.csv \
  --num_epochs 10
```

## Example Use Cases

- **Maze solving**: Generate animations showing path from start to goal
- **Path planning visualization**: Demonstrate optimal paths
- **Educational content**: Create instructional videos for maze algorithms
- **Video game assets**: Generate procedural maze-solving animations
- **Robotics simulation**: Visualize navigation solutions

## Source Dataset

Original maze dataset location: `/blob_1/muaz/datasets/maze_dataset`

Structure:
```
maze_dataset/
├── size_3/gen_dfs/
│   ├── maze_000001/
│   │   ├── reference.png
│   │   ├── goal.png
│   │   ├── metadata.json
│   │   ├── solution.mp4 (optional)
│   │   └── frames/ (optional)
│   └── ...
├── size_5/gen_dfs/
├── size_7/gen_dfs/
└── size_9/gen_dfs/
```

## Notes

- All images are 256x256 pixels
- Mazes are generated using DFS (Depth-First Search) algorithm
- Starting position marked with circle (red or green)
- Goal position marked with star (red or green)
- White pixels represent valid paths
- Black pixels represent walls
