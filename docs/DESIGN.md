# Design notes

## Why Goose

Goose is an open-source agent with first-class MCP support and an Ollama provider. It has an official multi-architecture container image, which lets the reasoning/automation process stay isolated while accessing only explicitly mounted projects.

## Why Ollama is native on macOS

This is a hybrid-local design. The agent is containerized, but native Ollama is preferred on Apple Silicon so inference can use Metal acceleration. A Linux/CPU Docker Ollama profile is included for portability.

## Why FreeCAD and Blender are native

Both are interactive GUI/OpenGL applications. Containerizing their macOS GUI is unnecessary and makes GPU/input integration harder. MCP is specifically useful here because the AI agent does not need to run inside the application process.

## Network boundaries

- Ollama host service: TCP 11434.
- Blender add-on: TCP 9876 loopback.
- Blender Open MCP: HTTP 8000, launched by `bin/cad-bridges`.
- FreeCAD MCP Bridge: HTTP 39280 loopback.
- FreeCAD relay: TCP 39281, launched only when requested.

The FreeCAD relay exists solely because the upstream addon deliberately binds loopback while Docker Desktop reaches the host through a gateway address.

## Threat model

The container is a convenience/safety boundary, not a guarantee against a malicious model or dependency. The mounted project is writable. FreeCAD/Blender MCP tools can execute application-side code. Do not expose bridge ports to an untrusted LAN. Shut the bridges down when not in use.
