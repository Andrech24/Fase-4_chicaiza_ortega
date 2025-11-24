from flask import Flask, render_template, request, redirect, url_for
import pyodbc

app = Flask(__name__)

# 1. Función para conectarse a SQL Server
def get_connection():
    conn = pyodbc.connect(
        "DRIVER={ODBC Driver 17 for SQL Server};"
        "SERVER=ANDRES_CHICAIZA\\SQLEXPRESS;"  # Cambia SQLEXPRESS si tu instancia es diferente
        "DATABASE=ParroquiaDB;"
        "Trusted_Connection=yes;"
    )
    return conn


# 2. Ruta principal: redirige a la lista de catequizandos
@app.route("/")
def index():
    return redirect(url_for("listar_catequizandos"))


# 3. LISTAR catequizandos (READ)
@app.route("/catequizandos")
def listar_catequizandos():
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("""
        SELECT catequizando_id, nombre, apellido, fecha_nacimiento, sexo, telefono, email, documento_identidad
        FROM Catequizando
    """)
    catequizandos = cursor.fetchall()
    conn.close()
    return render_template("catequizandos_list.html", catequizandos=catequizandos)


# 4. CREAR catequizando (CREATE)
@app.route("/catequizandos/nuevo", methods=["GET", "POST"])
def crear_catequizando():
    if request.method == "POST":
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        fecha_nacimiento = request.form["fecha_nacimiento"]  # formato: YYYY-MM-DD
        sexo = request.form["sexo"]
        telefono = request.form["telefono"]
        email = request.form["email"]
        documento_identidad = request.form["documento_identidad"]

        conn = get_connection()
        cursor = conn.cursor()
        cursor.execute("""
            INSERT INTO Catequizando (nombre, apellido, fecha_nacimiento, sexo, telefono, email, documento_identidad)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (nombre, apellido, fecha_nacimiento, sexo, telefono, email, documento_identidad))
        conn.commit()
        conn.close()

        return redirect(url_for("listar_catequizandos"))

    # Si es GET, muestra el formulario vacío
    return render_template("catequizandos_form.html", catequizando=None, modo="crear")


# 5. EDITAR catequizando (UPDATE)
@app.route("/catequizandos/editar/<int:catequizando_id>", methods=["GET", "POST"])
def editar_catequizando(catequizandos=None, catequizando_id=None):
    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":
        nombre = request.form["nombre"]
        apellido = request.form["apellido"]
        fecha_nacimiento = request.form["fecha_nacimiento"]
        sexo = request.form["sexo"]
        telefono = request.form["telefono"]
        email = request.form["email"]
        documento_identidad = request.form["documento_identidad"]

        cursor.execute("""
            UPDATE Catequizando
            SET nombre = ?, apellido = ?, fecha_nacimiento = ?, sexo = ?, telefono = ?, email = ?, documento_identidad = ?
            WHERE catequizando_id = ?
        """, (nombre, apellido, fecha_nacimiento, sexo, telefono, email, documento_identidad, catequizando_id))
        conn.commit()
        conn.close()

        return redirect(url_for("listar_catequizandos"))

    # Si es GET, cargamos los datos existentes
    cursor.execute("""
        SELECT catequizando_id, nombre, apellido, fecha_nacimiento, sexo, telefono, email, documento_identidad
        FROM Catequizando
        WHERE catequizando_id = ?
    """, catequizando_id)
    catequizando = cursor.fetchone()
    conn.close()

    return render_template("catequizandos_form.html", catequizandos=None, catequizando=catequizando, modo="editar")


# 6. ELIMINAR catequizando (DELETE)
@app.route("/catequizandos/eliminar/<int:catequizando_id>", methods=["POST"])
def eliminar_catequizando(catequizando_id):
    conn = get_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM Catequizando WHERE catequizando_id = ?", catequizando_id)
    conn.commit()
    conn.close()
    return redirect(url_for("listar_catequizandos"))


if __name__ == "__main__":
    app.run(debug=True)
