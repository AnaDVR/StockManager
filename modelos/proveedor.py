import re


class Proveedor:

    def __init__(
        self,
        nombre,
        telefono="",
        correo="",
        direccion="",
        empresa="",
        id_proveedor=None,
        fecha_registro=None
    ):

        self.__id_proveedor = id_proveedor
        self.__fecha_registro = fecha_registro

        self.nombre = nombre
        self.telefono = telefono
        self.correo = correo
        self.direccion = direccion
        self.empresa = empresa

    # =====================================
    # IDENTIFICADOR
    # =====================================

    @property
    def id_proveedor(self):
        return self.__id_proveedor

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
                "El nombre del proveedor es obligatorio."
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

            digitos = re.sub(r"\D", "", valor)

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
    # DIRECCION
    # =====================================

    @property
    def direccion(self):
        return self.__direccion

    @direccion.setter
    def direccion(self, valor):

        self.__direccion = str(
            valor or ""
        ).strip()

    # =====================================
    # EMPRESA
    # =====================================

    @property
    def empresa(self):
        return self.__empresa

    @empresa.setter
    def empresa(self, valor):

        self.__empresa = str(
            valor or ""
        ).strip()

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
        correo="",
        direccion="",
        empresa=""
    ):

        proveedor_validado = Proveedor(
            nombre=nombre,
            telefono=telefono,
            correo=correo,
            direccion=direccion,
            empresa=empresa
        )

        self.__nombre = proveedor_validado.nombre
        self.__telefono = proveedor_validado.telefono
        self.__correo = proveedor_validado.correo
        self.__direccion = proveedor_validado.direccion
        self.__empresa = proveedor_validado.empresa

    # =====================================
    # VERIFICAR DATOS DE CONTACTO
    # =====================================

    def tiene_contacto(self):

        return bool(
            self.telefono or self.correo
        )

    # =====================================
    # OBTENER INFORMACION
    # =====================================

    def mostrar_informacion(self):

        return {
            "id": self.id_proveedor,
            "nombre": self.nombre,
            "telefono": self.telefono,
            "correo": self.correo,
            "direccion": self.direccion,
            "empresa": self.empresa,
            "fecha_registro": self.fecha_registro
        }

    # =====================================
    # CONVERTIR A DICCIONARIO PARA SUPABASE
    # =====================================

    def convertir_diccionario(self):

        return {
            "nombre": self.nombre,
            "telefono": self.telefono or None,
            "correo": self.correo or None,
            "direccion": self.direccion or None,
            "empresa": self.empresa or None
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
            direccion=datos.get("direccion"),
            empresa=datos.get("empresa"),
            id_proveedor=datos.get("id"),
            fecha_registro=datos.get("fecha_registro")
        )

    # =====================================
    # REPRESENTACION DEL PROVEEDOR
    # =====================================

    def __str__(self):

        if self.empresa:

            return (
                f"{self.nombre} - {self.empresa}"
            )

        return self.nombre