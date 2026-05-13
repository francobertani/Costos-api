# -*- coding: utf-8 -*-
"""
FastAPI Server - Costos Agrícolas DOSGALLOS_ETL
API REST universal que funciona con Claude, Llama, N8N, etc.
"""

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import pandas as pd
from sqlalchemy import create_engine, text, inspect
import os
from config import get_connection_string

# ============================================
# CONFIGURACIÓN
# ============================================

app = FastAPI(
    title="API Costos Agrícolas",
    description="API REST para consultar costos de Frutas Argentina SA",
    version="1.0.0"
)

# CORS - Permitir cualquier origen
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Base de datos
engine = create_engine(get_connection_string())

# ============================================
# MODELOS
# ============================================

class QueryRequest(BaseModel):
    sql: str
    max_rows: int = 100

class QueryResponse(BaseModel):
    success: bool
    message: str
    rows: int = 0
    data: list = []

# ============================================
# VALIDACIÓN DE SEGURIDAD
# ============================================

def validate_sql_safety(query: str) -> tuple[bool, str]:
    """Valida que el SQL sea seguro (solo SELECT)"""
    query_upper = query.strip().upper()
    
    if not query_upper.startswith('SELECT'):
        return False, "Solo se permiten queries SELECT"
    
    dangerous_keywords = ['DROP', 'DELETE', 'INSERT', 'UPDATE', 'ALTER', 'EXEC', 'EXECUTE', 'TRUNCATE']
    for keyword in dangerous_keywords:
        if keyword in query_upper:
            return False, f"Operación prohibida: {keyword}"
    
    if '--' in query or '/*' in query:
        return False, "Comentarios SQL no permitidos"
    
    return True, "OK"

# ============================================
# ENDPOINTS
# ============================================

@app.get("/")
async def root():
    """Endpoint raíz - info de la API"""
    return {
        "name": "API Costos Agrícolas",
        "version": "1.0.0",
        "database": "DOSGALLOS_ETL",
        "table": "costos_totales",
        "endpoints": {
            "GET /health": "Estado de la conexión",
            "GET /schema": "Estructura de la tabla",
            "POST /query": "Ejecutar query SQL personalizada"
        }
    }

@app.get("/health")
async def health():
    """Verifica que la BD está conectada"""
    try:
        with engine.connect() as conn:
            result = conn.execute(text("SELECT COUNT(*) FROM costos_totales"))
            count = result.scalar()
        return {
            "status": "ok",
            "database": "connected",
            "rows": count
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error de conexión: {str(e)}")

@app.get("/schema")
async def get_schema():
    """Devuelve la estructura de la tabla"""
    try:
        inspector = inspect(engine)
        columns = inspector.get_columns('costos_totales')
        
        schema = []
        for col in columns:
            schema.append({
                "name": col['name'],
                "type": str(col['type']),
                "nullable": col['nullable']
            })
        
        return {
            "status": "ok",
            "table": "costos_totales",
            "fields": len(schema),
            "columns": schema
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.post("/query")
async def execute_query(request: QueryRequest):
    """Ejecuta una query SQL personalizada"""
    
    # Validar seguridad
    is_safe, message = validate_sql_safety(request.sql)
    if not is_safe:
        raise HTTPException(status_code=400, detail=f"Query rechazada: {message}")
    
    # Limitar max_rows
    if request.max_rows > 1000:
        request.max_rows = 1000
    
    try:
        # Ejecutar query
        df = pd.read_sql(request.sql, engine)
        
        if df.empty:
            return QueryResponse(
                success=True,
                message="Query ejecutada pero sin resultados",
                rows=0,
                data=[]
            )
        
        # Limitar filas
        if len(df) > request.max_rows:
            df = df.head(request.max_rows)
        
        # Convertir a dict para JSON
        data = df.to_dict(orient='records')
        
        return QueryResponse(
            success=True,
            message=f"Query ejecutada: {len(data)} filas",
            rows=len(data),
            data=data
        )
        
    except Exception as e:
        raise HTTPException(
            status_code=400,
            detail=f"Error en query: {str(e)}"
        )

# ============================================
# QUERIES PREDEFINIDAS (Ejemplos)
# ============================================

@app.get("/templates/costos-por-finca")
async def template_costos_por_finca(temporada: str = "Temporada 2025-2026"):
    """Template: Costos totales por finca"""
    sql = f"""
    SELECT 
        FINCA,
        COUNT(DISTINCT CODIGO) as qty_cuadros,
        SUM(COSTO) as total_ars,
        SUM(COSTO_DOLAR) as total_usd
    FROM costos_totales
    WHERE CUADROS = 1
    AND Temporada = '{temporada}'
    GROUP BY FINCA
    ORDER BY total_ars DESC
    """
    
    try:
        df = pd.read_sql(sql, engine)
        return {
            "status": "ok",
            "template": "costos-por-finca",
            "temporada": temporada,
            "rows": len(df),
            "data": df.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/templates/costos-finca-mes")
async def template_costos_finca_mes(finca: str, mes: int, anio: int):
    """Template: Costos de una finca en un mes específico"""
    
    if not (1 <= mes <= 12):
        raise HTTPException(status_code=400, detail="Mes debe estar entre 1 y 12")
    
    sql = f"""
    SELECT 
        FINCA,
        MES,
        ANIO,
        COUNT(DISTINCT CODIGO) as qty_cuadros,
        SUM(COSTO) as total_ars,
        SUM(COSTO_DOLAR) as total_usd
    FROM costos_totales
    WHERE FINCA LIKE '%{finca}%'
    AND MES = {mes}
    AND ANIO = {anio}
    GROUP BY FINCA, MES, ANIO
    """
    
    try:
        df = pd.read_sql(sql, engine)
        if df.empty:
            return {"status": "no_data", "message": f"No hay datos para {finca} en {mes}/{anio}"}
        
        return {
            "status": "ok",
            "template": "costos-finca-mes",
            "finca": finca,
            "mes": mes,
            "anio": anio,
            "rows": len(df),
            "data": df.to_dict(orient='records')
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/templates/fincas-disponibles")
async def template_fincas_disponibles():
    """Template: Lista de fincas"""
    sql = """
    SELECT DISTINCT FINCA 
    FROM costos_totales 
    WHERE FINCA IS NOT NULL AND FINCA <> ''
    ORDER BY FINCA
    """
    
    try:
        df = pd.read_sql(sql, engine)
        return {
            "status": "ok",
            "template": "fincas-disponibles",
            "count": len(df),
            "fincas": df['FINCA'].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.get("/templates/temporadas-disponibles")
async def template_temporadas_disponibles():
    """Template: Lista de temporadas"""
    sql = """
    SELECT DISTINCT Temporada 
    FROM costos_totales 
    WHERE Temporada IS NOT NULL
    ORDER BY Temporada DESC
    """
    
    try:
        df = pd.read_sql(sql, engine)
        return {
            "status": "ok",
            "template": "temporadas-disponibles",
            "count": len(df),
            "temporadas": df['Temporada'].tolist()
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

# ============================================
# MAIN
# ============================================

if __name__ == "__main__":
    import uvicorn
    port = int(os.getenv("PORT", 8000))
    uvicorn.run(app, host="0.0.0.0", port=port)
