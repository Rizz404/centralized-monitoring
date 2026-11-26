
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DATASOURCE = {
    "type": "prometheus",
    "uid": "centralized-prometheus",
}

SELECTOR = (
    'project=~"${project:regex}",'
    'environment=~"${environment:regex}",'
    'service="backend"'
)

HTTP = SELECTOR + ',uri!~"(/api/v1)?/actuator(/.*)?"'

GROUP = "environment, instance"
LEGEND = "{{environment}} / {{instance}}"


def metric(name, extra=""):
    return f"{name}{{{SELECTOR}{extra}}}"


def http_rate(name, extra=""):
    return (
        f"sum by ({GROUP}) "
        f"(rate({name}{{{HTTP}{extra}}}"
        "[$__rate_interval]))"
    )


def variable(name, label, query, all_values=False):
    result = {
        "name": name,
        "label": label,
        "type": "query",
        "datasource": DATASOURCE,
        "definition": query,
        "query": {
            "qryType": 1,
            "query": query,
            "refId": "StandardVariableQuery",
        },
        "refresh": 1,
        "sort": 1,
        "multi": all_values,
        "includeAll": all_values,
        "allowCustomValue": False,
        "options": [],
    }

    if all_values:
        result["allValue"] = ".*"
        result["current"] = {
            "text": "All",
            "value": "$__all",
        }

    return result


panels = []


def panel(title, query, unit, description, minimum=None):
    index = len(panels)

    defaults = {
        "unit": unit,
        "custom": {
            "drawStyle": "line",
            "lineWidth": 2,
            "fillOpacity": 10,
            "spanNulls": False,
        },
    }

    if minimum is not None:
        defaults["min"] = minimum

    panels.append({
        "id": index + 1,
        "title": title,
        "description": description,
        "type": "timeseries",
        "datasource": DATASOURCE,
        "gridPos": {
            "x": (index % 2) * 12,
            "y": (index // 2) * 8,
            "w": 12,
            "h": 8,
        },
        "fieldConfig": {
            "defaults": defaults,
            "overrides": [],
        },
        "options": {
            "legend": {
                "displayMode": "list",
                "placement": "bottom",
                "showLegend": True,
            },
            "tooltip": {
                "mode": "multi",
                "sort": "none",
            },
        },
        "targets": [{
            "refId": "A",
            "datasource": DATASOURCE,
            "expr": query,
            "legendFormat": LEGEND,
            "editorMode": "code",
            "range": True,
        }],
    })


request_rate = http_rate(
    "http_server_requests_seconds_count"
)

error_rate = http_rate(
    "http_server_requests_seconds_count",
    ',status=~"5.."',
)

latency_sum = http_rate(
    "http_server_requests_seconds_sum"
)

panel(
    "Scrape Status",
    metric("up"),
    "none",
    "1 = scrape successful, 0 = scrape failed.",
    0,
)

panel(
    "Process CPU Usage",
    metric("process_cpu_usage") + " * 100",
    "percent",
    "CPU utilization reported by the JVM.",
    0,
)

panel(
    "JVM Heap Usage",
    f"sum by ({GROUP}) ("
    + metric("jvm_memory_used_bytes", ',area="heap"')
    + ")",
    "bytes",
    "Total used JVM heap memory.",
    0,
)

panel(
    "Application Uptime",
    metric("process_uptime_seconds"),
    "s",
    "Time since the application process started.",
    0,
)

panel(
    "HTTP Request Rate",
    request_rate,
    "reqps",
    "Application requests per second.",
    0,
)

panel(
    "Average HTTP Latency",
    f"({latency_sum} / ({request_rate} > 0)) * 1000",
    "ms",
    "Average request duration, excluding Actuator.",
    0,
)

panel(
    "HTTP 5xx Rate",
    f"({error_rate}) or (0 * ({request_rate}))",
    "reqps",
    "Server errors per second.",
    0,
)

panel(
    "Active Database Connections",
    f"sum by ({GROUP}) ("
    + metric("hikaricp_connections_active")
    + ")",
    "short",
    "Active HikariCP database connections.",
    0,
)

dashboard = {
    "uid": "spring-boot-overview",
    "title": "Spring Boot - Application Overview",
    "description": "Reusable Spring Boot monitoring",
    "tags": ["spring-boot", "micrometer", "application"],
    "schemaVersion": 39,
    "version": 1,
    "editable": False,
    "refresh": "30s",
    "timezone": "browser",
    "time": {
        "from": "now-1h",
        "to": "now",
    },
    "templating": {
        "list": [
            variable(
                "project",
                "Project",
                "label_values(jvm_memory_used_bytes, project)",
            ),
            variable(
                "environment",
                "Environment",
                'label_values(up{project=~"${project:regex}",service="backend"}, environment)',
                True,
            ),
        ],
    },
    "panels": panels,
}

output = ROOT / "dashboards" / "spring-boot-overview.json"
output.parent.mkdir(parents=True, exist_ok=True)
output.write_text(json.dumps(dashboard, indent=2) + "\n")
output.chmod(0o644)

print(f"Created {output}")
print(f"Panels: {len(panels)}")
