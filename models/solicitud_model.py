from config import get_db_connection
from datetime import datetime

def crear_solicitud(alumno_matricula, grupo, fecha_solicitud, herramientas):
    """
    Crea una nueva solicitud con sus detalles
    herramientas: lista de diccionarios [{'id': 1, 'cantidad': 2}, ...]
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Insertar solicitud principal
        cursor.execute("""
            INSERT INTO solicitudes (alumno_matricula, grupo, fecha_solicitud, estado)
            VALUES (%s, %s, %s, 'Pendiente')
        """, (alumno_matricula, grupo, fecha_solicitud))
        
        id_solicitud = cursor.lastrowid
        
        # Insertar detalles de la solicitud
        for herramienta in herramientas:
            cursor.execute("""
                INSERT INTO solicitud_detalle (id_solicitud, id_herramienta, cantidad)
                VALUES (%s, %s, %s)
            """, (id_solicitud, herramienta['id'], herramienta['cantidad']))
            
            # Reducir cantidad disponible de la herramienta
            cursor.execute("""
                UPDATE herramientas 
                SET cantidad_disponible = cantidad_disponible - %s
                WHERE id_herramienta = %s
            """, (herramienta['cantidad'], herramienta['id']))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"ok": True, "id_solicitud": id_solicitud}
        
    except Exception as e:
        return {"ok": False, "error": str(e)}


def obtener_solicitudes_alumno(matricula):
    """Obtiene todas las solicitudes de un alumno"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                s.id_solicitud,
                s.grupo,
                s.fecha_solicitud,
                s.estado,
                s.comentarios,
                s.fecha_validacion,
                s.laboratorista_usuario,
                l.nombre_completo AS laboratorista_nombre,
                GROUP_CONCAT(CONCAT(h.nombre, ' (', sd.cantidad, ')') SEPARATOR ', ') as herramientas
            FROM solicitudes s
            LEFT JOIN solicitud_detalle sd ON s.id_solicitud = sd.id_solicitud
            LEFT JOIN herramientas h ON sd.id_herramienta = h.id_herramienta
            LEFT JOIN laboratoristas l ON s.laboratorista_usuario = l.usuario
            WHERE s.alumno_matricula = %s
            GROUP BY s.id_solicitud
            ORDER BY s.fecha_solicitud DESC
        """, (matricula,))
        
        solicitudes = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return solicitudes
        
    except Exception as e:
        print(f"Error: {e}")
        return []

def obtener_solicitudes_pendientes():
    """Obtiene todas las solicitudes pendientes para el laboratorista"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT 
                s.id_solicitud,
                s.alumno_matricula,
                a.nombre_completo as alumno_nombre,
                s.grupo,
                s.fecha_solicitud,
                s.estado,
                GROUP_CONCAT(CONCAT(h.nombre, ' (', sd.cantidad, ')') SEPARATOR ', ') as herramientas
            FROM solicitudes s
            INNER JOIN alumnos a ON s.alumno_matricula = a.matricula
            LEFT JOIN solicitud_detalle sd ON s.id_solicitud = sd.id_solicitud
            LEFT JOIN herramientas h ON sd.id_herramienta = h.id_herramienta
            WHERE s.estado = 'Pendiente'
            GROUP BY s.id_solicitud
            ORDER BY s.fecha_solicitud ASC
        """)
        
        solicitudes = cursor.fetchall()
        cursor.close()
        conn.close()
        
        return solicitudes
        
    except Exception as e:
        print(f"Error: {e}")
        return []


def validar_solicitud(id_solicitud, estado, laboratorista_usuario, comentarios=None):
    """
    Aprueba o rechaza una solicitud
    estado: 'Aprobada' o 'Rechazada'
    """
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Si se rechaza, devolver cantidades al inventario
        if estado == 'Rechazada':
            cursor.execute("""
                UPDATE herramientas h
                INNER JOIN solicitud_detalle sd ON h.id_herramienta = sd.id_herramienta
                SET h.cantidad_disponible = h.cantidad_disponible + sd.cantidad
                WHERE sd.id_solicitud = %s
            """, (id_solicitud,))
        
        # Actualizar solicitud
        cursor.execute("""
            UPDATE solicitudes
            SET estado = %s,
                laboratorista_usuario = %s,
                fecha_validacion = %s,
                comentarios = %s
            WHERE id_solicitud = %s
        """, (estado, laboratorista_usuario, datetime.now(), comentarios, id_solicitud))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"ok": True}
        
    except Exception as e:
        return {"ok": False, "error": str(e)}


def obtener_detalle_solicitud(id_solicitud):
    """Obtiene el detalle completo de una solicitud"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        # Información general
        cursor.execute("""
            SELECT 
                s.*,
                a.nombre_completo as alumno_nombre,
                a.correo as alumno_correo
            FROM solicitudes s
            INNER JOIN alumnos a ON s.alumno_matricula = a.matricula
            WHERE s.id_solicitud = %s
        """, (id_solicitud,))
        
        solicitud = cursor.fetchone()
        
        # Detalles de herramientas
        cursor.execute("""
            SELECT 
                sd.*,
                h.nombre as herramienta_nombre,
                h.codigo as herramienta_codigo
            FROM solicitud_detalle sd
            INNER JOIN herramientas h ON sd.id_herramienta = h.id_herramienta
            WHERE sd.id_solicitud = %s
        """, (id_solicitud,))
        
        detalles = cursor.fetchall()
        
        cursor.close()
        conn.close()
        
        return {"solicitud": solicitud, "detalles": detalles}
        
    except Exception as e:
        print(f"Error: {e}")
        return None


