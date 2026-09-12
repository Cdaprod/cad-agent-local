import asyncio, socket, subprocess, sys, time
from pathlib import Path

def free_port():
    s=socket.socket(); s.bind(('127.0.0.1',0)); p=s.getsockname()[1]; s.close(); return p

def test_help():
    root=Path(__file__).resolve().parents[1]
    r=subprocess.run([sys.executable,str(root/'scripts/tcp_relay.py'),'--help'],capture_output=True,text=True)
    assert r.returncode==0
    assert '--listen' in r.stdout
