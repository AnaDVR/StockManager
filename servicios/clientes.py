from modelos.cliente import Cliente
from datetime import datetime


class ServicioClientes:

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

    # =====================================
    # VERIFICAR ACCESO
    # =====================================

    def verificar_acceso(self):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "No existe una sesión activa."
            )

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        if usuario.obtener_rol() != "Administrador":

            raise PermissionError(
                "Solo el administrador puede gestionar clientes."
            )

        if not self.__autenticacion.verificar_permiso(
            "gestionar_clientes"
        ):

            raise PermissionError(
                "No tienes permiso para gestionar clientes."
            )

    # =====================================
    # OBTENER TABLA
    # =====================================

    def obtener_tabla(self):

        self.verificar_acceso()

        return self.__base_datos.obtener_tabla(
            "clientes"
        )

    # =====================================
    # LISTAR CLIENTES
    # =====================================

    def listar_clientes(self):

        respuesta = (
            self.obtener_tabla()
            .select("*")
            .order("nombre")
            .execute()
        )

        return respuesta.data or []

    # =====================================
    # OBTENER CLIENTE POR ID
    # =====================================

    def obtener_cliente(self, id_cliente):

        respuesta = (
            self.obtener_tabla()
            .select("*")
            .eq("id", id_cliente)
            .limit(1)
            .execute()
        )

        datos = respuesta.data or []

        if not datos:

            return None

        return Cliente.desde_diccionario(
            datos[0]
        )

    # =====================================
    # BUSCAR CLIENTES
    # =====================================

    def buscar_clientes(self, texto):

        texto = str(
            texto or ""
        ).strip().casefold()

        clientes = self.listar_clientes()

        if not texto:

            return clientes

        campos = [
            "id",
            "nombre",
            "telefono",
            "correo"
        ]

        resultados = []

        for cliente in clientes:

            if any(
                texto in str(
                    cliente.get(campo) or ""
                ).casefold()
                for campo in campos
            ):

                resultados.append(cliente)

        return resultados

    # =====================================
    # REGISTRAR CLIENTE
    # =====================================

    def registrar_cliente(self, cliente):

        self.verificar_acceso()

        if not isinstance(cliente, Cliente):

            raise TypeError(
                "Se requiere un objeto Cliente."
            )

        datos = cliente.convertir_diccionario()

        respuesta = (
            self.obtener_tabla()
            .insert(datos)
            .execute()
        )

        if not respuesta.data:

            raise RuntimeError(
                "No se pudo confirmar el registro del cliente."
            )

        return respuesta.data[0]

    # =====================================
    # ACTUALIZAR CLIENTE
    # =====================================

    def actualizar_cliente(
        self,
        id_cliente,
        cliente
    ):

        self.verificar_acceso()

        if not isinstance(cliente, Cliente):

            raise TypeError(
                "Se requiere un objeto Cliente."
            )

        if self.obtener_cliente(id_cliente) is None:

            raise ValueError(
                "El cliente no existe."
            )

        datos = cliente.convertir_diccionario()

        respuesta = (
            self.obtener_tabla()
            .update(datos)
            .eq("id", id_cliente)
            .execute()
        )

        if not respuesta.data:

            raise RuntimeError(
                "No se pudo confirmar la actualización."
            )

        return respuesta.data[0]

    # =====================================
    # CLIENTES CON TELEFONO
    # =====================================

    def obtener_clientes_con_telefono(self):

        clientes = self.listar_clientes()

        return [
            cliente
            for cliente in clientes
            if cliente.get("telefono")
        ]

    # =====================================
    # CLIENTES CON CORREO
    # =====================================

    def obtener_clientes_con_correo(self):

        clientes = self.listar_clientes()

        return [
            cliente
            for cliente in clientes
            if cliente.get("correo")
        ]

    # =====================================
    # CLIENTES SIN CONTACTO
    # =====================================

    def obtener_clientes_sin_contacto(self):

        clientes = self.listar_clientes()

        return [
            cliente
            for cliente in clientes
            if not cliente.get("telefono")
            and not cliente.get("correo")
        ]

    # =====================================
    # FILTRAR CLIENTES POR CONTACTO
    # =====================================

    def filtrar_contacto(self, filtro):

        filtro = str(
            filtro or ""
        ).strip().casefold()

        clientes = self.listar_clientes()

        if filtro == "con_telefono":

            return [
                cliente
                for cliente in clientes
                if cliente.get("telefono")
            ]

        if filtro == "con_correo":

            return [
                cliente
                for cliente in clientes
                if cliente.get("correo")
            ]

        if filtro == "sin_contacto":

            return [
                cliente
                for cliente in clientes
                if not cliente.get("telefono")
                and not cliente.get("correo")
            ]

        return clientes

    # =====================================
    # RESUMEN DE CLIENTES
    # =====================================

    def obtener_resumen(self):

        clientes = self.listar_clientes()

        total_clientes = len(clientes)

        con_telefono = 0
        con_correo = 0
        con_contacto = 0
        sin_contacto = 0

        for cliente in clientes:

            telefono = cliente.get("telefono")
            correo = cliente.get("correo")

            if telefono:

                con_telefono += 1

            if correo:

                con_correo += 1

            if telefono or correo:

                con_contacto += 1

            else:

                sin_contacto += 1

        return {
            "total_clientes": total_clientes,
            "con_telefono": con_telefono,
            "con_correo": con_correo,
            "con_contacto": con_contacto,
            "sin_contacto": sin_contacto
        }

    # =====================================
    # FORMATEAR FECHA
    # =====================================

    @staticmethod
    def formatear_fecha(fecha):

        if not fecha:

            return "Sin fecha"

        try:

            fecha_convertida = datetime.fromisoformat(
                str(fecha).replace("Z", "+00:00")
            )

            if fecha_convertida.tzinfo is not None:

                fecha_convertida = (
                    fecha_convertida.astimezone()
                )

            return fecha_convertida.strftime(
                "%d/%m/%Y %H:%M"
            )

        except (ValueError, TypeError):

            return str(fecha)