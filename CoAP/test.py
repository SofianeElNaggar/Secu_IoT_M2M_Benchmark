import os
from aiocoap.credentials import CredentialsMap
from aiocoap import Message, GET

def main():
    uri_to_check = "coaps://192.168.2.181/test"
    conf_path = os.path.expanduser("~/.config/aiocoap/aiocoap-client.conf")

    print(f"📁 Vérification du fichier : {conf_path}")
    if not os.path.exists(conf_path):
        print("❌ Fichier de configuration introuvable.")
        return

    with open(conf_path, "r") as f:
        print("📄 Contenu du fichier de configuration :\n")
        print(f.read())

    # Création d'une requête correcte
    request = Message(code=GET, uri=uri_to_check)

    # Création de la map de credentials
    creds = CredentialsMap()

    try:
        creds_loaded = creds.credentials_from_request(request)
        if creds_loaded is None:
            print(f"\n❌ Aucun identifiant DTLS trouvé pour {uri_to_check}")
        else:
            print(f"\n✅ Identifiants trouvés pour {uri_to_check} :")
            print(f"  - Identity : {creds_loaded.identity}")
            print(f"  - Key      : {creds_loaded.key.hex() if hasattr(creds_loaded, 'key') else 'N/A'}")
    except Exception as e:
        print(f"\n❌ Erreur lors du chargement des identifiants : {e}")

if __name__ == "__main__":
    main()
