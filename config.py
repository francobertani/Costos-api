# config.py
# Configuracion del MCP Server para Costos Frutas Argentinas

SQL_SERVER_CONFIG = {
    "server": "CGV-FRANCO\\SQLEXPRESS",  # Tu PC local
    "database": "DOSGALLOS_ETL",
    "driver": "ODBC Driver 17 for SQL Server",
    "trusted_connection": True
}

def get_connection_string():
    return (
        f"mssql+pyodbc://{SQL_SERVER_CONFIG['server']}/"
        f"{SQL_SERVER_CONFIG['database']}?"
        f"driver={SQL_SERVER_CONFIG['driver']}&"
        f"Trusted_Connection=yes"
    )