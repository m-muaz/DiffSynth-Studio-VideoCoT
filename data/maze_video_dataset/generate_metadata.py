#!/usr/bin/env python3
"""
Script to convert maze dataset structure to metadata CSV format compatible with DiffSynth-Studio training.
"""

import os
import json
import csv
from pathlib import Path
from typing import List, Dict, Tuple
import argparse


# Base prompt template from maze_prompt.md
BASE_PROMPT = """Create a 2D animation based on the provided image of a maze.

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
- No glitches, noise, or visual artifacts."""


def get_maze_folders(dataset_path: str, size_folder: str) -> List[Path]:
    """Get all maze folders from a size directory."""
    size_path = Path(dataset_path) / size_folder / "gen_dfs"
    if not size_path.exists():
        print(f"Warning: {size_path} does not exist")
        return []
    
    maze_folders = sorted([f for f in size_path.iterdir() if f.is_dir() and f.name.startswith("maze_")])
    return maze_folders


def check_maze_files(maze_folder: Path) -> Tuple[bool, bool, bool, bool]:
    """Check which files exist in a maze folder."""
    has_reference = (maze_folder / "reference.png").exists()
    has_goal = (maze_folder / "goal.png").exists()
    has_metadata = (maze_folder / "metadata.json").exists()
    has_video = (maze_folder / "solution.mp4").exists()
    
    return has_reference, has_goal, has_metadata, has_video


def get_maze_size_from_metadata(maze_folder: Path) -> str:
    """Extract maze size from metadata.json file."""
    metadata_path = maze_folder / "metadata.json"
    if metadata_path.exists():
        with open(metadata_path, 'r') as f:
            metadata = json.load(f)
            grid_n = metadata.get('grid_n', 'unknown')
            return f"{grid_n}x{grid_n}"
    return "unknown"


def generate_metadata_row(maze_folder: Path, dataset_base_path: Path, 
                         size_folder: str, output_base_path: Path) -> Dict:
    """Generate a single metadata row for a maze."""
    has_reference, has_goal, has_metadata, has_video = check_maze_files(maze_folder)
    
    if not (has_reference and has_goal):
        return None
    
    # Get maze size from metadata
    maze_size = get_maze_size_from_metadata(maze_folder)
    
    # Generate relative paths from the output directory
    maze_name = maze_folder.name
    size_name = size_folder.replace("size_", "")
    
    # Create relative paths (will be relative to data/maze_video_dataset/)
    reference_rel = f"{size_name}x{size_name}/{maze_name}_reference.png"
    goal_rel = f"{size_name}x{size_name}/{maze_name}_goal.png"
    
    # Absolute paths for source files
    reference_abs = str(maze_folder / "reference.png")
    goal_abs = str(maze_folder / "goal.png")
    metadata_abs = str(maze_folder / "metadata.json") if has_metadata else ""
    video_abs = str(maze_folder / "solution.mp4") if has_video else ""
    
    row = {
        'prompt': BASE_PROMPT.strip(),
        'reference_image': reference_rel,
        'ground_truth_image': goal_rel,
        'maze_size': maze_size,
        'maze_id': maze_name,
        'source_reference': reference_abs,
        'source_goal': goal_abs,
        'source_metadata': metadata_abs,
        'source_video': video_abs,
    }
    
    return row


def copy_files_to_dataset(rows: List[Dict], output_base_path: Path, symlink: bool = False):
    """Copy or symlink maze files to the dataset directory."""
    import shutil
    
    for row in rows:
        if row is None:
            continue
            
        # Create size directory
        ref_path = Path(row['reference_image'])
        size_dir = output_base_path / ref_path.parent
        size_dir.mkdir(parents=True, exist_ok=True)
        
        # Copy/link reference image
        src_ref = row['source_reference']
        dst_ref = output_base_path / row['reference_image']
        if not dst_ref.exists():
            if symlink:
                dst_ref.symlink_to(src_ref)
            else:
                shutil.copy2(src_ref, dst_ref)
        
        # Copy/link goal image
        src_goal = row['source_goal']
        dst_goal = output_base_path / row['ground_truth_image']
        if not dst_goal.exists():
            if symlink:
                dst_goal.symlink_to(src_goal)
            else:
                shutil.copy2(src_goal, dst_goal)
        
        print(f"Processed: {row['maze_id']} ({row['maze_size']})")


