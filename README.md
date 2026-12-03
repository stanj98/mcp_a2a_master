# mcp_a2a_master

A multi-agent orchestration system combining the **Model Context Protocol (MCP)** for tool/resource access and the **Agent2Agent (A2A)** protocol for agent discovery, communication, and task delegation.

---

## Overview

In multi-agent architectures, **MCP** connects agents to external tools, APIs, and data sources, while **A2A** enables independent agents to discover capabilities, exchange messages/tasks, and collaborate across boundaries.

This repository implements an `mcp_a2a_master` workflow featuring:
- **MCP Servers & Tools:** Tool integrations exposed over `stdio` and/or Streamable HTTP.
- **A2A Agents & Discovery:** Agent endpoints exposing capability metadata (e.g., Agent Cards) and task lifecycle handling.
- **Orchestration / Host Layer:** Routing and delegating tasks across specialized agents and MCP tools.

---

## Repository Structure

```text
mcp_a2a_master/
├── agents/          # A2A-compliant agents and host/orchestrator logic
├── mcp_servers/     # MCP server implementations and tool definitions
├── config/          # Agent/MCP registries, ports, and configuration files
├── scripts/         # Helper or startup scripts
└── README.md