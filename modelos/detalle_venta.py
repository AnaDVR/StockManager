from decimal import Decimal
from modelos.producto import Producto


class DetalleVenta:

    def __init__(self, producto, cantidad):

        if not isinstance(producto, Producto):
            raise TypeError("Producto inválido")

        self.__producto = producto
        self.__precio_unitario = Decimal(str(producto.precio))

        self.__cantidad = 0

        self.actualizar_cantidad(cantidad)

    @property
    def producto(self):
        return self.__producto

    @property
    def cantidad(self):
        return self.__cantidad

    @property
    def precio_unitario(self):
        return self.__precio_unitario

    def actualizar_cantidad(self, cantidad):

        if type(cantidad) is not int or cantidad <= 0:

            raise ValueError(
                "La cantidad debe ser un entero positivo"
            )

        if cantidad > self.__producto.stock:

            raise ValueError(
                "Existencias insuficientes"
            )

        if not self.__producto.disponible():

            raise ValueError(
                "El producto no está disponible"
            )

        self.__cantidad = cantidad

    def aumentar_cantidad(self, cantidad=1):

        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("Cantidad inválida")

        self.actualizar_cantidad(
            self.__cantidad + cantidad
        )

    def disminuir_cantidad(self, cantidad=1):

        if type(cantidad) is not int or cantidad <= 0:
            raise ValueError("Cantidad inválida")

        self.actualizar_cantidad(
            self.__cantidad - cantidad
        )

    def calcular_subtotal(self):

        return (
            self.__precio_unitario * self.__cantidad
        ).quantize(Decimal("0.01"))

    def convertir_diccionario(self):

        return {
            "codigo": self.__producto.codigo,
            "cantidad": self.__cantidad
        }