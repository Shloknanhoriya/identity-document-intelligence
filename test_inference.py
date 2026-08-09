from src.inference.inference import load_model, predict

checkpoint_dir = "checkpoints/layoutlmv3-funsd"

model, processor, device = load_model(checkpoint_dir)

image_path = "datasets/canadian_passport.png"

result = predict(
    model,
    processor,
    device,
    image_path
)

print(result)