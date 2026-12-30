import time
from huggingface_hub import snapshot_download

t0 = time.time()
p = snapshot_download(
    "stable-diffusion-v1-5/stable-diffusion-v1-5",
    allow_patterns=[
        "model_index.json", "scheduler/*", "tokenizer/*",
        "text_encoder/config.json", "text_encoder/model.fp16.safetensors",
        "unet/config.json", "unet/diffusion_pytorch_model.fp16.safetensors",
        "vae/config.json", "vae/diffusion_pytorch_model.fp16.safetensors",
        "feature_extractor/*",
    ],
)
print("sd15 done in", round(time.time() - t0, 1), "s ->", p, flush=True)
t0 = time.time()
q = snapshot_download("latent-consistency/lcm-lora-sdv1-5", allow_patterns=["pytorch_lora_weights.safetensors", "config.json"])
print("lcm-lora done in", round(time.time() - t0, 1), "s ->", q, flush=True)
