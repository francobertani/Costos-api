# DESPLEGAR EN RENDER (GRATIS)

## 📋 Pasos:

### 1. Preparar los archivos

Necesitás estos 4 archivos en una carpeta:
```
proyecto/
├── api_costos.py          (el server FastAPI)
├── config.py              (configuración SQL Server)
├── requirements_fastapi.txt
└── render.yaml            (crearemos este abajo)
```

### 2. Crear render.yaml

En la **raíz del proyecto**, creá un archivo `render.yaml`:

```yaml
services:
  - type: web
    name: costos-api
    runtime: python
    buildCommand: pip install -r requirements_fastapi.txt
    startCommand: uvicorn api_costos:app --host 0.0.0.0 --port $PORT
    envVars:
      - key: PORT
        value: 8000
```

### 3. Subir a GitHub

1. Creá un repositorio en GitHub
2. Pushea los 4 archivos
3. Copia la URL del repo

### 4. Conectar Render

1. Ir a https://render.com
2. Click en **"New +"** → **"Web Service"**
3. Selecciona **"Deploy from a Git repository"**
4. Pegá la URL de tu repo GitHub
5. Configura:
   - **Name:** costos-api
   - **Runtime:** Python
   - **Build command:** `pip install -r requirements_fastapi.txt`
   - **Start command:** `uvicorn api_costos:app --host 0.0.0.0 --port $PORT`
6. Click **"Create Web Service"**

---

## ⚠️ IMPORTANTE: Variables de Entorno

Render necesita acceso a tu SQL Server remoto. En Render dashboard:

1. Click en tu servicio (costos-api)
2. **Environment** → **Add Environment Variable**
3. Agregá (si las necesitás):
   - `SQL_SERVER` = Tu servidor SQL remoto
   - `SQL_USER` = Usuario
   - `SQL_PASSWORD` = Contraseña

(O actualiza `config.py` para leer desde variables de entorno)

---

## 🌐 URL Final

Una vez deployado, Render te da una URL como:
```
https://costos-api-xxxxx.onrender.com
```

Esa es tu API REST universal.

---

## 🧪 Probar la API

### Test 1: Health check
```
GET https://costos-api-xxxxx.onrender.com/health
```

### Test 2: Estructura de tabla
```
GET https://costos-api-xxxxx.onrender.com/schema
```

### Test 3: Query personalizada
```
POST https://costos-api-xxxxx.onrender.com/query

Body (JSON):
{
  "sql": "SELECT TOP 5 FINCA, SUM(COSTO) as total FROM costos_totales GROUP BY FINCA",
  "max_rows": 100
}
```

### Test 4: Template (costos por finca)
```
GET https://costos-api-xxxxx.onrender.com/templates/costos-por-finca?temporada=Temporada%202025-2026
```

---

## 📌 Limitaciones de Render (plan gratis)

- ✅ Funciona perfecto
- ⚠️ Se "duerme" después de 15 minutos sin uso
- ⚠️ Primera request después puede tardar 30 segundos
- ✅ Para desarrollo/POC está bien

---

## ✅ Ahora tu API funciona con:
- Claude (claude.ai web)
- Llama (local o remoto)
- N8N
- ChatGPT
- Cualquier cliente HTTP/REST

¿Preguntas? 👇
