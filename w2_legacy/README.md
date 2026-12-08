# Week 2 · Legacy integration

Most enterprise data sits behind SOAP services, Oracle databases and batch files. This lab wraps a SOAP
core-banking call as a clean, read-only tool with timeouts, retries and a circuit breaker.

1. Run the mock: `uvicorn w2_legacy.soap_core:app --port 9000`.
2. Call the adapter: `CoreAdapter("http://localhost:9000").get_facilities("C-1001")`.
3. Wrap it in an MCP server with token auth (`w4_security/mcp_auth.py`) and add it to the tool registry.
4. For change feeds (new loans, status changes) use change data capture (for example Debezium on Oracle or
   Postgres) into a read replica; agents read the replica, never the system of record.
5. Agree a data contract with the system owner: fields, data class, refresh frequency, error codes.
