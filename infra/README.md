# Local Consul sandbox

Requires Docker Compose v2. From the repository root run

```sh
docker compose -f infra/compose.yaml --profile test config -q
docker compose -f infra/compose.yaml up -d --wait consul
docker compose -f infra/compose.yaml --profile test run --rm smoke
docker compose -f infra/compose.yaml down
```

Open [the local UI](http://127.0.0.1:8500/ui/) before teardown. The smoke container starts a temporary HTTP endpoint, writes and reads a unique KV key, registers the endpoint, waits for a passing check and calls the returned address directly. Expect a final PASS line. Cleanup removes its registration and key. No Kelto business services are required.

This is a single disposable development agent with no ACLs or TLS. It loses data on restart. Keep it on a trusted workstation. Only the HTTP port is published on loopback. Docker DNS resolves the name `consul` for attached containers. Consul DNS forwarding is not configured.

## Configuration convention

Use a separate Consul environment per deployment. For the sandbox use one JSON object per key. A future adapter should load shared defaults first and then apply service overrides at the leaf level. For example, from the host with Consul running:

```sh
curl -fsS -X PUT --data-binary '{"kelto":{"http":{"timeoutMs":3000}}}' \
  http://127.0.0.1:8500/v1/kv/config/application/data
curl -fsS -X PUT --data-binary '{"kelto":{"http":{"timeoutMs":1500}}}' \
  http://127.0.0.1:8500/v1/kv/config/transfer-service/data
curl -fsS 'http://127.0.0.1:8500/v1/kv/config/transfer-service/data?raw'
```

The example overrides a development value. Do not put credentials, account details, fees or balances in KV. Supply agent address, service name and secret references at bootstrap. Validate required configuration before readiness. Start with restart-based changes. Hot reload requires explicit support and tests in each runtime.

| Runtime | Planned integration |
| --- | --- |
| Java | Spring Cloud Consul Discovery and Config. Set the application name, import Consul config and use YAML format with data key `data` to parse JSON objects. Map the check to a working readiness endpoint. |
| Go | [Flecta Consul KV](https://github.com/baibeicha/flecta/tree/master/config/consul) with prefix `config`. Read `application/data` and `<service>/data` via Get. Validate types before merging. Use the Health API with a Flecta resolver or configure Consul DNS explicitly. |
| Python | Read raw KV over HTTP and validate with typed settings. Register long-running APIs only. |

These integrations are planned. The smoke test exercises the underlying Consul APIs only. See [architecture](../docs/architecture.md).
