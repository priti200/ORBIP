import os
from app.config import settings

print("--- ENV CHECK ---")
print(f"Settings API Key: {settings.AI_API_KEY}")
print(f"Settings Base URL: {settings.AI_API_BASE_URL}")
print(f"Settings Model: {settings.AI_MODEL_NAME}")
print("-----------------")
