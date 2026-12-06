from decimal import Decimal, InvalidOperation

from modelos.detalle_venta import DetalleVenta
from modelos.producto import Producto


class Venta:

    METODOS_PAGO = (
        "Efectivo",
        "Tarjeta de débito",
        "Tarjeta de crédito",
        "Transferencia"
    )

    def __init__(self):

        self.__detalles = {}

        self.__descuento = Decimal("0.00")

        self.__efectivo = None

        self.__metodo_pago = "Efectivo"

        self.__estado = "Pendiente"

        self.__id = None

    @property
    def id(self):
        return self.__id

    @property
    def estado(self):
        return self.__estado

    @property
    def descuento(self):
        return self.__descuento

    @property
    def efectivo(self):
        return self.__efectivo

    @property
    def metodo_pago(self):
        return self.__metodo_pago

    def verificar_estado(self):

        if self.__estado != "Pendiente":

            raise ValueError(
                "La venta ya no puede modificarse"
            )

    def convertir_dinero(self, valor):

        try:

            numero = Decimal(str(valor))

            if not numero.is_finite() or numero < 0:
                raise ValueError("Importe inválido")

            redondeado = numero.quantize(
                Decimal("0.01")
            )

            if numero != redondeado:
                raise ValueError(
                    "Solo se permiten dos decimales"
                )

            return redondeado

        except (InvalidOperation, TypeError):

            raise ValueError(
                "Importe monetario inválido"
            )

    def agregar_producto(self, producto, cantidad=1):

        self.verificar_estado()

        if not isinstance(producto, Producto):

            raise TypeError(
                "Producto inválido"
            )

        if type(cantidad) is not int or cantidad <= 0:

            raise ValueError(
                "Cantidad inválida"
            )

        codigo = str(producto.codigo)

        if codigo in self.__detalles:

            self.__detalles[codigo].aumentar_cantidad(
                cantidad
            )

        else:

            self.__detalles[codigo] = DetalleVenta(
                producto,
                cantidad
            )

    def buscar_detalle(self, codigo):

        return self.__detalles.get(str(codigo))

    def eliminar_producto(self, codigo):

        self.verificar_estado()

        codigo = str(codigo)

        if codigo not in self.__detalles:

            raise ValueError(
                "El producto no está en el carrito"
            )

        del self.__detalles[codigo]

        self.ajustar_descuento()

    def actualizar_cantidad(self, codigo, cantidad):

        self.verificar_estado()

        detalle = self.buscar_detalle(codigo)

        if detalle is None:

            raise ValueError(
                "Producto no encontrado en el carrito"
            )

        if type(cantidad) is not int or cantidad < 0:
            raise ValueError("Cantidad inválida")

        if cantidad == 0:

            self.eliminar_producto(codigo)

        else:

            detalle.actualizar_cantidad(cantidad)

        self.ajustar_descuento()

    def ajustar_descuento(self):

        if self.__descuento > self.calcular_subtotal():

            self.__descuento = Decimal("0.00")

    def obtener_detalles(self):

        return list(self.__detalles.values())

    def carrito_vacio(self):

        return len(self.__detalles) == 0

    def total_productos(self):

        return len(self.__detalles)

    def total_unidades(self):

        return sum(
            detalle.cantidad
            for detalle in self.__detalles.values()
        )

    def calcular_subtotal(self):

        return sum(
            (
                detalle.calcular_subtotal()
                for detalle in self.__detalles.values()
            ),
            Decimal("0.00")
        )

    def aplicar_descuento(self, descuento):

        self.verificar_estado()

        descuento = self.convertir_dinero(descuento)

        if descuento > self.calcular_subtotal():

            raise ValueError(
                "El descuento supera el subtotal"
            )

        self.__descuento = descuento

    def calcular_total(self):

        return (
            self.calcular_subtotal()
            - self.__descuento
        )

    def establecer_metodo_pago(self, metodo):

        self.verificar_estado()

        if metodo not in self.METODOS_PAGO:

            raise ValueError(
                "Método de pago inválido"
            )

        self.__metodo_pago = metodo

        if metodo != "Efectivo":

            self.__efectivo = None

    def establecer_efectivo(self, efectivo):

        self.verificar_estado()

        if self.__metodo_pago != "Efectivo":

            raise ValueError(
                "El método de pago no es efectivo"
            )

        self.__efectivo = self.convertir_dinero(
            efectivo
        )

    def calcular_cambio(self):

        if self.__metodo_pago != "Efectivo":

            return Decimal("0.00")

        if self.__efectivo is None:

            raise ValueError(
                "Introduce el efectivo recibido"
            )

        if self.__efectivo < self.calcular_total():

            raise ValueError(
                "Efectivo insuficiente"
            )

        return (
            self.__efectivo
            - self.calcular_total()
        )

    def validar_venta(self):

        self.verificar_estado()

        if self.carrito_vacio():

            raise ValueError(
                "El carrito está vacío"
            )

        if self.__descuento > self.calcular_subtotal():

            raise ValueError(
                "Descuento inválido"
            )

        for detalle in self.__detalles.values():

            if not detalle.producto.disponible():

                raise ValueError(
                    "Producto no disponible"
                )

            if detalle.cantidad > detalle.producto.stock:

                raise ValueError(
                    "Existencias insuficientes"
                )

        if self.__metodo_pago == "Efectivo":

            self.calcular_cambio()

        return True

    def vaciar_carrito(self):

        self.verificar_estado()

        self.__detalles.clear()

        self.__descuento = Decimal("0.00")

        self.__efectivo = None

    def confirmar_venta(self, resultado):

        self.verificar_estado()

        if not resultado.get("exito"):

            raise ValueError(
                "La venta no fue confirmada"
            )

        self.__id = resultado["venta_id"]

        self.__estado = "Completada"

    def convertir_diccionario(self):

        self.validar_venta()

        return {
            "p_productos": [
                detalle.convertir_diccionario()
                for detalle in self.__detalles.values()
            ],

            "p_metodo_pago": self.__metodo_pago,

            "p_efectivo": (
                str(self.__efectivo)
                if self.__efectivo is not None
                else None
            ),

            "p_descuento": str(self.__descuento)
        }