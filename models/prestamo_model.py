from config import get_db_connection
from datetime import datetime

def crear_prestamos_desde_solicitud(id_solicitud, alumno_matricula):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT id_herramienta, cantidad
            FROM solicitud_detalle
            WHERE id_solicitud = %s
        """, (id_solicitud,))
        detalles = cursor.fetchall()

        for d in detalles:
            cursor.execute("""
                INSERT INTO prestamos 
                    (id_solicitud, alumno_matricula, id_herramienta, cantidad, fecha_entrega, estado)
                VALUES (%s, %s, %s, %s, %s, 'Activo')
            """, (id_solicitud, alumno_matricula, d['id_herramienta'], d['cantidad'], datetime.now()))
        conn.commit()
        return {"ok": True}
    except Exception as e:
        conn.rollback()
        return {"ok": False, "error": str(e)}
    finally:
        cursor.close()
        conn.close()


def obtener_prestamos_activos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            p.id_prestamo,
            p.id_solicitud,
            p.alumno_matricula,
            a.nombre_completo AS alumno_nombre,
            h.nombre AS herramienta_nombre,
            h.id_herramienta,
            p.cantidad,
            p.fecha_entrega,
            p.estado
        FROM prestamos p
        JOIN alumnos a ON p.alumno_matricula = a.matricula
        JOIN herramientas h ON p.id_herramienta = h.id_herramienta
        WHERE p.estado = 'Activo'
        ORDER BY p.fecha_entrega DESC
    """)
    prestamos = cursor.fetchall()
    cursor.close()
    conn.close()
    return prestamos


def obtener_prestamos_devueltos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            p.id_prestamo,
            p.alumno_matricula,
            a.nombre_completo AS alumno_nombre,
            h.nombre AS herramienta_nombre,
            p.cantidad,
            p.fecha_entrega,
            p.fecha_devolucion,
            p.estado
        FROM prestamos p
        JOIN alumnos a ON p.alumno_matricula = a.matricula
        JOIN herramientas h ON p.id_herramienta = h.id_herramienta
        WHERE p.estado IN ('Devuelto', 'Con daño')
        ORDER BY p.fecha_devolucion DESC
    """)
    prestamos = cursor.fetchall()
    cursor.close()
    conn.close()
    return prestamos


def devolver_prestamo(id_prestamo):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT id_herramienta, cantidad FROM prestamos
            WHERE id_prestamo = %s
        """, (id_prestamo,))
        prestamo = cursor.fetchone()

        cursor.execute("""
            UPDATE herramientas
            SET cantidad_disponible = cantidad_disponible + %s
            WHERE id_herramienta = %s
        """, (prestamo['cantidad'], prestamo['id_herramienta']))

        cursor.execute("""
            UPDATE prestamos
            SET estado = 'Devuelto', fecha_devolucion = %s
            WHERE id_prestamo = %s
        """, (datetime.now(), id_prestamo))

        conn.commit()
        return {"ok": True}
    except Exception as e:
        conn.rollback()
        return {"ok": False, "error": str(e)}
    finally:
        cursor.close()
        conn.close()


def obtener_historial_movimientos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            p.id_prestamo,
            p.id_solicitud,
            a.nombre_completo AS alumno,
            h.nombre AS herramienta,
            p.cantidad,
            p.estado,
            p.fecha_entrega,
            p.fecha_devolucion,
            s.laboratorista_usuario AS laboratorista
        FROM prestamos p
        JOIN alumnos a ON p.alumno_matricula = a.matricula
        JOIN herramientas h ON p.id_herramienta = h.id_herramienta
        JOIN solicitudes s ON p.id_solicitud = s.id_solicitud
        ORDER BY p.fecha_entrega DESC
    """)
    prestamos = cursor.fetchall()
    cursor.close()
    conn.close()

    historial = []
    for p in prestamos:
        # Registro de entrega
        historial.append({
            'tipo': 'Entrega',
            'id_prestamo': p['id_prestamo'], 
            'solicitud_id': p['id_solicitud'],
            'alumno': p['alumno'],
            'herramienta': p['herramienta'],
            'cantidad': p['cantidad'],
            'laboratorista': p['laboratorista'],
            'fecha': p['fecha_entrega']
        })
        # Registro de devolución si existe
        if p['fecha_devolucion']:
            historial.append({
                'tipo': 'Devolución',
                'id_prestamo': p['id_prestamo'], 
                'solicitud_id': p['id_solicitud'],
                'alumno': p['alumno'],
                'herramienta': p['herramienta'],
                'cantidad': p['cantidad'],
                'laboratorista': p['laboratorista'],
                'fecha': p['fecha_devolucion']
            })

    return sorted(historial, key=lambda x: x['fecha'] or datetime.min, reverse=True)