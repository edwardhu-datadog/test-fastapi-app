import os

from dotenv import load_dotenv

load_dotenv(override=False)

from opentelemetry import metrics, trace
from opentelemetry.exporter.otlp.proto.http.metric_exporter import OTLPMetricExporter
from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter
from opentelemetry.sdk.metrics import MeterProvider
from opentelemetry.sdk.metrics._internal.instrument import (
    Counter,
    Histogram,
    ObservableCounter,
    ObservableGauge,
    ObservableUpDownCounter,
    UpDownCounter,
)
from opentelemetry.sdk.metrics.export import AggregationTemporality, PeriodicExportingMetricReader
from opentelemetry.sdk.resources import Resource
from opentelemetry.sdk.trace import TracerProvider
from opentelemetry.sdk.trace.export import BatchSpanProcessor

_initialized = False


def setup_telemetry():
    global _initialized
    if _initialized:
        return
    _initialized = True

    resource = Resource.create({
        "service.name": os.environ.get("OTEL_SERVICE_NAME", "test-fastapi-app"),
    })

    dd_api_key = os.environ.get("DD_API_KEY")
    dd_otlp_source = os.environ.get("DD_OTLP_SOURCE")

    if dd_api_key and dd_otlp_source:
        span_exporter = OTLPSpanExporter(
            endpoint="https://otlp.us3.datadoghq.com/v1/traces",
            headers={
                "dd-api-key": dd_api_key,
                "dd-otlp-source": dd_otlp_source,
            },
        )
        tracer_provider = TracerProvider(resource=resource)
        tracer_provider.add_span_processor(BatchSpanProcessor(span_exporter))
        trace.set_tracer_provider(tracer_provider)

    if dd_api_key:
        delta_temporality = {
            Counter: AggregationTemporality.DELTA,
            Histogram: AggregationTemporality.DELTA,
            ObservableCounter: AggregationTemporality.DELTA,
            ObservableGauge: AggregationTemporality.DELTA,
            ObservableUpDownCounter: AggregationTemporality.DELTA,
            UpDownCounter: AggregationTemporality.DELTA,
        }
        metric_exporter = OTLPMetricExporter(
            endpoint="https://otlp.us3.datadoghq.com/v1/metrics",
            headers={
                "dd-api-key": dd_api_key,
                "dd-otel-metric-config": '{"resource_attributes_as_tags": true}',
            },
            preferred_temporality=delta_temporality,
        )
        metric_reader = PeriodicExportingMetricReader(metric_exporter)
        meter_provider = MeterProvider(resource=resource, metric_readers=[metric_reader])
        metrics.set_meter_provider(meter_provider)
