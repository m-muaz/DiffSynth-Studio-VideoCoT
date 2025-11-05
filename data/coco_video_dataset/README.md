# COCO Video Dataset with Ground Truth

## Dataset Structure

This dataset format allows fine-tuning the Wan video model to generate videos that match specific ground truth target frames.

### Files Required

```
data/coco_video_dataset/
├── metadata.csv
├── reference1.jpg          # Starting frame
├── ground_truth1.jpg       # Target ending frame
└── ...
```

### metadata.csv Format

```csv
prompt,reference_image,ground_truth_image
"from sunset to night, a small town, light, house, river",reference1.jpg,ground_truth1.jpg
```

**Columns:**
- `prompt`: Text description of the desired transformation
- `reference_image`: Starting frame (input to the model)
- `ground_truth_image`: Target ending frame (what the model should generate)

## How It Works

### Current Training (Original)
- Input: Full video
- Model learns: Generate all frames from first frame + prompt
- Loss: Calculated on entire video sequence

### New Training (Ground Truth)
- Input: Reference image + prompt
- Model learns: Generate transition from reference to ground truth image
- Loss: Calculated on matching the ground truth target frame
- Benefit: More precise control over the final output

## Usage

1. **Prepare your data:**
   ```bash
   # Place images in data/coco_video_dataset/
   # Update metadata.csv with your image pairs and prompts
   ```

2. **Run training:**
   ```bash
   bash examples/wanvideo/model_training/train_coco_ground_truth.sh
   ```

3. **Adjust parameters in the script:**
   - `--height`, `--width`: Image dimensions
   - `--learning_rate`: Training learning rate
   - `--lora_rank`: LoRA rank (higher = more capacity, more memory)
   - `--dataset_repeat`: How many times to repeat the dataset per epoch

## Example Use Cases

- **Style transfer**: Reference = original image, Ground truth = styled version
- **Time progression**: Reference = day scene, Ground truth = night scene
- **Object transformation**: Reference = object A, Ground truth = object B
- **Quality enhancement**: Reference = low quality, Ground truth = high quality
