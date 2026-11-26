
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent

DS = {
    "type": "prometheus",
    "uid": "centralized-prometheus",
}

NODE = 'job="node-exporter",node=~"${node:regex}"'
CONTAINER = 'job="cadvisor",node=~"${node:regex}",name!=""'

panels = []


def panel(title, expr, unit, legend, description="", maximum=None):
    i = len(panels)

    defaults = {
        "unit": unit,
        "min": 0,
        "custom": {
            "drawStyle": "line",
            "lineWidth": 2,
            "fillOpacity": 10,
            "spanNulls": False,
        },
    }

    if maximum is not None:
        defaults["max"] = maximum

    panels.append({
        "id": i + 1,
        "title": title,
        "description": description,
        "type": "timeseries",
        "datasource": DS,
        "gridPos": {
            "x": (i % 2) * 12,
            "y": (i // 2) * 8,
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
                "sort": "desc",
            },
        },
        "targets": [{
            "refId": "A",
            "datasource": DS,
            "expr": expr,
            "legendFormat": legend,
            "editorMode": "code",
            "range": True,
        }],
    })


cpu = (
    f'100 * (1 - avg by (node) '
    f'(rate(node_cpu_seconds_total{{{NODE},mode="idle"}}'
    '[$__rate_interval])))'
)

memory = (
    f'100 * (1 - node_memory_MemAvailable_bytes{{{NODE}}}'
    f' / node_memory_MemTotal_bytes{{{NODE}}})'
)

disk = (
    f'100 * (1 - node_filesystem_avail_bytes{{{NODE},mountpoint="/"}}'
    f' / node_filesystem_size_bytes{{{NODE},mountpoint="/"}})'
)

container_memory = (
    f'max by (node, name) '
    f'(container_memory_working_set_bytes{{{CONTAINER}}})'
)

container_cpu = (
    f'sum by (node, name) '
    f'(rate(container_cpu_usage_seconds_total{{{CONTAINER}}}'
    '[$__rate_interval])) * 100'
)

panel(
    "Host CPU Utilization",
    cpu,
    "percent",
    "{{node}}",
    "Percentage of total host CPU time that is not idle.",
    100,
)

panel(
    "Host RAM Utilization",
    memory,
    "percent",
    "{{node}}",
    "Memory utilization based on MemAvailable.",
    100,
)

panel(
    "Available RAM",
    f'node_memory_MemAvailable_bytes{{{NODE}}}',
    "bytes",
    "{{node}}",
)

panel(
    "Root Disk Utilization",
    disk,
    "percent",
    "{{node}}",
    "Root filesystem utilization based on available space.",
    100,
)

panel(
    "System Load Average",
    f'node_load1{{{NODE}}}',
    "short",
    "{{node}}",
    "One-minute system load average.",
)

panel(
    "Monitored Container Count",
    f'count by (node) ({container_memory})',
    "short",
    "{{node}}",
    "Distinct named containers visible to cAdvisor.",
)

panel(
    "Top 10 Container Memory",
    f'topk(10, {container_memory})',
    "bytes",
    "{{node}} / {{name}}",
    "Containers with the largest memory working sets.",
)

panel(
    "Top 10 Container CPU",
    f'topk(10, {container_cpu})',
    "percent",
    "{{node}} / {{name}}",
    "100 percent equals one fully utilized CPU core.",
)

panel(
    "Container Memory Usage",
    container_memory,
    "bytes",
    "{{node}} / {{name}}",
    "Memory working set for each monitored container.",
)

panel(
    "Exporter Scrape Status",
    'up{job=~"node-exporter|cadvisor",node=~"${node:regex}"}',
    "none",
    "{{node}} / {{job}}",
    "1 = scrape successful, 0 = scrape failed.",
    1,
)

node_query = "label_values(node_memory_MemTotal_bytes, node)"

dashboard = {
    "uid": "infrastructure-overview",
    "title": "Infrastructure - Host & Containers",
    "description": "Reusable host and container monitoring",
    "tags": ["infrastructure", "docker", "linux"],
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
        "list": [{
            "name": "node",
            "label": "Node",
            "type": "query",
            "datasource": DS,
            "definition": node_query,
            "query": {
                "qryType": 1,
                "query": node_query,
                "refId": "StandardVariableQuery",
            },
            "refresh": 1,
            "sort": 1,
            "multi": True,
            "includeAll": True,
            "allValue": ".*",
            "allowCustomValue": False,
            "current": {
                "text": "All",
                "value": "$__all",
            },
            "options": [],
        }],
    },
    "panels": panels,
}

output = ROOT / "dashboards" / "infrastructure-overview.json"
output.parent.mkdir(parents=True, exist_ok=True)

temporary = output.with_suffix(".tmp")
temporary.write_text(json.dumps(dashboard, indent=2) + "\n")
temporary.chmod(0o644)
temporary.replace(output)

print(f"Created {output}")
print(f"Panels: {len(panels)}")
