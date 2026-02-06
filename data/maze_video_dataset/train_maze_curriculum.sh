#!/bin/bash
# Curriculum learning: Progressive training on increasing maze sizes

echo "=========================================="
echo "Stage 1: Training on 3x3 mazes (Easy)"
echo "=========================================="
accelerate launch examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_base_path data/maze_video_dataset \
  --dataset_metadata_path data/maze_video_dataset/metadata_3x3.csv \
  --height 256 \
  --width 256 \
  --num_frames 49 \
  --dataset_repeat 2 \
  --model_id_with_origin_paths "Wan-AI/Wan2.2-TI2V-5B:diffusion_pytorch_model*.safetensors,Wan-AI/Wan2.2-TI2V-5B:models_t5_umt5-xxl-enc-bf16.pth,Wan-AI/Wan2.2-TI2V-5B:Wan2.2_VAE.pth" \
  --learning_rate 1e-4 \
  --num_epochs 5 \
  --remove_prefix_in_ckpt "pipe.dit." \
  --output_path "./models/train/Wan2.2-TI2V-5B_maze_curriculum" \
  --lora_base_model "dit" \
  --lora_target_modules "q,k,v,o,ffn.0,ffn.2" \
  --lora_rank 32

echo "=========================================="
echo "Stage 2: Fine-tuning on 5x5 mazes (Medium)"
echo "=========================================="
accelerate launch examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_base_path data/maze_video_dataset \
  --dataset_metadata_path data/maze_video_dataset/metadata_5x5.csv \
  --height 256 \
  --width 256 \
  --num_frames 49 \
  --dataset_repeat 2 \
  --model_id_with_origin_paths "Wan-AI/Wan2.2-TI2V-5B:diffusion_pytorch_model*.safetensors,Wan-AI/Wan2.2-TI2V-5B:models_t5_umt5-xxl-enc-bf16.pth,Wan-AI/Wan2.2-TI2V-5B:Wan2.2_VAE.pth" \
  --learning_rate 5e-5 \
  --num_epochs 3 \
  --remove_prefix_in_ckpt "pipe.dit." \
  --output_path "./models/train/Wan2.2-TI2V-5B_maze_curriculum" \
  --lora_base_model "dit" \
  --lora_target_modules "q,k,v,o,ffn.0,ffn.2" \
  --lora_rank 32 \
  --resume_from_checkpoint "./models/train/Wan2.2-TI2V-5B_maze_curriculum/epoch-4.safetensors"

echo "=========================================="
echo "Stage 3: Training on all sizes (Hard)"
echo "=========================================="
accelerate launch examples/wanvideo/model_training/train_with_ground_truth.py \
  --dataset_base_path data/maze_video_dataset \
  --dataset_metadata_path data/maze_video_dataset/metadata.csv \
  --height 256 \
  --width 256 \
  --num_frames 49 \
  --dataset_repeat 1 \
  --model_id_with_origin_paths "Wan-AI/Wan2.2-TI2V-5B:diffusion_pytorch_model*.safetensors,Wan-AI/Wan2.2-TI2V-5B:models_t5_umt5-xxl-enc-bf16.pth,Wan-AI/Wan2.2-TI2V-5B:Wan2.2_VAE.pth" \
  --learning_rate 5e-5 \
  --num_epochs 10 \
  --remove_prefix_in_ckpt "pipe.dit." \
  --output_path "./models/train/Wan2.2-TI2V-5B_maze_curriculum" \
  --lora_base_model "dit" \
  --lora_target_modules "q,k,v,o,ffn.0,ffn.2" \
  --lora_rank 32 \
  --resume_from_checkpoint "./models/train/Wan2.2-TI2V-5B_maze_curriculum/epoch-2.safetensors"

echo "=========================================="
echo "Final Validation"
echo "=========================================="
python examples/wanvideo/model_training/validate_ground_truth.py \
  ./models/train/Wan2.2-TI2V-5B_maze_curriculum/epoch-9.safetensors \
  data/maze_video_dataset/metadata_test.csv \
  ./validation_outputs/maze_curriculum \
  20

echo "Curriculum training complete!"
