import os
import urllib.request
import zipfile
import json
import shutil

def download_and_extract():
    url = "https://lmb.informatik.uni-freiburg.de/data/freihand/FreiHAND_pub_v2.zip"
    target_zip = "dataset/FreiHAND.zip"
    extract_dir = "dataset/raw_freihand"
    
    os.makedirs("dataset", exist_ok=True)
    
    if not os.path.exists(target_zip):
        print("📥 Downloading FreiHAND Dataset (4.3 GB) to RunPod Volume...")
        urllib.request.urlretrieve(url, target_zip)
        
        print("📦 Extracting dataset...")
        with zipfile.ZipFile(target_zip, 'r') as zip_ref:
            zip_ref.extractall(extract_dir)
        print("✅ Extraction complete.")

def map_coordinates_and_restructure():
    """
    Parses the raw 21x3 joint matrices and restructures the image folders
    so the H100 dataloader can read them as a sequential video stream.
    """
    raw_json_path = "dataset/raw_freihand/training_xyz.json"
    rgb_source_dir = "dataset/raw_freihand/training/rgb"
    
    # We will treat this chunk as our primary video sequence
    video_id = "freihand_seq_01"
    video_dir = os.path.join("dataset", video_id)
    os.makedirs(video_dir, exist_ok=True)

    print("🗺️ Parsing raw 3D joint matrices...")
    with open(raw_json_path, 'r') as f:
        # Load the 32,560 x 21 x 3 raw coordinate array
        raw_joints = json.load(f)

    # FreiHAND provides 4 versions of each image (1 real, 3 augmented backgrounds).
    # We will only use the first 32,560 real images for the baseline spatial tracking.
    total_real_frames = 32560
    
    print(f"📂 Moving {total_real_frames} frames into sequential video directory...")
    # Move images into the structure expected by our dataloader
    # From: dataset/raw_freihand/training/rgb/00000000.jpg
    # To:   dataset/freihand_seq_01/00000000.jpg
    for i in range(total_real_frames):
        filename = f"{i:08d}.jpg"
        src = os.path.join(rgb_source_dir, filename)
        dst = os.path.join(video_dir, filename)
        
        if os.path.exists(src) and not os.path.exists(dst):
            shutil.move(src, dst)

    print("⚙️ Structuring temporal annotations...")
    # Map to the format our sliding-window loader expects
    formatted_data = {
        video_id: {
            "total_frames": total_real_frames,
            # Slice the array to match the real frames and scale coordinates if necessary
            "joints_3d": raw_joints[:total_real_frames] 
        }
    }
    
    with open("dataset/annotations.json", "w") as f:
        json.dump(formatted_data, f)
        
    print("✅ Annotations locked and data pipeline is ready for the H100.")

if __name__ == "__main__":
    download_and_extract()
    map_coordinates_and_restructure()