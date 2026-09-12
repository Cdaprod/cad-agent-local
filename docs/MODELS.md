# Local model choices

## Default: qwen3-coder:30b

Use when you want a coding-specialized, tool-capable model and the host has enough memory for a ~19 GB quantized model plus runtime/context overhead.

## Alternative: qwen3.6:35b-a3b

Newer general/agentic model with strong coding/tool behavior and vision capability. The Ollama artifact is around 23 GB. It requires more headroom.

## Smaller machines

Pick a smaller Ollama model that explicitly supports tools/function calling. Smaller models may be much less reliable at long-horizon MCP workflows, even when they technically expose tool support.

## Context

CAD agents can produce large tool outputs. Avoid tiny context settings. Goose exposes `GOOSE_INPUT_LIMIT` for Ollama; if you override it, start around 32768 or higher when memory permits.
