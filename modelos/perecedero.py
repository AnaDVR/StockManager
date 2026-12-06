
from datetime import date
from modelos.producto import Producto


class ProductoPerecedero(Producto):

    def __init__(
        self,
        codigo,
        nombre,
        categoria,
        costo,
        precio,
        stock,
        fecha_caducidad,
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

        self.fecha_caducidad = fecha_caducidad

    @property
    def fecha_caducidad(self):
        return self.__fecha_caducidad

    @fecha_caducidad.setter
    def fecha_caducidad(self, valor):

        if isinstance(valor, str):
            valor = date.fromisoformat(valor)

        if not isinstance(valor, date):
            raise ValueError("Fecha inválida")

        self.__fecha_caducidad = valor

    def dias_para_caducar(self):

        diferencia = self.fecha_caducidad - date.today()

        return diferencia.days

    def esta_caducado(self):
        return self.dias_para_caducar() < 0

    def proximo_a_caducar(self, dias=7):

        return 0 <= self.dias_para_caducar() <= dias

    def disponible(self):

        return (
            self.stock > 0
            and not self.esta_caducado()
        )

    def obtener_tipo(self):
        return "Perecedero"

    def obtener_estado(self):

        if self.esta_caducado():
            return "Caducado"

        if self.stock == 0:
            return "Agotado"

        if self.proximo_a_caducar():
            return "Próximo a caducar"

        return super().obtener_estado()

    def convertir_diccionario(self):

        datos = super().convertir_diccionario()

        datos["fecha_caducidad"] = (
            self.fecha_caducidad.isoformat()
        )

        return datos
