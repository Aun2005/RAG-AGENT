from app.core.config import settings

print("Project:", settings.PROJECT_NAME)
print("Version:", settings.VERSION)
print("Model:", settings.MODEL_NAME)

if settings.GEMINI_API_KEY:
    print("Gemini API Key: Loaded successfully!")
else:
    print("Gemini API Key: Not found!")