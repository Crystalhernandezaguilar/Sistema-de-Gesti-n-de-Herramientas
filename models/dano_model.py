from config import get_db_connection

def registrar_dano(id_prestamo, alumno_matricula, descripcion, costo):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute("""
            SELECT id_herramienta, cantidad FROM prestamos
            WHERE id_prestamo = %s
        """, (id_prestamo,))
        prestamo = cursor.fetchone()

        cursor.execute("""
            INSERT INTO danos (id_prestamo, alumno_matricula, descripcion, costo)
            VALUES (%s, %s, %s, %s)
        """, (id_prestamo, alumno_matricula, descripcion, costo))

        id_dano = cursor.lastrowid

        cursor.execute("""
            UPDATE prestamos SET estado = 'Con daño', fecha_devolucion = NOW()
            WHERE id_prestamo = %s
        """, (id_prestamo,))

        cursor.execute("""
            UPDATE herramientas
            SET cantidad_disponible = cantidad_disponible + %s
            WHERE id_herramienta = %s
        """, (prestamo['cantidad'], prestamo['id_herramienta']))

        conn.commit()
        return {"ok": True, "id_dano": id_dano}
    except Exception as e:
        conn.rollback()
        return {"ok": False, "error": str(e)}
    finally:
        cursor.close()
        conn.close()


def obtener_danos_alumno(alumno_matricula):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            d.id_dano,
            d.descripcion,
            d.costo,
            d.estado_pago,
            d.fecha_registro,
            h.nombre AS herramienta_nombre,
            p.id_prestamo,
            p.id_solicitud
        FROM danos d
        JOIN prestamos p ON d.id_prestamo = p.id_prestamo
        JOIN herramientas h ON p.id_herramienta = h.id_herramienta
        WHERE d.alumno_matricula = %s AND d.estado_pago = 'Pendiente'
        ORDER BY d.fecha_registro DESC
    """, (alumno_matricula,))
    danos = cursor.fetchall()
    cursor.close()
    conn.close()
    return danos


def obtener_todos_danos():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("""
        SELECT 
            d.id_dano,
            d.descripcion,
            d.costo,
            d.estado_pago,
            d.fecha_registro,
            d.alumno_matricula,
            a.nombre_completo AS alumno_nombre,
            h.nombre AS herramienta_nombre,
            p.id_prestamo
        FROM danos d
        JOIN prestamos p ON d.id_prestamo = p.id_prestamo
        JOIN herramientas h ON p.id_herramienta = h.id_herramienta
        JOIN alumnos a ON d.alumno_matricula = a.matricula
        ORDER BY d.fecha_registro DESC
    """)
    danos = cursor.fetchall()
    cursor.close()
    conn.close()
    return danos


def marcar_dano_pagado(id_dano):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("""
            UPDATE danos SET estado_pago = 'Pagado'
            WHERE id_dano = %s
        """, (id_dano,))
        conn.commit()
        return {"ok": True}
    except Exception as e:
        conn.rollback()
        return {"ok": False, "error": str(e)}
    finally:
        cursor.close()
        conn.close()