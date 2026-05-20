# OpenTelemetry Instrumentation

This app is instrumented with OpenTelemetry and sends **traces** and **metrics** directly to the Datadog OTLP intake.

> **Note:** Python OTel logs are not configured because OpenTelemetry SDK log export for Python is still in development. `OTEL_LOGS_EXPORTER=none` is set explicitly to suppress any default log exporter.

---

## Dependencies added (`requirements.txt`)

| Package | Purpose |
|---|---|
| `opentelemetry-distro` | OTel SDK distribution meta-package |
| `opentelemetry-sdk` | Core tracer/meter provider implementations |
| `opentelemetry-exporter-otlp` | OTLP HTTP/protobuf exporters |
| `opentelemetry-instrumentation-fastapi` | Auto-instrumentation for FastAPI routes |
| `python-dotenv` | Loads `.env` at startup without overwriting real env vars |

---

## Files changed

- **`requirements.txt`** – added OTel packages above
- **`telemetry.py`** (new) – idempotent bootstrap that sets up `TracerProvider` and `MeterProvider`
- **`main.py`** – calls `telemetry.setup_telemetry()` then `FastAPIInstrumentor.instrument_app(app)`

---

## How telemetry initializes

1. `main.py` imports `telemetry` and calls `setup_telemetry()` before `FastAPI()` is instantiated.
2. `telemetry.py` calls `load_dotenv(override=False)` so `.env` values do not overwrite real environment variables.
3. A `TracerProvider` with `BatchSpanProcessor` is registered **only** when both `DD_API_KEY` and `DD_OTLP_SOURCE` are present.
4. A `MeterProvider` with `PeriodicExportingMetricReader` and delta temporality is registered **only** when `DD_API_KEY` is present.
5. `FastAPIInstrumentor.instrument_app(app)` wires span creation into FastAPI's request lifecycle.
6. The `_initialized` guard in `telemetry.py` makes the setup idempotent—safe for uvicorn's auto-reloader.

---

## Configured telemetry signals

| Signal | Configured | Endpoint |
|---|---|---|
| Traces | Yes | `https://otlp.us3.datadoghq.com/v1/traces` |
| Metrics | Yes (delta temporality) | `https://otlp.us3.datadoghq.com/v1/metrics` |
| Logs | **No** – Python SDK support still in development | – |

---

## Required environment variables

Copy `.env.example` to `.env` and fill in the values below before running.

| Variable | Required | Description |
|---|---|---|
| `DD_API_KEY` | Yes | Datadog API key |
| `DD_OTLP_SOURCE` | Yes (traces) | OTLP source value provided by Datadog for your org |
| `OTEL_SERVICE_NAME` | Recommended | Service name shown in Datadog (default: `test-fastapi-app`) |
| `OTEL_RESOURCE_ATTRIBUTES` | Recommended | e.g. `deployment.environment.name=production,service.version=1.0.0` |
| `OTEL_LOGS_EXPORTER` | Set to `none` | Disables the default OTLP logs exporter |

---

## Run locally (unchanged command)

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # fill in DD_API_KEY and DD_OTLP_SOURCE
uvicorn main:app --host 127.0.0.1 --port 8000
```

The existing `uvicorn main:app` command is unchanged. Telemetry is initialized when `main.py` is imported.

---

## Validate locally

Start the server and send a request:

```bash
uvicorn main:app --host 127.0.0.1 --port 8000 &
curl http://127.0.0.1:8000/
```

With valid `DD_API_KEY` and `DD_OTLP_SOURCE`, traces appear in **Datadog APM → Traces** and metrics appear in **Datadog Metrics Explorer** under the `test-fastapi-app` service within a few minutes.
