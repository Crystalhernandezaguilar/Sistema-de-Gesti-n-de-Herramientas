# models/herramienta_model.py
import pandas as pd
from config import get_db_connection


# ==================================================================
#  FUNCIONES SUELTAS (compatibles con el import de app.py)
# ==================================================================

def obtener_herramientas():
    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM herramientas ORDER BY nombre")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def obtener_herramientas_disponibles():
    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM herramientas
        WHERE cantidad_disponible > 0
        ORDER BY nombre
    """)
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


def agregar_herramienta(codigo, nombre, descripcion, categoria, cantidad_total):
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO herramientas
                (codigo_inventario, nombre, descripcion, categoria,
                 cantidad_total, cantidad_disponible)
            VALUES (%s, %s, %s, %s, %s, %s)
        """, (codigo, nombre, descripcion, categoria, cantidad_total, cantidad_total))
        
        id_herramienta = cursor.lastrowid
        
        # Generar piezas individuales con número de serie automático
        for i in range(1, cantidad_total + 1):
            numero_serie = f"{codigo}-{str(i).zfill(3)}" 
            cursor.execute("""
                INSERT INTO piezas_herramienta (id_herramienta, numero_serie, estado)
                VALUES (%s, %s, 'disponible')
            """, (id_herramienta, numero_serie))
        
        conn.commit()
        cursor.close()
        conn.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def editar_herramienta(id_herramienta, codigo, nombre, descripcion, categoria, cantidad_total):
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            SELECT cantidad_total, cantidad_disponible FROM herramientas
            WHERE id_herramienta = %s
        """, (id_herramienta,))
        actual = cursor.fetchone()
        if actual:
            diff = cantidad_total - actual[0]
            nueva_disponible = max(0, actual[1] + diff)
        else:
            nueva_disponible = cantidad_total

        cursor.execute("""
            UPDATE herramientas
            SET codigo_inventario   = %s,
                nombre              = %s,
                descripcion         = %s,
                categoria           = %s,
                cantidad_total      = %s,
                cantidad_disponible = %s
            WHERE id_herramienta = %s
        """, (codigo, nombre, descripcion, categoria, cantidad_total, nueva_disponible, id_herramienta))
        conn.commit()
        cursor.close()
        conn.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def eliminar_herramienta(id_herramienta):
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("DELETE FROM herramientas WHERE id_herramienta = %s", (id_herramienta,))
        conn.commit()
        cursor.close()
        conn.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}

def dar_baja_pieza(id_pieza, motivo):
    try:
        conn   = get_db_connection()
        cursor = conn.cursor()
        
        # Marcar la pieza como baja
        cursor.execute("""
            UPDATE piezas_herramienta
            SET estado = 'baja',
                motivo_baja = %s,
                fecha_baja = NOW()
            WHERE id_pieza = %s AND estado = 'disponible'
        """, (motivo, id_pieza))
        
        if cursor.rowcount == 0:
            return {"ok": False, "error": "Pieza no encontrada o no disponible para dar de baja"}
        
        # Obtener id_herramienta para actualizar el conteo
        cursor.execute("SELECT id_herramienta FROM piezas_herramienta WHERE id_pieza = %s", (id_pieza,))
        row = cursor.fetchone()
        id_herramienta = row[0]
        
        # Recalcular cantidad_disponible
        cursor.execute("""
            UPDATE herramientas h
            SET cantidad_disponible = (
                SELECT COUNT(*) FROM piezas_herramienta
                WHERE id_herramienta = %s AND estado = 'disponible'
            )
            WHERE id_herramienta = %s
        """, (id_herramienta, id_herramienta))
        
        conn.commit()
        cursor.close()
        conn.close()
        return {"ok": True}
    except Exception as e:
        return {"ok": False, "error": str(e)}


def obtener_piezas_por_herramienta(id_herramienta):
    conn   = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT * FROM piezas_herramienta
        WHERE id_herramienta = %s
        ORDER BY numero_serie
    """, (id_herramienta,))
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return rows


# ==================================================================
#  CLASE HerramientaModel (usada por herramientas_controller.py)
# ==================================================================

class HerramientaModel:

    COLUMNAS_REQUERIDAS = ["codigo_inventario", "nombre", "cantidad_total"]

    @staticmethod
    def obtener_todas():
        return obtener_herramientas()

    @staticmethod
    def agregar(codigo, nombre, descripcion, categoria, cantidad):
        return agregar_herramienta(codigo, nombre, descripcion, categoria, int(cantidad or 0))

    @staticmethod
    def editar(id_herramienta, codigo, nombre, descripcion, categoria, cantidad):
        return editar_herramienta(int(id_herramienta), codigo, nombre, descripcion, categoria, int(cantidad or 0))

    @staticmethod
    def eliminar(id_herramienta):
        return eliminar_herramienta(int(id_herramienta))

    @staticmethod
    def importar_desde_excel(filepath):
        try:
            df = pd.read_excel(filepath, dtype=str)
        except Exception as e:
            return {"ok": False, "mensaje": f"No se pudo leer el Excel: {str(e)}"}

        df.columns = [c.strip().lower().replace(" ", "_") for c in df.columns]

        faltantes = [c for c in HerramientaModel.COLUMNAS_REQUERIDAS if c not in df.columns]
        if faltantes:
            return {
                "ok": False,
                "mensaje": (
                    f"El Excel no tiene las columnas requeridas: {', '.join(faltantes)}. "
                    f"La primera fila debe tener: codigo_inventario | nombre | cantidad_total"
                )
            }

        df = df.where(pd.notnull(df), None)

        insertados, omitidos, errores = 0, 0, []
        conn   = get_db_connection()
        cursor = conn.cursor()

        for idx, row in df.iterrows():
            fila_num = idx + 2

            if not row.get("codigo_inventario") or not row.get("nombre"):
                omitidos += 1
                errores.append(f"Fila {fila_num}: codigo_inventario o nombre vacios, se omitio.")
                continue

            codigo      = str(row["codigo_inventario"]).strip()
            nombre      = str(row["nombre"]).strip()
            descripcion = row.get("descripcion")
            categoria   = row.get("categoria")
            cantidad    = HerramientaModel._parse_int(row.get("cantidad_total"), 1)

            try:
                cursor.execute("""
                    INSERT INTO herramientas
                        (codigo_inventario, nombre, descripcion, categoria,
                         cantidad_total, cantidad_disponible)
                    VALUES (%s, %s, %s, %s, %s, %s)
                    ON DUPLICATE KEY UPDATE
                        nombre              = VALUES(nombre),
                        descripcion         = VALUES(descripcion),
                        categoria           = VALUES(categoria),
                        cantidad_total      = VALUES(cantidad_total),
                        cantidad_disponible = VALUES(cantidad_disponible)
                """, (codigo, nombre, descripcion, categoria, cantidad, cantidad))
                insertados += 1
            except Exception as e:
                omitidos += 1
                errores.append(f"Fila {fila_num} (codigo={codigo}): {str(e)}")

        conn.commit()
        cursor.close()
        conn.close()

        return {
            "ok": True,
            "insertados":  insertados,
            "omitidos":    omitidos,
            "errores":     errores,
            "total_filas": len(df)
        }

    @staticmethod
    def _parse_int(valor, default=1):
        try:
            return int(float(str(valor).replace(",", ".")))
        except (ValueError, TypeError):
            return default