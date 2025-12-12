import uvicorn
from src.config.settings import settings
from src.api.routes import app

if __name__ == "__main__":
    settings.validate()
    uvicorn.run(app, host="0.0.0.0", port=8000)