from modelos.proveedor import Proveedor
from datetime import datetime


class ServicioProveedores:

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
                "Solo el administrador puede gestionar proveedores."
            )

        if not self.__autenticacion.verificar_permiso(
            "gestionar_proveedores"
        ):
            raise PermissionError(
                "No tienes permiso para gestionar proveedores."
            )

    # =====================================
    # OBTENER TABLA
    # =====================================

    def obtener_tabla(self):

        self.verificar_acceso()

        return self.__base_datos.obtener_tabla(
            "proveedores"
        )

    # =====================================
    # LISTAR PROVEEDORES
    # =====================================

    def listar_proveedores(self):

        respuesta = (
            self.obtener_tabla()
            .select("*")
            .order("nombre")
            .execute()
        )

        return respuesta.data or []

    # =====================================
    # BUSCAR PROVEEDOR POR ID
    # =====================================

    def obtener_proveedor(self, id_proveedor):

        respuesta = (
            self.obtener_tabla()
            .select("*")
            .eq("id", id_proveedor)
            .limit(1)
            .execute()
        )

        datos = respuesta.data or []

        if not datos:
            return None

        return Proveedor.desde_diccionario(
            datos[0]
        )

    # =====================================
    # BUSCAR PROVEEDORES
    # =====================================

    def buscar_proveedores(self, texto):

        texto = str(texto or "").strip().casefold()

        proveedores = self.listar_proveedores()

        if not texto:
            return proveedores

        campos = [
            "id",
            "nombre",
            "empresa",
            "telefono",
            "correo",
            "direccion"
        ]

        resultados = []

        for proveedor in proveedores:

            if any(
                texto in str(
                    proveedor.get(campo) or ""
                ).casefold()
                for campo in campos
            ):

                resultados.append(proveedor)

        return resultados

    # =====================================
    # REGISTRAR PROVEEDOR
    # =====================================

    def registrar_proveedor(self, proveedor):

        self.verificar_acceso()

        if not isinstance(proveedor, Proveedor):
            raise TypeError(
                "Se requiere un objeto Proveedor."
            )

        datos = proveedor.convertir_diccionario()

        respuesta = (
            self.obtener_tabla()
            .insert(datos)
            .execute()
        )

        if not respuesta.data:
            raise RuntimeError(
                "No se pudo confirmar el registro."
            )

        return respuesta.data[0]

    # =====================================
    # ACTUALIZAR PROVEEDOR
    # =====================================

    def actualizar_proveedor(
        self,
        id_proveedor,
        proveedor
    ):

        self.verificar_acceso()

        if not isinstance(proveedor, Proveedor):
            raise TypeError(
                "Se requiere un objeto Proveedor."
            )

        if self.obtener_proveedor(id_proveedor) is None:
            raise ValueError(
                "El proveedor no existe."
            )

        datos = proveedor.convertir_diccionario()

        respuesta = (
            self.obtener_tabla()
            .update(datos)
            .eq("id", id_proveedor)
            .execute()
        )

        if not respuesta.data:
            raise RuntimeError(
                "No se pudo confirmar la actualización."
            )

        return respuesta.data[0]

    # =====================================
    # OBTENER EMPRESAS REGISTRADAS
    # =====================================

    def obtener_empresas(self):

        proveedores = self.listar_proveedores()

        empresas = set()

        for proveedor in proveedores:

            empresa = proveedor.get("empresa")

            if empresa:
                empresas.add(empresa.strip())

        return sorted(
            empresas,
            key=str.casefold
        )

    # =====================================
    # FILTRAR POR EMPRESA
    # =====================================

    def filtrar_empresa(self, empresa):

        empresa = str(
            empresa or ""
        ).strip().casefold()

        proveedores = self.listar_proveedores()

        if not empresa or empresa == "todas":
            return proveedores

        return [
            proveedor
            for proveedor in proveedores
            if str(
                proveedor.get("empresa") or ""
            ).strip().casefold() == empresa
        ]

    # =====================================
    # RESUMEN DE PROVEEDORES
    # =====================================

    def obtener_resumen(self):

        proveedores = self.listar_proveedores()

        empresas = set()

        con_telefono = 0
        con_correo = 0
        sin_contacto = 0

        for proveedor in proveedores:

            empresa = proveedor.get("empresa")
            telefono = proveedor.get("telefono")
            correo = proveedor.get("correo")

            if empresa:
                empresas.add(
                    empresa.strip().casefold()
                )

            if telefono:
                con_telefono += 1

            if correo:
                con_correo += 1

            if not telefono and not correo:
                sin_contacto += 1

        return {
            "total_proveedores": len(proveedores),
            "total_empresas": len(empresas),
            "con_telefono": con_telefono,
            "con_correo": con_correo,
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