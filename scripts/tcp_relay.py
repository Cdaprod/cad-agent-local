#!/usr/bin/env python3
"""Tiny bidirectional TCP relay used only to expose FreeCAD's loopback MCP port to Docker Desktop."""
from __future__ import annotations
import argparse, asyncio

async def pipe(reader: asyncio.StreamReader, writer: asyncio.StreamWriter):
    try:
        while data := await reader.read(65536):
            writer.write(data)
            await writer.drain()
    except (ConnectionResetError, BrokenPipeError):
        pass
    finally:
        try: writer.close(); await writer.wait_closed()
        except Exception: pass

async def handle(cr, cw, target_host, target_port):
    try:
        sr, sw = await asyncio.open_connection(target_host, target_port)
    except OSError:
        cw.close(); await cw.wait_closed(); return
    await asyncio.gather(pipe(cr, sw), pipe(sr, cw))

async def main():
    p = argparse.ArgumentParser()
    p.add_argument('--listen', default='127.0.0.1:39281')
    p.add_argument('--target', default='127.0.0.1:39280')
    a = p.parse_args()
    lh, lp = a.listen.rsplit(':', 1); th, tp = a.target.rsplit(':', 1)
    server = await asyncio.start_server(lambda r,w: handle(r,w,th,int(tp)), lh, int(lp))
    print(f'relay {lh}:{lp} -> {th}:{tp}', flush=True)
    async with server: await server.serve_forever()

if __name__ == '__main__': asyncio.run(main())
