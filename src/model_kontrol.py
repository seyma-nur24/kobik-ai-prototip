import platform
import torch
import transformers

print("PYTHON VE MODEL ORTAMI KONTROLÜ")
print("--------------------------------")

print("İşlemci mimarisi:", platform.machine())
print("İşletim sistemi:", platform.platform())
print("PyTorch sürümü:", torch.__version__)
print("Transformers sürümü:", transformers.__version__)

print("CUDA kullanılabilir mi?:", torch.cuda.is_available())

if hasattr(torch.backends, "mps"):
    print("MPS kullanılabilir mi?:", torch.backends.mps.is_available())
else:
    print("MPS desteklenmiyor.")

print("Kullanılacak cihaz: CPU")
print("\nKONTROL TAMAMLANDI.")