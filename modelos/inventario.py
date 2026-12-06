
from decimal import Decimal
from modelos.producto import Producto


class Inventario:

    def __init__(self):
        self.__productos = {}

    def registrar_producto(self, producto):

        if not isinstance(producto, Producto):
            raise TypeError("Producto inválido")

        if producto.codigo in self.__productos:
            raise ValueError("El código ya existe")

        self.__productos[producto.codigo] = producto

    def buscar_producto(self, codigo):

        return self.__productos.get(str(codigo))

    def eliminar_producto(self, codigo):

        codigo = str(codigo)

        if codigo not in self.__productos:
            raise ValueError("Producto no encontrado")

        del self.__productos[codigo]

    def actualizar_producto(self, producto):

        if not isinstance(producto, Producto):
            raise TypeError("Producto inválido")

        if producto.codigo not in self.__productos:
            raise ValueError("Producto no encontrado")

        self.__productos[producto.codigo] = producto

    def obtener_productos(self):

        return list(self.__productos.values())

    def buscar_por_nombre(self, nombre):

        nombre = nombre.lower().strip()

        return [
            producto
            for producto in self.obtener_productos()
            if nombre in producto.nombre.lower()
        ]

    def filtrar_categoria(self, categoria):

        return [
            producto
            for producto in self.obtener_productos()
            if producto.categoria.lower() == categoria.lower()
        ]

    def obtener_categorias(self):

        return sorted({
            producto.categoria
            for producto in self.obtener_productos()
        })

    def entrada_stock(self, codigo, cantidad):

        producto = self.buscar_producto(codigo)

        if producto is None:
            raise ValueError("Producto no encontrado")

        producto.agregar_stock(cantidad)

    def salida_stock(self, codigo, cantidad):

        producto = self.buscar_producto(codigo)

        if producto is None:
            raise ValueError("Producto no encontrado")

        producto.retirar_stock(cantidad)

    def productos_stock_bajo(self):

        return [
            producto
            for producto in self.obtener_productos()
            if producto.stock_bajo()
        ]

    def productos_agotados(self):

        return [
            producto
            for producto in self.obtener_productos()
            if producto.stock == 0
        ]

    def productos_disponibles(self):

        return [
            producto
            for producto in self.obtener_productos()
            if producto.disponible()
        ]

    def total_productos(self):

        return len(self.__productos)

    def total_unidades(self):

        return sum(
            producto.stock
            for producto in self.obtener_productos()
        )

    def valor_total_inventario(self):

        return sum(
            (
                producto.valor_inventario()
                for producto in self.obtener_productos()
            ),
            Decimal("0.00")
        )

    def ganancia_potencial(self):

        return sum(
            (
                producto.calcular_ganancia() * producto.stock
                for producto in self.productos_disponibles()
            ),
            Decimal("0.00")
        )

    def obtener_resumen(self):

        return {
            "productos": self.total_productos(),
            "unidades": self.total_unidades(),
            "agotados": len(self.productos_agotados()),
            "stock_bajo": len(self.productos_stock_bajo()),
            "valor_inventario": self.valor_total_inventario(),
            "ganancia_potencial": self.ganancia_potencial()
        }
