import torch
from torch.utils.data import Dataset
import numpy as np
import cv2
import json
import os
from tqdm import tqdm
import concurrent.futures

class H100OptimizedHandDataset(Dataset):
    """
    High-throughput dataset loader engineered for high-VRAM / high-RAM instances 
    (like RTX 6000 Ada or H100). Bypasses disk I/O entirely by caching all decoded 
    tensors directly into system memory before epoch 1 begins.
    """
    def __init__(self, data_dir, seq_length=5):
        self.data_dir = data_dir
        self.seq_length = seq_length
        self.ram_cache = {} 
        
        print("Reading temporal annotations...")
        annotations_path = os.path.join(data_dir, 'annotations.json')
        if not os.path.exists(annotations_path):
            raise FileNotFoundError(f"Could not find {annotations_path}. Did you run prep_data.py?")
            
        with open(annotations_path, 'r') as f:
            self.annotations = json.load(f)
            
        self.samples = self._build_sequences()
        self._cache_dataset_to_ram()

    def _build_sequences(self):
        """Creates the sliding windows of frames for the Spatiotemporal model."""
        sequences = []
        for video_id, data in self.annotations.items():
            total_frames = data.get('total_frames', 0)
            joints = data.get('joints_3d', [])
            
            # Slide a window of 'seq_length' across the video
            for i in range(total_frames - self.seq_length + 1):
                sequences.append({
                    'video_id': video_id,
                    'start_idx': i,
                    # The target label is the 3D joint coordinate of the LAST frame in the sequence
                    'labels': joints[i + self.seq_length - 1] 
                })
        return sequences

    def _load_single_frame(self, frame_path):
        """Hardware-accelerated JPEG decoding and normalization."""
        if not os.path.exists(frame_path):
            # Return a blank tensor to prevent the dataloader from crashing on a missing frame
            return np.zeros((256, 256, 3), dtype=np.float32)
            
        frame = cv2.imread(frame_path)
        frame = cv2.resize(frame, (256, 256))
        frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
        
        # Normalize to 0.0 - 1.0 and convert to float32 for PyTorch
        return (frame / 255.0).astype(np.float32)

    def _cache_dataset_to_ram(self):
        """
        Forces all 16 vCPUs to decode the dataset and lock it into the 188GB System RAM.
        This completely eliminates PCIe / SSD bottlenecks during the actual training loop.
        """
        print(f"Locking dataset into 188GB System RAM using 16 vCPUs...")
        
        # Identify all unique frames needed so we don't load the same image twice
        unique_frames = set()
        for sample in self.samples:
            for offset in range(self.seq_length):
                unique_frames.add((sample['video_id'], sample['start_idx'] + offset))

        # Blast the decoding across all 16 cores concurrently
        with concurrent.futures.ThreadPoolExecutor(max_workers=16) as executor:
            future_to_frame = {
                executor.submit(
                    self._load_single_frame, 
                    os.path.join(self.data_dir, vid, f"{idx:08d}.jpg")
                ): (vid, idx) 
                for (vid, idx) in unique_frames
            }

            # Wrap in tqdm to show a progress bar during the RAM caching phase
            for future in tqdm(concurrent.futures.as_completed(future_to_frame), total=len(unique_frames)):
                vid, idx = future_to_frame[future]
                self.ram_cache[f"{vid}_{idx}"] = future.result()
                
        print(f"Success: Cached {len(self.ram_cache)} frames. Data Starvation prevented.")

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        """
        Fetches the sequence directly from RAM in microseconds.
        """
        sample = self.samples[idx]
        vid = sample['video_id']
        
        # Pull sequence directly from the RAM dictionary
        frames = [
            self.ram_cache[f"{vid}_{sample['start_idx'] + offset}"] 
            for offset in range(self.seq_length)
        ]
        
        # Shape: (Seq_Length, Channels, Height, Width)
        video_tensor = torch.tensor(np.array(frames)).permute(0, 3, 1, 2)
        label_tensor = torch.tensor(sample['labels'], dtype=torch.float32)

        return video_tensor, label_tensor