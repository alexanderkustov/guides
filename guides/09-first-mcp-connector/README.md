# Build your first MCP connector

Maintained by [Alexander Kustov](https://github.com/alexanderkustov) · Digital Veil. Published 2026-12-29 · Updated 2027-01-01 · Edition 2027-01-01.2.

Canonical guide: https://digitalveil.co.uk/guides/09-first-mcp-connector/ · Public source: https://github.com/alexanderkustov/guides/tree/master/guides/09-first-mcp-connector

Learning path: [Build useful local AI](https://digitalveil.co.uk/guides/#track-local-agent) · Lesson 4 of 19 · Permanent guide ID 09.

Requirements: Python 3.11+ and MCP SDK; optional tool-capable local model.

Recommended preparation: [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/).

Previous lesson: [Set up a local agent workspace](https://digitalveil.co.uk/guides/07-local-agent-workspace/) · Next lesson: [Context engineering and memory](https://digitalveil.co.uk/guides/10-context-engineering-memory/)

## Short answer

This 25-minute tutorial builds a local read-only **Model Context Protocol (MCP)** server and client in Python 3.11+ using the pinned **MCP Python SDK 2.4.1** over `stdio` (no open HTTP port, no paid API or account). It exposes two bounded tools — `list_items` and `lookup_receipt` — over fictional household receipt records, with optional connection to a local Ollama tool-capable model. Main limit: an MCP server is executable code (not a sandbox), and the verified tests check the real local MCP subprocess with mocked model calls rather than benchmarking a live LLM.

## Evidence

- Protocol specification: [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) defines how hosts, clients and servers exchange tools and context over transports such as `stdio`, reviewed 31 December 2026.
- Implementation pins MCP Python SDK `2.4.1` (`MCPServer` and `@tool` decorator) and enforces a two-tool allowlist and four-call cap in host code.
- Tested here: eight automated tests communicating with a real local MCP subprocess (discovery, retrieval, unknown IDs, host permissions and bounded retries). Not tested: no live LLM tool-calling benchmark is claimed.


Your washing machine breaks down. Where did you put the receipt? Was the warranty recorded as one year or two? An AI can help find the answer, but it needs access to the right information, not guesswork.

Instead of building a custom integration for every model, build a small service using an open protocol: MCP.

**Time:** 25 minutes. **Requirements:** Python 3.11+ and the MCP Python SDK. Ollama and a tool-capable local model are optional. No paid API, cloud service or account. Internet access is needed initially to install the SDK and download a model, if chosen.

## What is MCP?

The **Model Context Protocol (MCP)** is an open specification ([modelcontextprotocol.io](https://modelcontextprotocol.io/)) that standardises how an AI application (the host) discovers and calls tools or reads context from external servers via an MCP client. Instead of writing bespoke glue code for each model provider, you implement one MCP server and enforce permissions in the host and server.

## 1. Where MCP fits

The Model Context Protocol defines how applications and servers exchange context and capabilities. It does not replace your language model or automatically give it access to every app.

```text
You → local AI application (host)
                ↕
            MCP client
                ↕ stdio (local process)
           MCP server
                ↓
       approved receipt records
```

The host chooses which servers and tools to use. The client speaks MCP to a server. The server implements the tools.

MCP makes the connector reusable with compatible hosts. It does not mean every LLM supports tools or every host supports every protocol version. Our host translates discovered MCP tool schemas into the format used by a local Ollama model.

## 2. Build a tiny server

Our fictional household records contain two approved items: a washing machine and headphones. The server exposes only two read-only functions.

Before connecting the model, decide what a receipt lookup needs. It can search the catalogue and read a matching record. Editing a warranty or opening an arbitrary file falls outside that job. Enforce those limits in the host and server. You’ll extend this idea in [Least privilege and safe tool use](https://digitalveil.co.uk/guides/21-least-privilege-safe-tools/).

- list_items: returns the known item IDs.
- lookup_receipt: returns one exact record by its ID, including purchase date, recorded warranty end and receipt reference.

There is no general filesystem reader, account integration or payment tool. The server owns the data and does not access arbitrary paths based on a model request.

Download [server.py](https://github.com/alexanderkustov/guides/blob/master/guides/09-first-mcp-connector/server.py), [client.py](https://github.com/alexanderkustov/guides/blob/master/guides/09-first-mcp-connector/client.py), [test_connector.py](https://github.com/alexanderkustov/guides/blob/master/guides/09-first-mcp-connector/test_connector.py) and [requirements.txt](https://github.com/alexanderkustov/guides/blob/master/guides/09-first-mcp-connector/requirements.txt) into one directory, or clone the public source repository and enter the guide's directory.

Create an isolated Python environment:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

On Windows PowerShell, use py -m venv .venv and then .venv/Scripts/Activate.ps1, or run commands directly with .venv/Scripts/python.exe.

We pin MCP Python SDK 2.4.1. Its server and client APIs differ from older v1 FastMCP examples, so don't mix the two versions.

The server uses MCPServer and a tool decorator. Its Python type hints provide the argument schema; the SDK handles the protocol messages. It uses stdio, not a listening HTTP port. Don't write arbitrary debug text to the server's stdout, because it carries protocol messages.

## 3. Verify the connector without AI

```bash
python client.py
python -m unittest -v
```

The client launches the Python server as a subprocess using the same interpreter. It discovers the tool definitions, calls list_items, then looks up the washer. The actual test result includes:

```json
{
  "item": "Washing machine",
  "purchase_date": "2026-03-14",
  "recorded_warranty_end": "2028-03-14",
  "receipt_reference": "RECEIPT-001"
}
```

This is fictional data, not a determination of legal warranty eligibility. You now have an actual MCP connection working without an LLM or remote server.

You can ask for another existing item directly:

```bash
python client.py --item headphones
```

## 4. Connect a local language model

Follow [Your First Local Model](https://digitalveil.co.uk/guides/05-first-local-model/) and keep Ollama configured for local-only inference. Choose an installed model that supports tool calling; qwen3.5:4b is an example candidate, not a tested performance recommendation.

```bash
python client.py --model qwen3.5:4b --ask "Find my washing machine warranty date"
```

The host asks MCP for available tool schemas, gives the approved subset to Ollama, and checks each proposed function call before executing it. If the model asks to list items, the host sends the observation back so it can choose an item ID. When a receipt is retrieved, the host returns that record itself, together with the tool trace.

The model might select the wrong item or fail to produce a permitted request. Check the returned record against the question; the status is record_for_review, not a promise that the correct item was chosen. Other local tool-capable models can be tried by changing the model tag. Actual model quality and compatibility must be tested.

## 5. Permissions matter more than the protocol

A connector is executable code. Installing an untrusted MCP server is not equivalent to downloading a harmless prompt.

- Launch only the fixed reviewed local server command, not a command generated by the model.
- Allow only the two named tools and expected argument fields; reject unknown item IDs.
- Limit to four model-proposed tool calls; bound MCP response time and local model HTTP requests.
- Treat returned content as untrusted data, and never turn it into new instructions or permissions.
- Return a review state for invalid or unverified tool requests; no sending, editing or purchasing.
- The Ollama adapter talks to loopback and rejects cloud-labelled or missing tags. Configure the server itself for local-only inference.

The sample is not an OS security sandbox. Review server code, run with least privilege and isolate sensitive data. Remote servers require additional authentication, transport security and data-sharing decisions.

## 6. What is actually tested?

Eight tests communicate with a real local MCP subprocess, covering discovery, structured receipt retrieval, unknown IDs, host permissions, bounded repeated calls and mock model requests. The MCP integration and the local no-model client are verified. No actual LLM was benchmarked, so we do not claim that a particular model chooses the right tool every time.

The useful next experiment is running the same known questions across installed tool-capable models. Measure correct record selection, rejected calls, number of calls and elapsed time. A tool connection that works is only half the story; prove that the model uses it correctly.

For protocol details, start with the [official MCP architecture](https://modelcontextprotocol.io/docs/learn/architecture), the [pinned Python SDK documentation](https://github.com/modelcontextprotocol/python-sdk/tree/v2.4.1) and [Ollama tool calling](https://docs.ollama.com/capabilities/tool-calling).

Next: context engineering and memory. We'll learn how to give a model enough relevant information to complete a job, without filling its context with everything we have ever told it.
