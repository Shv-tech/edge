import torch
import torch.nn as nn

class KCSA_HandTracker(nn.Module):
    def __init__(self, input_dim=256*256*3, hidden_dim=512, num_joints=21):
        super(KCSA_HandTracker, self).__init__()
        
        # 1. Spatial Feature Extractor (CNN backbone, e.g., MobileNetV3 for speed)
        self.backbone = nn.Sequential(
            nn.Conv2d(3, 32, kernel_size=3, stride=2, padding=1),
            nn.ReLU(),
            nn.MaxPool2d(2),
            # Simplified for illustration; use a real lightweight CNN here
            nn.Flatten(),
            nn.Linear(32 * 64 * 64, hidden_dim) 
        )
        
        # 2. Temporal Attention (Transformer Encoder)
        # Processes the last N frames to understand momentum
        encoder_layer = nn.TransformerEncoderLayer(d_model=hidden_dim, nhead=8, batch_first=True)
        self.temporal_transformer = nn.TransformerEncoder(encoder_layer, num_layers=2)
        
        # 3. 3D Joint Regressor
        # Outputs (X, Y, Z) for 21 joints
        self.regressor = nn.Linear(hidden_dim, num_joints * 3)

    def forward(self, x):
        # x shape: (Batch, Seq_Length, C, H, W)
        batch_size, seq_len, c, h, w = x.shape
        
        # Extract features per frame
        x = x.view(batch_size * seq_len, c, h, w)
        features = self.backbone(x)
        
        # Reshape for transformer: (Batch, Seq_Length, Hidden_Dim)
        features = features.view(batch_size, seq_len, -1)
        
        # Apply Temporal Attention
        attended_features = self.temporal_transformer(features)
        
        # Regress joints from the most recent frame's features
        latest_frame_features = attended_features[:, -1, :]
        joints_3d = self.regressor(latest_frame_features)
        
        return joints_3d.view(batch_size, 21, 3)