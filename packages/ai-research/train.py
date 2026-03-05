import torch
import torch.optim as optim
import torch.nn.functional as F
from torch.utils.data import DataLoader
from model.kcsa import KCSA_HandTracker
from dataset.loader import H100OptimizedHandDataset
import os

def train_rtx6000_optimized(epochs=50):
    device = torch.device("cuda")
    model = KCSA_HandTracker().to(device)
    # fused=True offloads Adam math directly to the GPU hardware
    optimizer = optim.AdamW(model.parameters(), lr=3e-4, fused=True) 
    
    print("Initializing 188GB RAM Cache...")
    dataset = H100OptimizedHandDataset(data_dir="dataset/")
    
    # --- RTX 6000 ADA TUNING ---
    dataloader = DataLoader(
        dataset,
        batch_size=2048,          # Doubled to consume the 96GB VRAM
        shuffle=True,
        num_workers=16,           # Locked to your exactly 16 RunPod vCPUs
        pin_memory=True,          # Direct Memory Access (DMA) to GPU
        prefetch_factor=4,        # CPUs prepare 4 batches in advance
        persistent_workers=True
    )
    
    print(f"Initiating BF16 Mixed Precision Training on {torch.cuda.get_device_name(0)}")
    
    for epoch in range(epochs):
        model.train()
        total_loss = 0
        
        for video_sequence, true_joints in dataloader:
            video_sequence = video_sequence.to(device, non_blocking=True)
            true_joints = true_joints.to(device, non_blocking=True)
            
            optimizer.zero_grad(set_to_none=True)
            
            # The Ada generation excels at BF16 matrix math
            with torch.autocast(device_type='cuda', dtype=torch.bfloat16):
                predicted_joints = model(video_sequence)
                loss = F.mse_loss(predicted_joints, true_joints)
            
            loss.backward()
            optimizer.step()
            total_loss += loss.item()
            
        print(f"Epoch {epoch} | Avg Loss: {total_loss/len(dataloader):.4f}")

    os.makedirs("weights", exist_ok=True)
    torch.save(model.state_dict(), "weights/kcsa_final.pth")
    print("Training Complete bluberr. Weights saved, lesgouuuu.")

if __name__ == "__main__":
    train_rtx6000_optimized()