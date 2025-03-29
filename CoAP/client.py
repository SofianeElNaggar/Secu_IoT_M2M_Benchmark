import asyncio
import time
from aiocoap import *

async def main():
    start_time = time.time()

    protocol = await Context.create_client_context()
    request = Message(code=GET, uri="coap://192.168.2.181/") 

    response = await protocol.request(request).response

    end_time = time.time()
    print(f"Réponse: {response.payload.decode()}")
    print(f"Temps de réponse: {end_time - start_time:.6f} sec")

asyncio.run(main())
