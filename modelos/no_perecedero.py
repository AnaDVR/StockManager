
from modelos.producto import Producto


class ProductoNoPerecedero(Producto):

    def __init__(
        self,
        codigo,
        nombre,
        categoria,
        costo,
        precio,
        stock,
        stock_minimo=5
    ):

        super().__init__(
            codigo,
            nombre,
            categoria,
            costo,
            precio,
            stock,
            stock_minimo
        )

    def disponible(self):
        return self.stock > 0

    def obtener_tipo(self):
        return "No perecedero"

    def convertir_diccionario(self):

        datos = super().convertir_diccionario()

        datos["fecha_caducidad"] = None

        return datos