def generate_metadata_csv(dataset_path: str, output_path: str, 
                          size_folders: List[str] = None,
                          symlink: bool = False,
                          copy_files: bool = True):
    """Generate metadata CSV for the maze dataset."""
    dataset_path = Path(dataset_path)
    output_path = Path(output_path)
    
    if size_folders is None:
        size_folders = ["size_3", "size_5", "size_7", "size_9"]
    
    all_rows = []
    
    for size_folder in size_folders:
        print(f"\nProcessing {size_folder}...")
        maze_folders = get_maze_folders(dataset_path, size_folder)
        print(f"Found {len(maze_folders)} maze folders")
        
        for maze_folder in maze_folders:
            row = generate_metadata_row(maze_folder, dataset_path, size_folder, output_path)
            if row:
                all_rows.append(row)
    
    print(f"\nTotal valid mazes: {len(all_rows)}")
    
    # Copy/symlink files if requested
    if copy_files and all_rows:
        print("\nCopying/linking files to dataset directory...")
        copy_files_to_dataset(all_rows, output_path, symlink=symlink)
    
    # Write main metadata.csv (training columns only)
    metadata_file = output_path / "metadata.csv"
    print(f"\nWriting {metadata_file}...")
    with open(metadata_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=['prompt', 'reference_image', 'ground_truth_image', 'maze_size', 'video_path'])
        writer.writeheader()
        for row in all_rows:
            # Only write training-relevant columns
            writer.writerow({
                'prompt': row['prompt'],
                'reference_image': row['reference_image'],
                'ground_truth_image': row['ground_truth_image'],
                'maze_size': row['maze_size'],
                'video_path': row['source_video'] if row['source_video'] else '',
            })
    
    # Write full metadata with source paths
    full_metadata_file = output_path / "metadata_full.csv"
    print(f"Writing {full_metadata_file}...")
    with open(full_metadata_file, 'w', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=list(all_rows[0].keys()))
        writer.writeheader()
        writer.writerows(all_rows)
    
    # Generate size-specific metadata files
    for size_folder in size_folders:
        size_name = size_folder.replace("size_", "")
        size_rows = [r for r in all_rows if r['reference_image'].startswith(f"{size_name}x{size_name}/")]
        
        if size_rows:
            size_metadata_file = output_path / f"metadata_{size_name}x{size_name}.csv"
            print(f"Writing {size_metadata_file} ({len(size_rows)} mazes)...")
            with open(size_metadata_file, 'w', newline='') as f:
                writer = csv.DictWriter(f, fieldnames=['prompt', 'reference_image', 'ground_truth_image', 'maze_size', 'video_path'])
                writer.writeheader()
                for row in size_rows:
                    writer.writerow({
                        'prompt': row['prompt'],
                        'reference_image': row['reference_image'],
                        'ground_truth_image': row['ground_truth_image'],
                        'maze_size': row['maze_size'],
                        'video_path': row['source_video'] if row['source_video'] else '',
                    })
    
    # Generate test split (use 10% of data or first 100 samples, whichever is smaller)
    test_size = min(100, len(all_rows) // 10)
    if test_size > 0:
        test_rows = all_rows[:test_size]
        test_metadata_file = output_path / "metadata_test.csv"
        print(f"Writing {test_metadata_file} ({len(test_rows)} mazes)...")
        with open(test_metadata_file, 'w', newline='') as f:
            writer = csv.DictWriter(f, fieldnames=['prompt', 'reference_image', 'ground_truth_image', 'maze_size', 'video_path'])
            writer.writeheader()
            for row in test_rows:
                writer.writerow({
                    'prompt': row['prompt'],
                    'reference_image': row['reference_image'],
                    'ground_truth_image': row['ground_truth_image'],
                    'maze_size': row['maze_size'],
                    'video_path': row['source_video'] if row['source_video'] else '',
                })
    
    print("\n✓ Metadata generation complete!")
    print(f"  Total mazes: {len(all_rows)}")
    print(f"  Test split: {test_size}")
    for size_folder in size_folders:
        size_name = size_folder.replace("size_", "")
        count = len([r for r in all_rows if r['reference_image'].startswith(f"{size_name}x{size_name}/")])
        print(f"  {size_name}x{size_name}: {count} mazes")


def main():
    parser = argparse.ArgumentParser(description='Generate metadata CSV for maze dataset')
    parser.add_argument('--dataset_path', type=str, default='/blob_1/muaz/datasets/maze_dataset',
                       help='Path to source maze dataset')
    parser.add_argument('--output_path', type=str, 
                       default='/home/yifanyang/muaz/DiffSynth-Studio-VideoCoT/data/maze_video_dataset',
                       help='Path to output dataset directory')
    parser.add_argument('--sizes', type=str, nargs='+', default=['size_3', 'size_5', 'size_7', 'size_9'],
                       help='Size folders to process')
    parser.add_argument('--symlink', action='store_true',
                       help='Create symlinks instead of copying files (saves space)')
    parser.add_argument('--no-copy', action='store_true',
                       help='Do not copy/link files, only generate metadata CSV')
    
    args = parser.parse_args()
    
    generate_metadata_csv(
        dataset_path=args.dataset_path,
        output_path=args.output_path,
        size_folders=args.sizes,
        symlink=args.symlink,
        copy_files=not args.no_copy
    )


if __name__ == '__main__':
    main()
