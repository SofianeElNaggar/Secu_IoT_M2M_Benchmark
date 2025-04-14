import asyncio
import logging
from aiocoap import *
from aiocoap.credentials import CredentialsMap

custom_credentials = CredentialsMap()
custom_credentials.load_from_dict("aiocoap-client.conf")

# Active les logs détaillés
logging.basicConfig(level=logging.DEBUG)

async def main():
    protocol = await Context.create_client_context(credentials=custom_credentials)

    request = Message(code=GET, uri="coaps://192.168.2.182/test")

    try:
        response = await protocol.request(request).response
        print("✅ Réponse :", response.payload.decode())
    except Exception as e:
        print("❌ Erreur :", e)

asyncio.run(main())
