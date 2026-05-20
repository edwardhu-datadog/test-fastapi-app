import telemetry

telemetry.setup_telemetry()

from fastapi import FastAPI, Response
from opentelemetry.instrumentation.fastapi import FastAPIInstrumentor

app = FastAPI()
FastAPIInstrumentor.instrument_app(app)


@app.get("/")
def hello_world():
    return Response("Hello, World!\n", media_type="text/plain")
