import re


class Cliente:

    def __init__(
        self,
        nombre,
        telefono="",
        correo="",
        id_cliente=None,
        fecha_registro=None
    ):

        self.__id_cliente = id_cliente
        self.__fecha_registro = fecha_registro

        self.nombre = nombre
        self.telefono = telefono
        self.correo = correo

    # =====================================
    # IDENTIFICADOR
    # =====================================

    @property
    def id_cliente(self):

        return self.__id_cliente

    # =====================================
    # NOMBRE
    # =====================================

    @property
    def nombre(self):

        return self.__nombre

    @nombre.setter
    def nombre(self, valor):

        valor = str(valor or "").strip()

        if not valor:

            raise ValueError(
                "El nombre del cliente es obligatorio."
            )

        self.__nombre = valor

    # =====================================
    # TELEFONO
    # =====================================

    @property
    def telefono(self):

        return self.__telefono

    @telefono.setter
    def telefono(self, valor):

        valor = str(valor or "").strip()

        if valor:

            if not re.fullmatch(
                r"[0-9+\s()-]+",
                valor
            ):

                raise ValueError(
                    "El teléfono contiene caracteres inválidos."
                )

            digitos = re.sub(
                r"\D",
                "",
                valor
            )

            if not 7 <= len(digitos) <= 15:

                raise ValueError(
                    "El teléfono debe contener entre "
                    "7 y 15 dígitos."
                )

        self.__telefono = valor

    # =====================================
    # CORREO ELECTRONICO
    # =====================================

    @property
    def correo(self):

        return self.__correo

    @correo.setter
    def correo(self, valor):

        valor = str(valor or "").strip()

        if valor:

            patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

            if not re.fullmatch(patron, valor):

                raise ValueError(
                    "El correo electrónico no es válido."
                )

        self.__correo = valor

    # =====================================
    # FECHA DE REGISTRO
    # =====================================

    @property
    def fecha_registro(self):

        return self.__fecha_registro

    # =====================================
    # ACTUALIZAR INFORMACION
    # =====================================

    def actualizar_informacion(
        self,
        nombre,
        telefono="",
        correo=""
    ):

        cliente_validado = Cliente(
            nombre=nombre,
            telefono=telefono,
            correo=correo
        )

        self.__nombre = cliente_validado.nombre
        self.__telefono = cliente_validado.telefono
        self.__correo = cliente_validado.correo

    # =====================================
    # VERIFICAR CONTACTO
    # =====================================

    def tiene_contacto(self):

        return bool(
            self.telefono or self.correo
        )

    # =====================================
    # MOSTRAR INFORMACION
    # =====================================

    def mostrar_informacion(self):

        return {
            "id": self.id_cliente,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "correo": self.correo,
            "fecha_registro": self.fecha_registro
        }

    # =====================================
    # CONVERTIR A DICCIONARIO PARA SUPABASE
    # =====================================

    def convertir_diccionario(self):

        return {
            "nombre": self.nombre,
            "telefono": self.telefono or None,
            "correo": self.correo or None
        }

    # =====================================
    # CREAR OBJETO DESDE SUPABASE
    # =====================================

    @classmethod
    def desde_diccionario(cls, datos):

        return cls(
            nombre=datos["nombre"],
            telefono=datos.get("telefono"),
            correo=datos.get("correo"),
            id_cliente=datos.get("id"),
            fecha_registro=datos.get("fecha_registro")
        )

    # =====================================
    # REPRESENTACION DEL CLIENTE
    # =====================================

    def __str__(self):

        return self.nombre