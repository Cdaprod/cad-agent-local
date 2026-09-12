#!/usr/bin/env python3
from pathlib import Path
import argparse
p=argparse.ArgumentParser(); p.add_argument('--template'); p.add_argument('--output'); p.add_argument('--model'); p.add_argument('--freecad'); p.add_argument('--blender'); a=p.parse_args()
s=Path(a.template).read_text()
s=s.replace('GOOSE_MODEL: qwen3-coder:30b', f'GOOSE_MODEL: {a.model}')
s=s.replace('http://host.docker.internal:39281/mcp', a.freecad)
s=s.replace('http://host.docker.internal:8000/mcp', a.blender)
Path(a.output).parent.mkdir(parents=True,exist_ok=True); Path(a.output).write_text(s)
