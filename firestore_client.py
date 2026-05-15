# firestore_client.py
import requests
import json
import jwt
import time


class FirestoreClient:
    def __init__(self):
        # Cargar credenciales del JSON
        with open("credentials.json", "r") as f:
            creds = json.load(f)

        self.creds = creds
        self.project_id = creds["project_id"]
        self.token = self._obtener_token()

    # -------------------------
    #   AUTENTICACIÓN REST
    # -------------------------
    def _crear_jwt(self):
        now = int(time.time())

        payload = {
            "iss": self.creds["client_email"],
            "sub": self.creds["client_email"],
            "aud": "https://oauth2.googleapis.com/token",
            "iat": now,
            "exp": now + 3600,
            "scope": "https://www.googleapis.com/auth/datastore"
        }

        return jwt.encode(
            payload,
            self.creds["private_key"],
            algorithm="RS256"
        )

    def _obtener_token(self):
        url = "https://oauth2.googleapis.com/token"
        payload = {
            "grant_type": "urn:ietf:params:oauth:grant-type:jwt-bearer",
            "assertion": self._crear_jwt()
        }

        r = requests.post(url, data=payload)
        r.raise_for_status()
        return r.json()["access_token"]

    # -------------------------
    #   LECTOR UNIVERSAL FIRESTORE
    # -------------------------
    def _leer_valor(self, field):
        if "stringValue" in field:
            return field["stringValue"]
        if "integerValue" in field:
            return int(field["integerValue"])
        if "doubleValue" in field:
            return float(field["doubleValue"])
        if "booleanValue" in field:
            return bool(field["booleanValue"])
        if "nullValue" in field:
            return None
        return None

    # -------------------------
    #   OBTENER PRODUCTOS AL PESO
    # -------------------------
    def obtener_productos_al_peso(self):
        url = (
            f"https://firestore.googleapis.com/v1/projects/"
            f"{self.project_id}/databases/(default)/documents/productos"
        )

        headers = {
            "Authorization": f"Bearer {self.token}"
        }

        r = requests.get(url, headers=headers)
        r.raise_for_status()

        data = r.json()
        productos = []

        for doc in data.get("documents", []):
            doc_id = doc["name"].split("/")[-1]
            fields = doc["fields"]

            al_peso = self._leer_valor(fields.get("al_peso", {"booleanValue": False}))
            if not al_peso:
                continue

            productos.append({
                "id": doc_id,
                "nombre": self._leer_valor(fields["nombre"]),
                "precio_kg": float(self._leer_valor(fields["precio"])),
                "categoria": self._leer_valor(fields.get("categoria", {"stringValue": ""})),
                "subcategoria": self._leer_valor(fields.get("subcategoria", {"stringValue": ""})),
                "imagenUrl": self._leer_valor(fields.get("imagenUrl", {"stringValue": ""}))
            })


        return productos
