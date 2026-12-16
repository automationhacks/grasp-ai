from copilot import CopilotClient

# Sdk can configure open telemetry and propogate W3C Trace Context between the sdk and runtime.
client = CopilotClient(
    mode="coding-agent",
    observability={
        "telemetry": {
            # Configures to output telemetry to a local file
            # can alternatively also be configured to write
            # to an endpoint
            "file_path": "./traces.jsonl",
            "exporter_type": "file",
        }
    },
)
