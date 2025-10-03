from fastapi import FastAPI
from app.api import upload
from app.api import summary
app = FastAPI(title="AI Medical Vault")


from fastapi.middleware.cors import CORSMiddleware

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # or ["http://localhost:3000"] for React
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Register upload route
app.include_router(upload.router, prefix="/upload")
app.include_router(summary.router, prefix="/analyze")

@app.get("/")
def root():
    return {"message": "Welcome to the AI Medical Vault API"}
