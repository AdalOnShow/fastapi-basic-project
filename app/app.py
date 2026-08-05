from fastapi import FastAPI

app = FastAPI()


@app.get("/")
def read_root():
    return {"message": "python fastapi server is running!"}
