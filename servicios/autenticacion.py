import re

from modelos.administrador import Administrador
from modelos.vendedor import Vendedor
from servicios.base_datos import BaseDatos


class Autenticacion:

    def __init__(self):

        self.__base_datos = BaseDatos()

        self.__usuario_actual = None

        self.__ultimo_error = ""

        self.__correo_recuperacion = None

        self.__recuperacion_verificada = False

        self.__base_datos_recuperacion = None

    # =====================================
    # PROPIEDADES
    # =====================================

    @property
    def base_datos(self):

        return self.__base_datos

    @property
    def ultimo_error(self):

        return self.__ultimo_error

    # =====================================
    # INICIAR SESION
    # =====================================

    def iniciar_sesion(self, usuario, contrasena):

        self.__ultimo_error = ""

        self.__usuario_actual = None

        correo = usuario.strip().lower()

        try:

            respuesta = self.__base_datos.iniciar_sesion(
                correo,
                contrasena
            )

            if respuesta.user is None:

                self.__ultimo_error = (
                    "Credenciales incorrectas"
                )

                return False

            id_usuario = respuesta.user.id

            perfil = self.__base_datos.obtener_perfil(
                id_usuario
            )

            if not perfil:

                self.__base_datos.cerrar_sesion()

                self.__ultimo_error = "Usuario sin perfil"

                return False

            nombre = perfil["nombre"]

            rol = perfil["rol"]

            if rol == "Administrador":

                self.__usuario_actual = Administrador(
                    id_usuario,
                    nombre,
                    correo
                )

            elif rol == "Vendedor":

                self.__usuario_actual = Vendedor(
                    id_usuario,
                    nombre,
                    correo
                )

            else:

                self.__base_datos.cerrar_sesion()

                self.__ultimo_error = "Rol no autorizado"

                return False

            return True

        except Exception as error:

            self.__usuario_actual = None

            try:

                self.__base_datos.cerrar_sesion()

            except Exception:

                pass

            self.__ultimo_error = (
                "No fue posible iniciar sesión. "
                "Verifica tus datos y conexión."
            )

            print("\n" + "=" * 50)

            print("ERROR DE AUTENTICACIÓN")

            print("Tipo de error:", type(error).__name__)

            print("Detalle del error:", str(error))

            print("=" * 50 + "\n")

            return False

    # =====================================
    # CERRAR SESION
    # =====================================

    def cerrar_sesion(self):

        try:

            self.__base_datos.cerrar_sesion()

        finally:

            self.__usuario_actual = None

            self.cancelar_recuperacion()

    # =====================================
    # OBTENER USUARIO ACTUAL
    # =====================================

    def obtener_usuario_actual(self):

        return self.__usuario_actual

    # =====================================
    # VERIFICAR SESION
    # =====================================

    def sesion_activa(self):

        return self.__usuario_actual is not None

    # =====================================
    # VERIFICAR PERMISOS
    # =====================================

    def verificar_permiso(self, permiso):

        if not self.sesion_activa():

            return False

        return self.__usuario_actual.tiene_permiso(
            permiso
        )

    # =====================================
    # VALIDAR CORREO ELECTRONICO
    # =====================================

    @staticmethod
    def validar_correo(correo):

        correo = str(correo or "").strip().lower()

        if not correo:

            raise ValueError(
                "Ingresa tu correo electrónico."
            )

        patron = r"^[^@\s]+@[^@\s]+\.[^@\s]+$"

        if not re.fullmatch(patron, correo):

            raise ValueError(
                "El correo electrónico no es válido."
            )

        return correo

    # =====================================
    # ENVIAR CODIGO DE RECUPERACION
    # =====================================

    def enviar_codigo_recuperacion(self, correo):

        self.__ultimo_error = ""

        try:

            if self.sesion_activa():

                raise ValueError(
                    "Debes cerrar sesión primero."
                )

            correo = self.validar_correo(correo)

            self.cancelar_recuperacion()

            self.__base_datos_recuperacion = BaseDatos()

            cliente = (
                self.__base_datos_recuperacion.cliente
            )

            cliente.auth.reset_password_for_email(
                correo
            )

            self.__correo_recuperacion = correo

            self.__recuperacion_verificada = False

            return True

        except ValueError as error:

            self.__ultimo_error = str(error)

            return False

        except Exception as error:

            self.cancelar_recuperacion()

            self.__ultimo_error = (
                "No fue posible solicitar el código. "
                "Verifica tu conexión o intenta más tarde."
            )

            print(
                "ERROR AL SOLICITAR CODIGO:",
                type(error).__name__
            )

            return False

    # =====================================
    # VERIFICAR CODIGO DE RECUPERACION
    # =====================================

    def verificar_codigo_recuperacion(
        self,
        correo,
        codigo
    ):

        self.__ultimo_error = ""

        try:

            if self.sesion_activa():

                raise ValueError(
                    "Debes cerrar sesión primero."
                )

            correo = self.validar_correo(correo)

            codigo = str(codigo or "").strip()

            if self.__base_datos_recuperacion is None:

                raise ValueError(
                    "Primero solicita un código."
                )

            if correo != self.__correo_recuperacion:

                raise ValueError(
                    "El correo no coincide con la solicitud."
                )

            if not re.fullmatch(r"[0-9]{8}", codigo):

                raise ValueError(
                   "Ingresa un código de 8 dígitos."
                )

            self.__recuperacion_verificada = False

            cliente = (
                self.__base_datos_recuperacion.cliente
            )

            respuesta = cliente.auth.verify_otp({
                "email": correo,
                "token": codigo,
                "type": "recovery"
            })

            if (
                respuesta.user is None
                or respuesta.session is None
            ):

                self.cancelar_recuperacion()

                raise ValueError(
                    "No se pudo verificar el código."
                )

            correo_verificado = str(
                respuesta.user.email or ""
            ).strip().lower()

            if correo_verificado != correo:

                self.cancelar_recuperacion()

                raise ValueError(
                    "La cuenta verificada no coincide."
                )

            self.__recuperacion_verificada = True

            return True

        except ValueError as error:

            self.__ultimo_error = str(error)

            return False

        except Exception as error:

            self.__recuperacion_verificada = False

            self.__ultimo_error = (
                "El código es incorrecto, expiró "
                "o no pudo verificarse."
            )

            print(
                "ERROR AL VERIFICAR CODIGO:",
                type(error).__name__
            )

            return False

    # =====================================
    # RESTABLECER CONTRASENA
    # =====================================

    def restablecer_contrasena(
        self,
        nueva_contrasena,
        confirmar_contrasena
    ):

        self.__ultimo_error = ""

        try:

            if self.sesion_activa():

                raise ValueError(
                    "Debes cerrar sesión primero."
                )

            if not self.__recuperacion_verificada:

                raise ValueError(
                    "Primero debes verificar el código."
                )

            if self.__base_datos_recuperacion is None:

                raise ValueError(
                    "La solicitud de recuperación no existe."
                )

            nueva_contrasena = str(
                nueva_contrasena or ""
            )

            confirmar_contrasena = str(
                confirmar_contrasena or ""
            )

            if len(nueva_contrasena) < 8:

                raise ValueError(
                    "La contraseña debe tener "
                    "al menos 8 caracteres."
                )

            if not nueva_contrasena.strip():

                raise ValueError(
                    "La contraseña no puede estar vacía."
                )

            if nueva_contrasena != confirmar_contrasena:

                raise ValueError(
                    "Las contraseñas no coinciden."
                )

            cliente = (
                self.__base_datos_recuperacion.cliente
            )

            sesion = cliente.auth.get_session()

            if sesion is None:

                self.cancelar_recuperacion()

                raise ValueError(
                    "La sesión de recuperación expiró. "
                    "Solicita otro código."
                )

            correo_sesion = str(
                sesion.user.email or ""
            ).strip().lower()

            if correo_sesion != self.__correo_recuperacion:

                self.cancelar_recuperacion()

                raise ValueError(
                    "La sesión de recuperación no es válida."
                )

            respuesta = cliente.auth.update_user({
                "password": nueva_contrasena
            })

            if respuesta.user is None:

                raise ValueError(
                    "No se pudo actualizar la contraseña."
                )

            self.cancelar_recuperacion()

            return True

        except ValueError as error:

            self.__ultimo_error = str(error)

            return False

        except Exception as error:

            self.__ultimo_error = (
                "No fue posible actualizar la contraseña. "
                "Verifica los requisitos e intenta nuevamente."
            )

            print(
                "ERROR AL RESTABLECER CONTRASENA:",
                type(error).__name__
            )

            return False

    # =====================================
    # CANCELAR RECUPERACION
    # =====================================

    def cancelar_recuperacion(self):

        try:

            if self.__base_datos_recuperacion is not None:

                cliente = (
                    self.__base_datos_recuperacion.cliente
                )

                if cliente.auth.get_session() is not None:

                    cliente.auth.sign_out()

        except Exception:

            pass

        finally:

            self.__correo_recuperacion = None

            self.__recuperacion_verificada = False

            self.__base_datos_recuperacion = None

    # =====================================
    # ESTADO DE RECUPERACION
    # =====================================

    def obtener_correo_recuperacion(self):

        return self.__correo_recuperacion

    def recuperacion_verificada(self):

        return self.__recuperacion_verificada