"""Autoriza la app en tu cuenta de Google una sola vez. Abre el navegador y guarda secretos/token.json."""
from google_auth_oauthlib.flow import InstalledAppFlow

from google_auth import CLIENTE, SCOPES, TOKEN

if __name__ == "__main__":
    if not CLIENTE.exists():
        raise SystemExit("Falta secretos/credentials.json (descárgalo de Google Cloud Console, ver README).")
    flujo = InstalledAppFlow.from_client_secrets_file(str(CLIENTE), SCOPES)
    creds = flujo.run_local_server(port=0)
    TOKEN.write_text(creds.to_json(), encoding="utf-8")
    print("Autorizado. Token guardado en secretos/token.json")
