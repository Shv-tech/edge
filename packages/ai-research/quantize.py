import onnx
from onnxruntime.quantization import quantize_static, CalibrationDataReader, QuantType
import numpy as np
import os

class HandDataCalibrator(CalibrationDataReader):
    def __init__(self, calibration_image_dir, batch_size=1, seq_length=5):
        super().__init__()
        self.enum_data = None
        self.batch_size = batch_size
        self.seq_length = seq_length
        self.image_dir = calibration_image_dir
        self.data_list = [os.path.join(calibration_image_dir, f) for f in os.listdir(calibration_image_dir) if f.endswith('.npy')]
        self.idx = 0

    def get_next(self):
        if self.idx >= len(self.data_list):
            return None
            
        # Load pre-processed calibration numpy arrays (Seq_Length, Channels, Height, Width)
        data = np.load(self.data_list[self.idx]).astype(np.float32)
        self.idx += 1
        
        # 'input_video' must match the input name defined in export_onnx.py
        return {'input_video': np.expand_dims(data, axis=0)} 

    def rewind(self):
        self.idx = 0

def run_static_quantization():
    input_model_path = "weights/kcsa_model.onnx"
    output_model_path = "weights/kcsa_model_static_int8.onnx"
    calibration_dir = "dataset/calibration_data/" # Directory containing sample .npy sequences
    
    print("Initializing Static INT8 Calibration...")
    calibrator = HandDataCalibrator(calibration_dir)
    
    quantize_static(
        model_input=input_model_path,
        model_output=output_model_path,
        calibration_data_reader=calibrator,
        quant_format=QuantType.QInt8,
        weight_type=QuantType.QInt8,
        optimize_model=True
    )
    
    print(f"Static quantization complete. High-performance model saved to: {output_model_path}")

if __name__ == "__main__":
    run_static_quantization()