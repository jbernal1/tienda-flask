from flask import Flask, jsonify, render_template, request
from flask_mysqldb import MySQL

app = Flask(__name__)
mysql = MySQL(app)

#Conexion a la BD tienda_db
app.config['MYSQL_HOST'] = "localhost"
app.config['MYSQL_USER'] = "root"
app.config['MYSQL_PASSWORD'] = ""
app.config['MYSQL_DB'] = "tienda_db"
app.config['MYSQL_PORT'] = 3307

@app.route('/')
def inicio():
    return render_template("index.html")
    #return "Servidor ejecutandose!!! 😎"
    
@app.route('/test')
def test():
    cursor =mysql.connection.cursor()
    sql = "SELECT 1"
    cursor.execute(sql)
    cursor.close()
    return "conexion exitosa!"


#GET
@app.route('/categorias', methods=['GET'])
def listar_categorias():
    cursor = mysql.connection.cursor()
    sql = "select id, nombre from categoria"
    cursor.execute(sql)
    datos = cursor.fetchall()

    categorias = []
    for fila in datos:
        categorias.append(
            {
                "id": fila[0],
                "nombre":fila[1]
            }
        )
    cursor.close()
    return jsonify(categorias)

@app.route('/productos', methods=['GET'])
def lista_productos():
    cursor = mysql.connection.cursor()
    sql = "select id, nombre, precio, stock, categoria_id from producto"
    cursor.execute(sql)
    datos = cursor.fetchall()

    productos = []
    for fila in datos:
        productos.append(
            {
                "id": fila[0],
                "nombre": fila[1],
                "precio": fila[2],
                "stock": fila[3],
                "categoria_id": fila[4]
            }
        )
    cursor.close()
    return jsonify(productos)

@app.route('/productos_categoria', methods=['GET'])
def productos_con_categoria():
    cursor = mysql.connection.cursor()
    sql = "select p.id, p.nombre, p.precio, p.stock, c.nombre from producto p join categoria c on p.categoria_id = c.id"
    cursor.execute(sql)
    datos = cursor.fetchall()

    productos = []
    for filas in datos:
        productos.append({
            "id" : filas[0],
            "nombre": filas[1],
            "precio": filas[2],
            "stock": filas[3],
            "categoria": filas[4]
        })
    cursor.close()
    return jsonify(productos)

@app.route('/productos/categoria/<int:id_categoria>', methods=['GET'])
def productos_por_categoria(id_categoria):
    cursor = mysql.connection.cursor()
    sql = """select p.id, p.nombre, p.precio, p.stock, c.nombre
             from producto p 
             join categoria c on p.categoria_id = c.id
             where c.id = %s"""
    cursor.execute(sql,(id_categoria,))
    datos = cursor.fetchall()

    productos = []
    for filas in datos:
        productos.append(
            {
                "id" : filas[0],
                "nombre": filas[1],
                "precio": filas[2],
                "stock": filas[3],
                "categoria": filas[4]
            }
        )
    cursor.close()
    return jsonify(productos)
    
#1 GET /productos/<id>

@app.route('/productos/<int:id>', methods=['GET'])
def obtener_producto(id):
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre, precio, stock, categoria_id FROM producto WHERE id = %s"
    cursor.execute(sql, (id,))
    dato = cursor.fetchone()

    producto = {}
    if dato:
        producto = {
            "id": dato[0],
            "nombre": dato[1],
            "precio": dato[2],
            "stock": dato[3],
            "categoria_id": dato[4]
        }

    cursor.close()
    return jsonify(producto)

#2 POST /productos

@app.route('/productos', methods=['POST'])
def insertar_producto():
    data = request.get_json()

    nombre = data['nombre']
    precio = data['precio']
    stock = data['stock']
    categoria_id = data['categoria_id']

    cursor = mysql.connection.cursor()
    sql = """INSERT INTO producto (nombre, precio, stock, categoria_id)
             VALUES (%s, %s, %s, %s)"""
    
    cursor.execute(sql, (nombre, precio, stock, categoria_id))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Producto insertado correctamente"})

#3 POST /categorias

@app.route('/categorias', methods=['POST'])
def insertar_categoria():
    data = request.get_json()
    nombre = data['nombre']

    cursor = mysql.connection.cursor()
    sql = "INSERT INTO categoria (nombre) VALUES (%s)"
    cursor.execute(sql, (nombre,))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Categoría insertada"})

#producto_mas_caro
@app.route('/producto_mas_caro', methods=['GET'])
def producto_mas_caro():
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre, precio, stock FROM producto ORDER BY precio DESC LIMIT 1"
    cursor.execute(sql)
    dato = cursor.fetchone()

    producto = {}
    if dato:
        producto = {
            "id": dato[0],
            "nombre": dato[1],
            "precio": dato[2],
            "stock": dato[3]
        }

    cursor.close()
    return jsonify(producto)

#producto_poco_stock
@app.route('/producto_poco_stock', methods=['GET'])
def producto_poco_stock():
    cursor = mysql.connection.cursor()
    sql = "SELECT id, nombre, precio, stock FROM producto ORDER BY stock ASC LIMIT 1"
    cursor.execute(sql)
    dato = cursor.fetchone()

    producto = {}
    if dato:
        producto = {
            "id": dato[0],
            "nombre": dato[1],
            "precio": dato[2],
            "stock": dato[3]
        }

    cursor.close()
    return jsonify(producto)

#productos_por_categoria
@app.route('/productos_por_categoria', methods=['GET'])
def cantidad_productos_categoria():
    cursor = mysql.connection.cursor()
    sql = """
        SELECT c.nombre, COUNT(p.id) 
        FROM categoria c 
        LEFT JOIN producto p ON c.id = p.categoria_id
        GROUP BY c.nombre
    """
    cursor.execute(sql)
    datos = cursor.fetchall()

    resultado = []
    for fila in datos:
        resultado.append({
            "categoria": fila[0],
            "cantidad": fila[1]
        })

    cursor.close()
    return jsonify(resultado)

if __name__ == '__main__':
    app.run(debug=True)