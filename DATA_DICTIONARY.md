# DATA DICTIONARY - Tabla: costos_totales
## Base de Datos: DOSGALLOS_ETL

### DESCRIPCIÓN GENERAL
Tabla desnormalizada que consolida TODOS los costos de la empresa Frutas Argentina SA.
Incluye costos de fincas (por cuadro), administración, oficina y empaque.
Total de registros: ~46,000 filas
Período cubierto: Mayo 2025 - Abril 2026

---

## CAMPOS

### IDENTIFICACIÓN

**id** (INT, PRIMARY KEY)
- Identificador único de cada registro
- Generado automáticamente
- Rango: 1 - 46073

**CODIGO** (NVARCHAR(MAX))
- Identificador del cuadro/lote
- Formato: [PREFIJO_FINCA][NÚMERO]
- Ejemplos:
  - LV0104 = Las Veinte, cuadro 104
  - DR0305 = Don Rafael, cuadro 305
  - ES0401 = El Sorrendo, cuadro 401
  - CV0105 = Campo Viejo, cuadro 105
- NULL si es costo de administración (ver CUADROS=FALSE)

---

### FECHAS

**FECHA** (DATETIME, NOT NULL)
- Fecha del registro
- Formato: YYYY-MM-DD HH:MM:SS
- Rango: 2025-05-15 a 2026-04-30
- CRÍTICO: Use este campo para extraer año/mes

**ANIO** (INT, NOT NULL)
- Año extraído de FECHA
- Valores: 2025, 2026
- Generado automáticamente por ETL

**MES** (BIGINT, NOT NULL)
- Mes extraído de FECHA
- Valores: 1-12 (enero-diciembre)
- Generado automáticamente por ETL

**Temporada** (NVARCHAR(MAX))
- Temporada agrícola
- Valores actuales: "Temporada 2025-2026"
- Futuro: "Temporada 2026-2027", etc.

---

### CLASIFICACIÓN

**FORMA** (NVARCHAR(MAX))
- Clasificación del tipo de trabajo/costo
- Valores posibles:
  - "Horas al 50%"
  - "Horas al 100%"
  - "Horas Normales"
  - "SAC"
  - "Q"
  - "S"
  - "Adicionales"
  - (blank) = Costos de agroq, balance, etc.

**TIPO** (NVARCHAR(MAX))
- Clasificación secundaria
- Valores posibles:
  - "Libro de Actividades"
  - "INDIRECTOS"
  - "BLANCO"
  - "NEGRO"
  - "PROVEEDOR"
  - "Destajo"
  - (blank) = Para costos fijos, agroq

**CATEGORIA** (NVARCHAR(MAX))
- Categoría de costo principal
- Valores posibles:
  - "Mano de obra"
  - "Fertilizantes y Agroqu­ímicos"
  - "Destajo"
  - "Costos Fijos Balance"
  - "Costos Fijos S.C"

**TIPO_DESTINO** (NVARCHAR(MAX))
- Destino/clasificación del producto
- Valores posibles:
  - "Industria"
  - "Transporte"
  - "Convencional"
  - "Orgánico"
  - "Manzana"

---

### UBICACIÓN

**FINCA** (NVARCHAR(MAX))
- Nombre de la finca/centro de costo
- Valores posibles:
  - "EL SORRENDO"
  - "LAS VEINTE"
  - "CAMPO VIEJO"
  - "CAMPO NUEVO"
  - "DON RAFAEL"
  - "DOÑA ANITA"
  - "DON MARIANO"
  - (blank/NULL) = Costo de administración/oficina/empaque

**CUADROS** (BIT, TRUE/FALSE)
- Indicador de tipo de costo
- TRUE = Costo de finca (asignado a cuadro)
- FALSE = Costo de administración/oficina/empaque (no asignado a cuadro)
- IMPORTANTE: Los costos de finca ESTÁN YA PRORRATEADOS a nivel cuadro en el ETL

---

### PRODUCTO

**CULTIVO** (NVARCHAR(MAX))
- Tipo de cultivo
- Valores posibles:
  - "VID CONVENCIONAL"
  - "VID ORGÁNICO"
  - "DURAZNO INDUSTRIA"
  - "DURAZNO TRANSPORTE"
  - "NECTARÍN"
  - "MANZANA"

**Especie** (NVARCHAR(MAX))
- Tipo de fruta
- Valores: Vid, Durazno, Nectarín, Manzana

