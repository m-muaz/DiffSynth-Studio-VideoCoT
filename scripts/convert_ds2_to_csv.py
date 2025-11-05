import json
import csv
import os

# Read JSON file
with open('/home/ec2-user/InstructDiffusion/saved_dataset_metadata/ds2_metadata.json', 'r') as f:
    data = json.load(f)

base_path = '/home/ec2-user/InstructDiffusion'

# Write to CSV
with open('/home/ec2-user/DiffSynth-Studio/data/coco_video_dataset/metadata.csv', 'w', newline='') as f:
    writer = csv.writer(f)
    writer.writerow(['prompt', 'reference_image', 'ground_truth_image'])
    
    for item in data:
        writer.writerow([
            item['prompt'],
            os.path.join(base_path, item['input_image_path']),
            os.path.join(base_path, item['ground_truth_path'])
        ])

print(f"Converted {len(data)} entries to metadata.csv")
