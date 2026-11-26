# Centralized Monitoring

A reusable, self-hosted observability stack for monitoring
multiple applications, environments, containers, and Linux servers.

Built with Docker Compose and designed around Configuration
as Code, Dashboard as Code, and security-conscious deployment.

## Features

- Centralized application and infrastructure monitoring
- Multi-project and multi-environment support
- Spring Boot and Micrometer integration
- Linux host monitoring
- Docker container CPU and memory monitoring
- HTTPS availability and TLS certificate monitoring
- Provisioned Grafana dashboards
- Automated Telegram alerts
- Digest-pinned container images
- File-based credential management
- Resource limits and log rotation

## Architecture

```mermaid
flowchart TD
    APP[Application Metrics] --> P[Prometheus]
    NE[Node Exporter] --> P
    CA[cAdvisor] --> P
    BB[Blackbox Exporter] --> P
    P --> G[Grafana]
    P --> AM[Alertmanager]
    AM --> TG[Telegram]
```

## Technology Stack

| Component | Purpose |
|---|---|
| Prometheus | Metrics collection and alert evaluation |
| Grafana | Visualization and dashboards |
| Node Exporter | Linux host metrics |
| cAdvisor | Docker container metrics |
| Blackbox Exporter | Endpoint availability monitoring |
| Alertmanager | Alert routing and deduplication |
| Telegram | Incident notifications |
| Docker Compose | Container orchestration |
| Python | Dashboard generation |

## Dashboards

### Application Overview

- Application availability
- Process CPU utilization
- JVM heap memory
- Application uptime
- HTTP request rate
- Average response time
- HTTP 5xx error rate
- Database connection pool utilization

### Infrastructure Overview

- Host CPU and memory utilization
- Available memory
- Root filesystem utilization
- System load average
- Running container count
- Container CPU and memory utilization
- Exporter scrape status

## Requirements

- Linux host
- Docker Engine with Compose support
- Linux cgroup v2
- Python 3 for dashboard generation
- Sufficient CPU, memory, and disk capacity
- Telegram bot and chat ID for notifications

## Configuration

Copy the environment template:

```bash
cp .env.example .env
```

Before starting the stack:

1. Review the pinned container images.
2. Create the required external Docker networks.
3. Configure the infrastructure network gateway.
4. Update NODE_EXPORTER_BIND in the environment file.
5. Replace example application targets and network aliases.
6. Create the required credential files.
7. Configure exporter authentication.
8. Configure the Telegram receiver.

The included application endpoints and network settings
are examples and must be adapted to your environment.

## Required Secrets

Create the following files outside version control:

- secrets/grafana_admin_password
- prometheus/secrets/example-staging-password
- prometheus/secrets/example-production-password
- prometheus/secrets/node-exporter-password
- prometheus/secrets/blackbox-password
- node-exporter/web.yml
- blackbox/web.yml
- alertmanager/secrets/telegram-token
- alertmanager/secrets/telegram-chat-id

Exporter web configuration files must contain valid
authentication settings.

Ensure all credential files are readable by their
respective container users, but not by unauthorized users.

## Deployment

Validate the Compose configuration:

```bash
docker compose config --quiet
```

After completing all prerequisites:

```bash
docker compose up -d
```

Check service status:

```bash
docker compose ps
```

## Access

Services are not intended to be exposed directly
to the public internet.

| Service | Local address |
|---|---|
| Grafana | http://localhost:23000 |
| Prometheus | http://localhost:29090 |

Remote access can be provided through SSH port forwarding
or an appropriately secured private network.

## Standard Labels

| Label | Description |
|---|---|
| project | Application or infrastructure identifier |
| environment | Deployment environment |
| service | Monitored service |
| node | Server identifier |

## Security Considerations

- Never commit passwords, tokens, or private keys.
- Keep actual deployment configuration private.
- Restrict access to monitoring networks.
- Use dedicated monitoring credentials.
- Restrict public access to application metrics endpoints.
- Review container privileges and host filesystem mounts.
- Docker and containerd sockets provide sensitive host access.
- Read-only socket mounts do not enforce read-only API access.
- Only authorized recipients should receive infrastructure alerts.

## Limitations

- Requires environment-specific configuration.
- Not a zero-configuration installation.
- Single monitoring instance without high availability.
- Same-host monitoring cannot reliably detect total host outages.
- External monitoring and off-site backups are recommended.

## Project Goals

Demonstrate practical DevOps, DevSecOps, observability,
infrastructure security, and reusable configuration management.
