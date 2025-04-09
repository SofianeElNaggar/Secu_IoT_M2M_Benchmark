import asyncio
import websockets

async def handler(ws):
    print("[WS-Serveur] Client connecté")
    try:
        async for msg in ws:
            await ws.send("ACK")
    except websockets.exceptions.ConnectionClosed:
        print("[WS-Serveur] Déconnecté")

async def main():
    print("[WS-Serveur] Écoute sur ws://0.0.0.0:8767")
    async with websockets.serve(handler, "0.0.0.0", 8767):
        await asyncio.Future()

if __name__ == "__main__":
    asyncio.run(main())
