
from modelos.usuario import Usuario


class Administrador(Usuario):

    def __init__(self, id_usuario, nombre, correo):
        super().__init__(id_usuario, nombre, correo)

    def obtener_rol(self):
        return "Administrador"

    def obtener_permisos(self):
        return [
            "ver_inicio",
            "ver_productos",
            "crear_productos",
            "editar_productos",
            "eliminar_productos",
            "ver_inventario",
            "modificar_inventario",
            "registrar_ventas",
            "cancelar_ventas",
            "ver_historial",
            "ver_reportes",
            "ver_ganancias",
            "gestionar_proveedores",
            "gestionar_clientes",
            "gestionar_usuarios"
        ]
