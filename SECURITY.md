# Security

Keep the development servers on loopback. Without LIPI_API_KEY the HTTP API
allows local callers. Set that environment variable before proxying and inject
the bearer key only from a trusted gateway. Require TLS, user authorization,
rate limits and redacted logs. Keep credentials out of apps, URLs and issues.
MCP runs with the local user's permissions. Avoid sensitive data in queries.
Unicode checks accept mixed scripts and are insufficient for validating hostnames.

Report issues through a private maintainer channel. Before publication, enable
private vulnerability reporting and verify the contact route.
