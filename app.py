from flask import Flask, render_template, request, redirect
import sqlite3
import os
import time

app = Flask(__name__)


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_FOLDER = os.path.join(BASE_DIR, "static", "uploads")
app.config["UPLOAD_FOLDER"] = UPLOAD_FOLDER

if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

# CONEXIÓN DB
def conectar():
    conn = sqlite3.connect("propiedades.db")
    conn.row_factory = sqlite3.Row
    return conn

#  CREAR TABLA AUTOMÁTICAMENTE
def crear_tabla():
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS propiedades (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        titulo TEXT,
        ciudad TEXT,
        precio INTEGER,
        imagen TEXT
    )
    """)

    conn.commit()
    conn.close()

crear_tabla()

#  DASHBOARD
@app.route("/")
def dashboard():
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute("SELECT * FROM propiedades")
    datos = cursor.fetchall()
    conn.close()

    return render_template("dashboard.html", propiedades=datos)

#  AGREGAR PROPIEDAD
@app.route("/agregar", methods=["GET", "POST"])
def agregar():
    if request.method == "POST":
        titulo = request.form["titulo"]
        ciudad = request.form["ciudad"]
        precio = request.form["precio"]

        imagen = request.files["imagen"]

        if imagen and imagen.filename != "":
            nombre_imagen = str(int(time.time())) + "_" + imagen.filename
            ruta = os.path.join(app.config["UPLOAD_FOLDER"], nombre_imagen)

            print("Guardando en:", ruta)  

            imagen.save(ruta)
        else:
            nombre_imagen = None

        conn = conectar()
        cursor = conn.cursor()

        cursor.execute(
            "INSERT INTO propiedades (titulo, ciudad, precio, imagen) VALUES (?, ?, ?, ?)",
            (titulo, ciudad, precio, nombre_imagen)
        )

        conn.commit()
        conn.close()

        return redirect("/")

    return render_template("agregar.html")



if __name__ == "__main__":
    app.run(debug=True)