#!/usr/bin/env python3
"""실사화 프롬프트 테스트 — 사진 1장 생성."""
import io, os
from dotenv import load_dotenv
from google import genai
from google.genai import types
from PIL import Image

load_dotenv()
client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

# 강화된 실사 프롬프트
photo_hint = "organized developer workspace with structured folder icons on a dark monitor screen, modern keyboard and mouse on a clean wooden desk, soft ambient lighting"

prompt = (
    f"Photorealistic photograph, indistinguishable from a real DSLR photo: {photo_hint}. "
    "Shot on Canon EOS R5 with 85mm f/1.4 lens, natural lighting, "
    "shallow depth of field, subtle film grain. Ultra realistic, NOT AI-generated looking. "
    "NO text, NO letters, NO words, NO numbers, NO watermarks. "
    "8K resolution, RAW photo quality."
)

print("프롬프트 전송 중...")
resp = client.models.generate_content(
    model="gemini-3-pro-image-preview",
    contents=prompt,
    config=types.GenerateContentConfig(response_modalities=["IMAGE"]),
)

for part in resp.candidates[0].content.parts:
    if part.inline_data:
        img = Image.open(io.BytesIO(part.inline_data.data)).convert("RGB")
        out_path = os.path.join("output", "test_photo_realistic.png")
        img.save(out_path)
        print(f"저장 완료: {out_path} ({img.size[0]}x{img.size[1]})")
        break
else:
    print("이미지 생성 실패")
