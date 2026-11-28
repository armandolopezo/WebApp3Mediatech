import os
import uuid
from datetime import datetime, timezone
from flask import Flask, request, jsonify
from azure.data.tables import TableClient, TableServiceClient
from azure.core.exceptions import AzureError

app = Flask(__name__)

CONNECTION_STRING = os.environ.get("AZURE_STORAGE_CONNECTION_STRING", "")
TABLE_NAME = os.environ.get("AZURE_TABLE_NAME", "PageVisits")


def get_table_client() -> TableClient | None:
    """Crea y asegura la existencia del cliente de Azure Table Storage."""
    if not CONNECTION_STRING:
        print("AVISO: AZURE_STORAGE_CONNECTION_STRING no está configurada.")
        return None

    service_client = TableServiceClient.from_connection_string(conn_str=CONNECTION_STRING)
    service_client.create_table_if_not_exists(table_name=TABLE_NAME)
    return TableClient.from_connection_string(
        conn_str=CONNECTION_STRING,
        table_name=TABLE_NAME
    )


def save_event_to_table(event_data: dict) -> bool:
    """Guarda el diccionario event_data como entidad en Azure Table Storage."""
    try:
        table_client = get_table_client()
        if not table_client:
            return False

        entity = {
            "PartitionKey": event_data["PartitionKey"],
            "RowKey": event_data["RowKey"],
            "ClientIP": event_data["ClientIP"],
            "Timestamp": event_data["Timestamp"],
            "UserAgent": event_data["UserAgent"],
            "Path": event_data.get("Path", "/")
        }
        table_client.upsert_entity(entity=entity)
        return True
    except AzureError as ex:
        print(f"ERROR al guardar en Azure Table Storage: {ex}")
        return False


def get_client_ip(req) -> str:
    # Lee la cabecera X-Forwarded-For inyectada por el balanceador de Azure
    x_forwarded_for = req.headers.get("X-Forwarded-For")

    if x_forwarded_for:
        print("********************************************************************************************************************")
        print("   ")
        print(f"x_forwarded_for: {x_forwarded_for}")
        print("********************************************************************************************************************")
        print("   ")
        # La primera IP es la del cliente original
        client_ip = x_forwarded_for.split(",")[0].strip()
        print("********************************************************************************************************************")
        print("   ")
    else:
        # Respaldo para peticiones locales directas
        client_ip = req.remote_addr or "Unknown"

    return client_ip


def build_event_data(req, user_ip: str) -> dict:
    now_utc = datetime.now(timezone.utc)
    unique_suffix = uuid.uuid4().hex[:8]
    return {
        "PartitionKey": now_utc.strftime("%Y-%m"),
        "RowKey": f"{int(now_utc.timestamp())}_{unique_suffix}",
        "ClientIP": user_ip,
        "Timestamp": now_utc.isoformat(),
        "UserAgent": req.headers.get("User-Agent", "Unknown"),
        "Path": req.path
    }


@app.route("/")
def index():
    # 1. Obtener datos de la visita
    user_ip = get_client_ip(request)

    # 2. Estructurar evento para Azure Table Storage
    event_data = build_event_data(request, user_ip)

    # 3. Guardar en Azure Table Storage
    saved = save_event_to_table(event_data)

    # (Opcional) Imprimir en consola de App Service (Application Logs)
    print(f"******************* VISITA REGISTRADA (Saved={saved}): {event_data} **************************************")

    # 4. Retornar la página HTML con el mensaje y la redirección
    return f"""
    <html>
        <body>
            <h1>Welcome! My First Python WEB app, greetings ARMANDO LOPEZ (February 03, 2026) - WAIT SOME SECONDS BEFORE REDIRECTING</h1>
            <p><strong>Your IP:</strong> {user_ip}</p>
            <!--  <meta http-equiv="refresh" content="10;url=http://mediatech.com.ec/" /> -->
        </body>
    </html>
    """


# Endpoint secundario para inspeccionar y registrar el evento estructurado vía JSON
@app.route("/api/log")
def log_api():
    user_ip = get_client_ip(request)
    event_data = build_event_data(request, user_ip)
    saved = save_event_to_table(event_data)

    return jsonify({
        "status": "success",
        "saved_to_table": saved,
        "ClientIP": event_data["ClientIP"],
        "Timestamp": event_data["Timestamp"],
        "PartitionKey": event_data["PartitionKey"],
        "RowKey": event_data["RowKey"]
    })


if __name__ == "__main__":
    port = int(os.environ.get("PORT", 80))
    app.run(host="0.0.0.0", port=port)
