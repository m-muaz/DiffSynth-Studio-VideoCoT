#!/bin/bash

# Full parameter training
accelerate launch examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_base_path data/coco_video_dataset \
  --dataset_metadata_path data/coco_video_dataset/metadata_1_3.csv \
  --height 480 \
  --width 832 \
  --num_frames 49 \
  --dataset_repeat 1 \
  --model_id_with_origin_paths "Wan-AI/Wan2.2-TI2V-5B:diffusion_pytorch_model*.safetensors,Wan-AI/Wan2.2-TI2V-5B:models_t5_umt5-xxl-enc-bf16.pth,Wan-AI/Wan2.2-TI2V-5B:Wan2.2_VAE.pth" \
  --learning_rate 1e-5 \
  --num_epochs 1 \
  --remove_prefix_in_ckpt "pipe.dit." \
  --output_path "./models/train/Wan2.2-TI2V-5B_full" \
  --trainable_models "dit"

# Validation after training (full model checkpoint)
python examples/wanvideo/model_training/validate_ground_truth_full.py \
  ./models/train/Wan2.2-TI2V-5B_full/epoch-0.safetensors \
  data/coco_video_dataset/metadata_test.csv \
  ./validation_outputs_full \
  5
