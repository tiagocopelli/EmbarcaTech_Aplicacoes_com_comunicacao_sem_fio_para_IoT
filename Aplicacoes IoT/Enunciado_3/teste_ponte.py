"""Verifica a ponte TCP → WebSocket em portas locais temporárias."""
import asyncio
import json
import tempfile
from pathlib import Path

import websockets
import servidor


async def testar():
    with tempfile.TemporaryDirectory() as pasta:
        servidor.ARQUIVO_LOG = str(Path(pasta) / "teste.log")
        tcp = await asyncio.start_server(servidor.manipulador_tcp, "127.0.0.1", 0)
        async with tcp, websockets.serve(servidor.manipulador_websocket, "127.0.0.1", 0) as ws:
            porta = ws.sockets[0].getsockname()[1]
            async with websockets.connect(f"ws://127.0.0.1:{porta}") as cliente:
                _, writer = await asyncio.open_connection("127.0.0.1", tcp.sockets[0].getsockname()[1])
                try:
                    writer.write("Olá do RP2040!\n".encode())
                    writer.write(b"VRX=10\n")  # Linha incompleta, ignorada pelo servidor.
                    writer.write(b"VRX=3072 VRY=2048 BTN=1 A=0 B=1 TEMP=24.5 UMI=60.0\n")
                    await writer.drain()
                    status = json.loads(await asyncio.wait_for(cliente.recv(), 3))
                    dados = json.loads(await asyncio.wait_for(cliente.recv(), 3))
                    assert status == {"status": "RP2040 Conectado"}
                    assert dados == {"VRX": 3072, "VRY": 2048, "BTN": "1", "A": "0",
                                     "B": "1", "TEMP": "24.5", "UMI": "60.0"}
                finally:
                    writer.close()
                    await writer.wait_closed()
    print("Teste TCP → WebSocket aprovado.")


if __name__ == "__main__":
    asyncio.run(testar())