**Variedad** (NVARCHAR(MAX))
- Variedad específica del cultivo
- Ejemplos:
  - Malbec, Cabernet Franc (vids)
  - Carson, Rich Lady, O'Henry (duraznos)
  - Venus, Caldessi 2010 (nectarines)
  - Red Chieff, Red Delicious (manzanas)

**Color_pulpa** (NVARCHAR(MAX))
- Color de la pulpa (para frutas)
- Valores: Tinta, Blanca, Amarilla, (NULL)

---

### COSTOS

**COSTO** (NUMERIC)
- Costo en pesos argentinos (ARS)
- Rango: Variable según tipo de costo
- Siempre positivo (no hay valores negativos)

**COSTO_DOLAR** (NUMERIC)
- Mismo costo convertido a dólares (USD)
- Calculado al tipo de cambio del día

---

### INFORMACIÓN ADICIONAL

**DESCRIPCION** (NVARCHAR(MAX))
- Descripción detallada del concepto de costo
- Ej: "Durazno-Rich Lady-2016", "MALBEC ENTRADA ES"

**T2_CODIGO** (NVARCHAR(MAX))
- Código interno del cuadro (similar a CODIGO)
- Ej: LV0104, DR0305

---

## CONSULTAS COMUNES

### 1. Costo total de una finca en un mes
```sql
SELECT SUM(COSTO) as total
FROM costos_totales
WHERE FINCA LIKE '%SORRENDO%'
AND MES = 1
AND ANIO = 2026
AND CUADROS = 1
```

### 2. Costo total general (fincas + administración) en una temporada
```sql
SELECT SUM(COSTO) as total
FROM costos_totales
WHERE Temporada = 'Temporada 2025-2026'
```

### 3. Costos de administración/oficina/empaque
```sql
SELECT SUM(COSTO) as total_admin
FROM costos_totales
WHERE (FINCA IS NULL OR FINCA = '')
AND Temporada = 'Temporada 2025-2026'
```

### 4. Top 10 cuadros más costosos de una finca
```sql
SELECT TOP 10
    CODIGO,
    CULTIVO,
    Variedad,
    SUM(COSTO) as costo_total
FROM costos_totales
WHERE FINCA LIKE '%SORRENDO%'
AND Temporada = 'Temporada 2025-2026'
GROUP BY CODIGO, CULTIVO, Variedad
ORDER BY costo_total DESC
```

### 5. Desglose por categoría
```sql
SELECT 
    CATEGORIA,
    COUNT(*) as registros,
    SUM(COSTO) as total
FROM costos_totales
WHERE Temporada = 'Temporada 2025-2026'
GROUP BY CATEGORIA
ORDER BY total DESC
```

### 6. Variación mensual
```sql
SELECT 
    MES,
    SUM(COSTO) as total_mes
FROM costos_totales
WHERE FINCA LIKE '%SORRENDO%'
AND ANIO = 2026
GROUP BY MES
ORDER BY MES
```

### 7. Comparativa cultivos
```sql
SELECT 
    CULTIVO,
    Variedad,
    COUNT(DISTINCT CODIGO) as qty_cuadros,
    SUM(COSTO) as total
FROM costos_totales
WHERE CUADROS = 1
AND Temporada = 'Temporada 2025-2026'
GROUP BY CULTIVO, Variedad
ORDER BY total DESC
```

---

## CONSIDERACIONES IMPORTANTES

1. **Prorrateamiento:** Los costos de actividades (Libro de Actividades) están YA prorrateados a nivel cuadro en el ETL. NO reaplicar prorrateamiento.

2. **NULLs:** 
   - FINCA IS NULL = Costo de administración
   - CODIGO NULL = Costo de administración
   - Otros campos raramente son NULL

3. **Filtros recomendados:**
   - Siempre filtrar por Temporada si tiene sentido
   - Para fincas: usar LIKE para flexibilidad (FINCA LIKE '%SORRENDO%')
   - Para mes/año: usar MES y ANIO directamente (extraídos de FECHA)

4. **Conversión de moneda:** COSTO_DOLAR es orientativo. Los valores en ARS son los definitivos.

5. **Temporadas futuras:** La tabla será actualizada con "Temporada 2026-2027", etc.

---

## ÍNDICES DISPONIBLES
- idx_codigo (CODIGO)
- idx_fecha (FECHA)
- idx_finca (FINCA)
- idx_categoria (CATEGORIA)
- idx_tipo (TIPO)
- idx_fecha_codigo (FECHA, CODIGO)

Estos índices optimizan queries por estos campos.
