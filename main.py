from fastapi import FastAPI, Response


app = FastAPI()


@app.get("/")
def hello_world():
    return Response("Hello, World!\n", media_type="text/plain")
