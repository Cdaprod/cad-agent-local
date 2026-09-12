# MCP in this repository

MCP is the protocol between Goose and application-specific tool servers.

```text
Goose -> MCP client -> MCP server -> application API
```

FreeCAD exposes an HTTP MCP server inside the live application. Blender Open MCP exposes HTTP MCP outside Blender and forwards commands to the Blender addon over TCP.

Goose's generated config lives at:

```text
runtime/goose/config.yaml
```

It is generated from:

```text
config/goose-config.yaml
```

The container sees these MCP URLs:

```text
http://host.docker.internal:39281/mcp  # FreeCAD relay
http://host.docker.internal:8000/mcp   # Blender Open MCP
```

Native debugging uses the direct host URLs instead.
