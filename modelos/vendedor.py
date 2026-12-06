from modelos.usuario import Usuario


class Vendedor(Usuario):

    def __init__(self, id_usuario, nombre, correo):

        super().__init__(
            id_usuario,
            nombre,
            correo
        )

    def obtener_rol(self):

        return "Vendedor"

    def obtener_permisos(self):

        return [
            "ver_inicio",
            "ver_productos",
            "ver_inventario",
            "registrar_ventas",
            "ver_historial"
        ]