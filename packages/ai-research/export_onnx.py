import torch
import onnx
from onnxruntime.quantization import quantize_dynamic, QuantType
from model.kcsa import KCSA_HandTracker

def export_and_quantize():
    model = KCSA_HandTracker()
    model.load_state_dict(torch.load("weights/kcsa_final.pth"))
    model.eval()

    # Create dummy input: Batch=1, Seq_Len=5, Channels=3, 256x256
    dummy_input = torch.randn(1, 5, 3, 256, 256)
    onnx_path = "weights/kcsa_model.onnx"
    quantized_path = "weights/kcsa_model_int8.onnx"

    print("Exporting to ONNX...")
    torch.onnx.export(
        model, 
        dummy_input, 
        onnx_path, 
        export_params=True,
        opset_version=14,
        do_constant_folding=True,
        input_names=['input_video'],
        output_names=['landmarks_3d'],
        dynamic_axes={'input_video': {0: 'batch_size'}, 'landmarks_3d': {0: 'batch_size'}}
    )

    print("Quantizing to INT8 for WebGPU Edge Execution...")
    # This compresses the model size by 4x and drastically speeds up browser inference
    quantize_dynamic(onnx_path, quantized_path, weight_type=QuantType.QUInt8)
    
    print(f"Success! Drop {quantized_path} into apps/web-engine/public/models/")

if __name__ == "__main__":
    export_and_quantize()