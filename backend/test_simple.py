"""
Simple test to verify backend setup
"""
from fastapi import FastAPI

app = FastAPI()

@app.get("/")
def read_root():
    return {"message": "PTT System Backend is running!"}

@app.get("/health")
def health_check():
    return {"status": "healthy", "service": "PTT System Backend"}

if __name__ == "__main__":
    import uvicorn
    print("Starting simple PTT backend...")
    uvicorn.run(app, host="127.0.0.1", port=8000)
