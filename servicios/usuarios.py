import re
import json

from datetime import datetime
from uuid import UUID

import httpx

from configuracion import SUPABASE_URL, SUPABASE_KEY


class ServicioUsuarios:

    ROLES = (
        "Administrador",
        "Vendedor"
    )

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
                "Solo el administrador puede gestionar usuarios."
            )

        if not self.__autenticacion.verificar_permiso(
            "gestionar_usuarios"
        ):

            raise PermissionError(
                "No tienes permiso para gestionar usuarios."
            )

        return usuario

    # =====================================
    # VALIDAR IDENTIFICADOR
    # =====================================

    @staticmethod
    def validar_id(id_usuario):

        try:

            return str(UUID(str(id_usuario)))

        except (ValueError, TypeError, AttributeError):

            raise ValueError(
                "El identificador del usuario no es válido."
            )

    # =====================================
    # VALIDAR NOMBRE
    # =====================================

    @staticmethod
    def validar_nombre(nombre):

        nombre = str(
            nombre or ""
        ).strip()

        if not nombre:

            raise ValueError(
                "El nombre es obligatorio."
            )

        return nombre

    # =====================================
    # VALIDAR CORREO
    # =====================================

    @staticmethod
    def validar_correo(correo):

        correo = str(
            correo or ""
        ).strip().lower()

        patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(patron, correo):

            raise ValueError(
                "El correo electrónico no es válido."
            )

        return correo

    # =====================================
    # VALIDAR ROL
    # =====================================

    def validar_rol(self, rol):

        if rol not in self.ROLES:

            raise ValueError(
                "El rol seleccionado no es válido."
            )

        return rol

    # =====================================
    # VALIDAR CONTRASENA
    # =====================================

    @staticmethod
    def validar_contrasena(contrasena):

        if not isinstance(contrasena, str):

            raise ValueError(
                "La contraseña no es válida."
            )

        if len(contrasena) < 8:

            raise ValueError(
                "La contraseña debe tener al menos "
                "8 caracteres."
            )

        if not contrasena.strip():

            raise ValueError(
                "La contraseña no puede estar vacía."
            )

        return contrasena

    # =====================================
    # CONSULTAR USUARIOS
    # =====================================

    def listar_usuarios(self):

        self.verificar_acceso()

        respuesta = (
            self.__base_datos.cliente
            .rpc("obtener_usuarios")
            .execute()
        )

        datos = respuesta.data

        if isinstance(datos, str):

            datos = json.loads(datos)

        if datos is None:

            return []

        if not isinstance(datos, list):

            raise RuntimeError(
                "La respuesta de usuarios no es válida."
            )

        return datos

    # =====================================
    # OBTENER USUARIO POR ID
    # =====================================

    def obtener_usuario(self, id_usuario):

        id_usuario = self.validar_id(
            id_usuario
        )

        usuarios = self.listar_usuarios()

        for usuario in usuarios:

            if usuario.get("id") == id_usuario:

                return usuario

        return None

    # =====================================
    # BUSCAR USUARIOS
    # =====================================

    def buscar_usuarios(self, texto):

        texto = str(
            texto or ""
        ).strip().casefold()

        usuarios = self.listar_usuarios()

        if not texto:

            return usuarios

        campos = [
            "id",
            "nombre",
            "correo",
            "rol"
        ]

        return [
            usuario
            for usuario in usuarios
            if any(
                texto in str(
                    usuario.get(campo) or ""
                ).casefold()
                for campo in campos
            )
        ]

    # =====================================
    # FILTRAR POR ROL
    # =====================================

    def filtrar_rol(self, rol):

        usuarios = self.listar_usuarios()

        if not rol or rol == "Todos":

            return usuarios

        self.validar_rol(rol)

        return [
            usuario
            for usuario in usuarios
            if usuario.get("rol") == rol
        ]

    # =====================================
    # FILTRAR POR ESTADO
    # =====================================

    def filtrar_estado(self, estado):

        usuarios = self.listar_usuarios()

        if estado == "Activos":

            return [
                usuario
                for usuario in usuarios
                if usuario.get("activo")
            ]

        if estado == "Desactivados":

            return [
                usuario
                for usuario in usuarios
                if not usuario.get("activo")
            ]

        return usuarios

    # =====================================
    # OBTENER TOKEN DE SESION
    # =====================================

    def obtener_token(self):

        self.verificar_acceso()

        sesion = (
            self.__base_datos.cliente
            .auth.get_session()
        )

        if sesion is None:

            raise PermissionError(
                "No se encontró una sesión válida."
            )

        token = sesion.access_token

        if not token:

            raise PermissionError(
                "No se encontró el token de acceso."
            )

        return token

    # =====================================
    # INVOCAR EDGE FUNCTION
    # =====================================

    def ejecutar_accion(self, accion, datos=None):

        self.verificar_acceso()

        token = self.obtener_token()

        url = (
            SUPABASE_URL.rstrip("/")
            + "/functions/v1/super-task"
        )

        encabezados = {
            "Authorization": f"Bearer {token}",
            "apikey": SUPABASE_KEY,
            "Content-Type": "application/json"
        }

        contenido = dict(datos or {})

        contenido["accion"] = accion

        try:

            respuesta = httpx.post(
                url,
                headers=encabezados,
                json=contenido,
                timeout=30.0
            )

        except httpx.TimeoutException:

            raise RuntimeError(
                "El servidor tardó demasiado en responder. "
                "Actualiza la lista antes de volver a intentar."
            )

        except httpx.RequestError:

            raise RuntimeError(
                "No se pudo conectar con Supabase."
            )

        try:

            resultado = respuesta.json()

        except ValueError:

            raise RuntimeError(
                "El servidor devolvió una respuesta inválida."
            )

        if not isinstance(resultado, dict):

            raise RuntimeError(
                "El formato de respuesta no es válido."
            )

        if respuesta.status_code >= 400:

            mensaje = (
                resultado.get("error")
                or resultado.get("message")
                or "No se pudo realizar la operación."
            )

            raise RuntimeError(
                f"Error {respuesta.status_code}: {mensaje}"
            )

        if not resultado.get("exito"):

            raise RuntimeError(
                resultado.get("error")
                or "No se confirmó la operación."
            )

        return resultado

    # =====================================
    # REGISTRAR USUARIO
    # =====================================

    def registrar_usuario(
        self,
        nombre,
        correo,
        contrasena,
        rol
    ):

        self.verificar_acceso()

        nombre = self.validar_nombre(nombre)
        correo = self.validar_correo(correo)
        rol = self.validar_rol(rol)

        contrasena = self.validar_contrasena(
            contrasena
        )

        return self.ejecutar_accion(
            "crear",
            {
                "nombre": nombre,
                "correo": correo,
                "contrasena": contrasena,
                "rol": rol
            }
        )

    # =====================================
    # ACTUALIZAR USUARIO
    # =====================================

    def actualizar_usuario(
        self,
        id_usuario,
        nombre,
        rol
    ):

        usuario_actual = self.verificar_acceso()

        id_usuario = self.validar_id(
            id_usuario
        )

        nombre = self.validar_nombre(nombre)

        rol = self.validar_rol(rol)

        if (
            id_usuario == str(usuario_actual.id_usuario)
            and rol != "Administrador"
        ):

            raise PermissionError(
                "No puedes quitar tu propio rol "
                "de administrador."
            )

        respuesta = (
            self.__base_datos.cliente
            .rpc(
                "actualizar_perfil_usuario",
                {
                    "p_id": id_usuario,
                    "p_nombre": nombre,
                    "p_rol": rol
                }
            )
            .execute()
        )

        resultado = respuesta.data

        if isinstance(resultado, str):

            resultado = json.loads(resultado)

        if not isinstance(resultado, dict):

            raise RuntimeError(
                "No se pudo confirmar la actualización."
            )

        if not resultado.get("exito"):

            raise RuntimeError(
                "No se pudo actualizar el usuario."
            )

        return resultado
    
        # =====================================
    # CAMBIAR CORREO ELECTRONICO
    # =====================================

    def cambiar_correo(self, id_usuario, nuevo_correo):

        usuario_actual = self.verificar_acceso()

        id_usuario = self.validar_id(id_usuario)

        nuevo_correo = self.validar_correo(nuevo_correo)

        if id_usuario == str(usuario_actual.id_usuario):

            raise PermissionError(
                "No puedes cambiar tu propio correo "
                "desde este módulo."
            )

        return self.ejecutar_accion(
            "cambiar_correo",
            {
                "id": id_usuario,
                "correo": nuevo_correo
            }
        )

    # =====================================
    # DESACTIVAR USUARIO
    # =====================================

    def desactivar_usuario(self, id_usuario):

        usuario_actual = self.verificar_acceso()

        id_usuario = self.validar_id(
            id_usuario
        )

        if id_usuario == str(
            usuario_actual.id_usuario
        ):

            raise PermissionError(
                "No puedes desactivar tu propia cuenta."
            )

        return self.ejecutar_accion(
            "desactivar",
            {
                "id": id_usuario
            }
        )

    # =====================================
    # REACTIVAR USUARIO
    # =====================================

    def reactivar_usuario(self, id_usuario):

        self.verificar_acceso()

        id_usuario = self.validar_id(
            id_usuario
        )

        return self.ejecutar_accion(
            "reactivar",
            {
                "id": id_usuario
            }
        )

    # =====================================
    # RECUPERAR CONTRASENA
    # =====================================

    def recuperar_contrasena(self, id_usuario):

        self.verificar_acceso()

        id_usuario = self.validar_id(
            id_usuario
        )

        return self.ejecutar_accion(
            "recuperar_contrasena",
            {
                "id": id_usuario
            }
        )

    # =====================================
    # RESUMEN DE USUARIOS
    # =====================================

    def obtener_resumen(self):

        usuarios = self.listar_usuarios()

        administradores = sum(
            1
            for usuario in usuarios
            if usuario.get("rol") == "Administrador"
        )

        vendedores = sum(
            1
            for usuario in usuarios
            if usuario.get("rol") == "Vendedor"
        )

        activos = sum(
            1
            for usuario in usuarios
            if usuario.get("activo")
        )

        desactivados = len(usuarios) - activos

        return {
            "total_usuarios": len(usuarios),
            "administradores": administradores,
            "vendedores": vendedores,
            "activos": activos,
            "desactivados": desactivados
        }

    # =====================================
    # FORMATEAR FECHAS
    # =====================================

    @staticmethod
    def formatear_fecha(fecha):

        if not fecha:

            return "Sin registro"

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