def contar_solicitudes_por_estado():
    """Cuenta solicitudes por estado para el dashboard"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        
        cursor.execute("""
            SELECT estado, COUNT(*) as total
            FROM solicitudes
            GROUP BY estado
        """)
        
        resultados = cursor.fetchall()
        cursor.close()
        conn.close()
        
        # Convertir a diccionario
        conteo = {
            'Pendiente': 0,
            'Aprobada': 0,
            'Rechazada': 0,
            'Entregada': 0,
            'Devuelta': 0
        }
        
        for row in resultados:
            conteo[row['estado']] = row['total']
        
        return conteo
        
    except Exception as e:
        print(f"Error: {e}")
        return {}


def marcar_como_entregada(id_solicitud):
    """Marca una solicitud como entregada"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        cursor.execute("""
            UPDATE solicitudes
            SET estado = 'Entregada'
            WHERE id_solicitud = %s AND estado = 'Aprobada'
        """, (id_solicitud,))
        
        cursor.execute("""
            UPDATE solicitud_detalle
            SET fecha_entrega = %s
            WHERE id_solicitud = %s
        """, (datetime.now(), id_solicitud))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"ok": True}
        
    except Exception as e:
        return {"ok": False, "error": str(e)}


def marcar_como_devuelta(id_solicitud):
    """Marca una solicitud como devuelta y restaura inventario"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        
        # Restaurar cantidades al inventario
        cursor.execute("""
            UPDATE herramientas h
            INNER JOIN solicitud_detalle sd ON h.id_herramienta = sd.id_herramienta
            SET h.cantidad_disponible = h.cantidad_disponible + sd.cantidad
            WHERE sd.id_solicitud = %s
        """, (id_solicitud,))
        
        # Actualizar estado
        cursor.execute("""
            UPDATE solicitudes
            SET estado = 'Devuelta'
            WHERE id_solicitud = %s AND estado = 'Entregada'
        """, (id_solicitud,))
        
        cursor.execute("""
            UPDATE solicitud_detalle
            SET fecha_devolucion = %s
            WHERE id_solicitud = %s
        """, (datetime.now(), id_solicitud))
        
        conn.commit()
        cursor.close()
        conn.close()
        
        return {"ok": True}
        
    except Exception as e:
        return {"ok": False, "error": str(e)}
    

def obtener_solicitudes_aprobadas():
    try:
        conn = get_db_connection()
        cursor = conn.cursor(dictionary=True)
        cursor.execute("""
            SELECT 
                s.id_solicitud,
                s.alumno_matricula,
                a.nombre_completo as alumno_nombre,
                s.grupo,
                s.fecha_solicitud,
                s.fecha_validacion,
                s.laboratorista_usuario,
                s.estado,
                GROUP_CONCAT(CONCAT(h.nombre, ' (', sd.cantidad, ')') SEPARATOR ', ') as herramientas
            FROM solicitudes s
            INNER JOIN alumnos a ON s.alumno_matricula = a.matricula
            LEFT JOIN solicitud_detalle sd ON s.id_solicitud = sd.id_solicitud
            LEFT JOIN herramientas h ON sd.id_herramienta = h.id_herramienta
            WHERE s.estado = 'Aprobada'
            GROUP BY s.id_solicitud
            ORDER BY s.fecha_validacion DESC
        """)
        aprobadas = cursor.fetchall()
        cursor.close()
        conn.close()
        return aprobadas
    except Exception as e:
        print(f"Error: {e}")
        return []