from io import BytesIO
import time

from fastapi import FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from PIL import Image

from src.inference.inference import load_model, predict

app = FastAPI(
    title="Identity Document Intelligence API",
    description="LayoutLMv3 + EasyOCR Inference API",
    version="1.0.0",
)

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Change this in production
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

CHECKPOINT_DIR = "checkpoints/layoutlmv3-funsd"

print("Loading LayoutLMv3 model...")
model, processor, device = load_model(CHECKPOINT_DIR)
print("Model loaded successfully!")


@app.get("/")
def root():
    return {
        "message": "Identity Document Intelligence API",
        "status": "running",
    }


@app.get("/health")
def health():
    return {
        "status": "healthy",
        "device": str(device),
    }


@app.post("/api/predict")
async def predict_document(file: UploadFile = File(...)):
    try:
        image = Image.open(BytesIO(await file.read())).convert("RGB")

        start_time = time.perf_counter()

        result = predict(
            model=model,
            processor=processor,
            device=device,
            image=image,
        )

        processing_time = round(time.perf_counter() - start_time, 3)

        # Ensure result is a dictionary
        if not isinstance(result, dict):
            result = {"result": result}

        # Add processing time
        result["processing_time"] = processing_time

        return result

    except Exception as e:
        raise HTTPException(
            status_code=500,
            detail=str(e),
        )