
from abc import ABC, abstractmethod
from decimal import Decimal


class Producto(ABC):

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
        self.__codigo = str(codigo).strip()
        self.nombre = nombre
        self.categoria = categoria
        self.costo = costo
        self.precio = precio
        self.stock = stock
        self.stock_minimo = stock_minimo

        if not self.__codigo:
            raise ValueError("El código es obligatorio")

    @property
    def codigo(self):
        return self.__codigo

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, valor):
        if not str(valor).strip():
            raise ValueError("El nombre es obligatorio")

        self.__nombre = str(valor).strip()

    @property
    def categoria(self):
        return self.__categoria

    @categoria.setter
    def categoria(self, valor):
        self.__categoria = str(valor).strip()

    @property
    def costo(self):
        return self.__costo

    @costo.setter
    def costo(self, valor):
        valor = Decimal(str(valor))

        if not valor.is_finite() or valor < 0:
            raise ValueError("Costo inválido")

        self.__costo = valor.quantize(Decimal("0.01"))

    @property
    def precio(self):
        return self.__precio

    @precio.setter
    def precio(self, valor):
        valor = Decimal(str(valor))

        if not valor.is_finite() or valor <= 0:
            raise ValueError("El precio debe ser mayor a cero")

        self.__precio = valor.quantize(Decimal("0.01"))

    @property
    def stock(self):
        return self.__stock

    @stock.setter
    def stock(self, valor):
        valor = int(valor)

        if valor < 0:
            raise ValueError("El stock no puede ser negativo")

        self.__stock = valor

    @property
    def stock_minimo(self):
        return self.__stock_minimo

    @stock_minimo.setter
    def stock_minimo(self, valor):
        valor = int(valor)

        if valor < 0:
            raise ValueError("Stock mínimo inválido")

        self.__stock_minimo = valor

    def agregar_stock(self, cantidad):
        cantidad = int(cantidad)

        if cantidad <= 0:
            raise ValueError("Cantidad inválida")

        self.stock += cantidad

    def retirar_stock(self, cantidad):
        cantidad = int(cantidad)

        if cantidad <= 0:
            raise ValueError("Cantidad inválida")

        if cantidad > self.stock:
            raise ValueError("Existencias insuficientes")

        self.stock -= cantidad

    def calcular_ganancia(self):
        return self.precio - self.costo

    def calcular_margen(self):

        return round(
            (self.calcular_ganancia() / self.precio) * 100,
            2
        )

    def valor_inventario(self):
        return self.costo * self.stock

    def stock_bajo(self):
        return self.stock <= self.stock_minimo

    def obtener_estado(self):

        if self.stock == 0:
            return "Agotado"

        if not self.disponible():
            return "No disponible"

        if self.stock_bajo():
            return "Stock bajo"

        return "Disponible"

    @abstractmethod
    def disponible(self):
        pass

    @abstractmethod
    def obtener_tipo(self):
        pass

    def convertir_diccionario(self):

        return {
            "codigo": self.codigo,
            "nombre": self.nombre,
            "categoria": self.categoria,
            "costo": str(self.costo),
            "precio": str(self.precio),
            "stock": self.stock,
            "stock_minimo": self.stock_minimo,
            "tipo": self.obtener_tipo()
        }
