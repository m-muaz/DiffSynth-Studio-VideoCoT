# Maze Video Dataset Setup Instructions

## Dataset Statistics

- **Total Mazes**: 61,921
  - 3x3 mazes: 1,921
  - 5x5 mazes: 20,000
  - 7x7 mazes: 20,000
  - 9x9 mazes: 20,000

## Setup Options

### Option 1: Full Dataset with Symlinks (Recommended)

This creates symlinks to the original files, saving disk space (~15 GB saved).

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
python generate_metadata.py --symlink
```

**Pros**: Saves disk space, fast
**Cons**: Requires access to original dataset location

### Option 2: Full Dataset with File Copies

This copies all images to the dataset directory.

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
python generate_metadata.py
```

**Pros**: Standalone dataset, no dependency on original location
**Cons**: Uses ~15 GB additional disk space, slower

### Option 3: Metadata Only (No Files)

Generate only the metadata CSV without copying/linking files. Useful if you want to use absolute paths.

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
python generate_metadata.py --no-copy
```

**Pros**: Very fast, minimal disk usage
**Cons**: Training scripts need to handle absolute paths

### Option 4: Subset of Sizes

Process only specific maze sizes:

```bash
# Only 3x3 and 5x5 mazes
python generate_metadata.py --sizes size_3 size_5 --symlink
```

## Running the Conversion

The full conversion will take approximately 5-10 minutes for 61,921 mazes.

### Background Job (Recommended)

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
nohup python generate_metadata.py --symlink > conversion.log 2>&1 &

# Monitor progress
tail -f conversion.log
```

### Foreground Job

```bash
cd /home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset
python generate_metadata.py --symlink 2>&1 | tee conversion.log
```

## Output Files

After running the conversion, you will have:

```
data/maze_video_dataset/
├── metadata.csv              # All mazes (61,921 rows)
├── metadata_3x3.csv         # Only 3x3 mazes (1,921 rows)
├── metadata_5x5.csv         # Only 5x5 mazes (20,000 rows)
├── metadata_7x7.csv         # Only 7x7 mazes (20,000 rows)
├── metadata_9x9.csv         # Only 9x9 mazes (20,000 rows)
├── metadata_test.csv        # Test split (~6,192 rows, 10%)
├── metadata_full.csv        # Full metadata with source paths
├── 3x3/                     # Maze images (symlinks or copies)
├── 5x5/
├── 7x7/
└── 9x9/
```

## Verification

Check the conversion was successful:

```bash
# Count rows in metadata files
wc -l metadata*.csv

# Verify symlinks/files were created
ls -lh 3x3/ | head
ls -lh 5x5/ | head
ls -lh 7x7/ | head
ls -lh 9x9/ | head

# Check a sample row
head -n 2 metadata.csv
```

## Training

Once the dataset is set up, you can start training:

```bash
# Train on all sizes
bash train_maze.sh

# Train on specific size
bash train_maze_3x3.sh

# Curriculum learning (recommended)
bash train_maze_curriculum.sh
```

## Troubleshooting

### Issue: Script is too slow

**Solution**: The script processes mazes serially. For very large datasets, you can:
1. Use `--no-copy` to skip file operations
2. Process sizes separately in parallel:
   ```bash
   python generate_metadata.py --sizes size_3 --symlink &
   python generate_metadata.py --sizes size_5 --symlink &
   python generate_metadata.py --sizes size_7 --symlink &
   python generate_metadata.py --sizes size_9 --symlink &
   wait
   ```

### Issue: Out of disk space

**Solution**: Use `--symlink` instead of copying files, or use `--no-copy`

### Issue: Original dataset moved/unavailable

**Solution**: If you used symlinks and the original dataset moved:
1. Update symlinks: `find . -type l -xtype l -delete` (remove broken links)
2. Re-run with correct path or use file copies

## Next Steps

1. **Verify dataset**: Check sample images and metadata
2. **Start with 3x3**: Train on smallest mazes first
3. **Monitor training**: Use tensorboard or validation scripts
4. **Progressive training**: Use curriculum learning for best results

See README.md for detailed training instructions.
