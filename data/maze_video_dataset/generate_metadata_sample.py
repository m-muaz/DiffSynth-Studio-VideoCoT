#!/usr/bin/env python3
"""
Quick sample script to test metadata generation on a small subset.
This is useful for testing before running on the full 60k+ maze dataset.
"""

import sys
import os

# Add parent directory to path to import main script
sys.path.insert(0, os.path.dirname(__file__))

from generate_metadata import generate_metadata_csv
from pathlib import Path

# Test on first 10 mazes from each size
dataset_path = Path("/blob_1/muaz/datasets/maze_dataset")
output_path = Path("/home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset")

print("Testing metadata generation on sample (first 10 mazes per size)...")
print("This will NOT process the full dataset.")
print()

# Create a temporary test directory
test_output = output_path / "sample_test"
test_output.mkdir(exist_ok=True)

# Copy the generate script but limit to first 10 mazes
import csv
from generate_metadata import (
    get_maze_folders, generate_metadata_row, copy_files_to_dataset, BASE_PROMPT
)

size_folders = ["size_3", "size_5", "size_7", "size_9"]
all_rows = []

for size_folder in size_folders:
    print(f"\nProcessing {size_folder} (sample of 10)...")
    maze_folders = get_maze_folders(dataset_path, size_folder)
    
    # Only process first 10
    sample_folders = maze_folders[:10]
    print(f"Found {len(maze_folders)} total, processing {len(sample_folders)}")
    
    for maze_folder in sample_folders:
        row = generate_metadata_row(maze_folder, dataset_path, size_folder, test_output)
        if row:
            all_rows.append(row)
            print(f"  ✓ {row['maze_id']}")

print(f"\nTotal valid samples: {len(all_rows)}")

# Write sample metadata
sample_csv = test_output / "metadata_sample.csv"
print(f"\nWriting {sample_csv}...")
with open(sample_csv, 'w', newline='') as f:
    writer = csv.DictWriter(f, fieldnames=['prompt', 'reference_image', 'ground_truth_image', 'maze_size', 'video_path'])
    writer.writeheader()
    for row in all_rows:
        writer.writerow({
            'prompt': row['prompt'],
            'reference_image': row['reference_image'],
            'ground_truth_image': row['ground_truth_image'],
            'maze_size': row['maze_size'],
            'video_path': row['source_video'] if row['source_video'] else '',
        })

print("\n✓ Sample test complete!")
print(f"  Sample metadata: {sample_csv}")
print(f"  Total samples: {len(all_rows)}")
print("\nIf this looks good, run the full conversion with:")
print("  python generate_metadata.py --symlink")
