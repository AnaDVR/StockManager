import flet as ft


class InterfazRecuperacion:

    def __init__(
        self,
        page,
        autenticacion,
        regresar
    ):

        self.page = page

        self.autenticacion = autenticacion

        self.regresar = regresar

        self.correo = ""

        self.color_principal = "#2563EB"

        self.color_texto = "#1E293B"

        self.color_secundario = "#64748B"

    # =====================================
    # MOSTRAR INTERFAZ
    # =====================================

    def mostrar(self):

        self.autenticacion.cancelar_recuperacion()

        self.correo = ""

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.CENTER
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.CENTER
        )

        self.mensaje = ft.Text(
            "",
            size=14,
            visible=False,
            text_align=ft.TextAlign.CENTER
        )

        self.contenido = ft.Column(
            controls=[],
            spacing=15,
            horizontal_alignment=(
                ft.CrossAxisAlignment.STRETCH
            )
        )

        tarjeta = ft.Container(
            content=ft.Column(
                controls=[

                    ft.Icon(
                        ft.Icons.LOCK_RESET,
                        size=65,
                        color=self.color_principal
                    ),

                    ft.Text(
                        "StockManager",
                        size=30,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto,
                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Text(
                        "Recuperación de contraseña",
                        size=18,
                        color=self.color_secundario,
                        text_align=ft.TextAlign.CENTER
                    ),

                    ft.Divider(),

                    self.mensaje,

                    self.contenido

                ],
                spacing=15,
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                )
            ),
            bgcolor="#FFFFFF",
            border_radius=20,
            padding=30,
            width=450
        )

        self.page.add(
            ft.Column(
                controls=[tarjeta],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.mostrar_paso_correo()

    # =====================================
    # PASO 1: SOLICITAR CODIGO
    # =====================================

    def mostrar_paso_correo(self):

        self.campo_correo = ft.TextField(
            label="Correo electrónico",
            hint_text="usuario@correo.com",
            prefix_icon=ft.Icons.EMAIL,
            keyboard_type=ft.KeyboardType.EMAIL,
            value=self.correo,
            on_submit=self.enviar_codigo
        )

        self.boton_enviar = ft.Button(
            content="Enviar código",
            icon=ft.Icons.SEND,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.enviar_codigo
        )

        self.contenido.controls = [

            self.crear_indicador_pasos(1),

            ft.Text(
                "Ingresa tu correo electrónico",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=self.color_texto
            ),

            ft.Text(
                "Te enviaremos un código de verificación "
                "para recuperar tu cuenta.",
                size=14,
                color=self.color_secundario
            ),

            self.campo_correo,

            self.boton_enviar,

            ft.Button(
                content="Regresar al inicio de sesión",
                icon=ft.Icons.ARROW_BACK,
                on_click=self.cancelar
            )

        ]

        self.page.update()

    # =====================================
    # ENVIAR CODIGO
    # =====================================

    def enviar_codigo(self, e):

        self.ocultar_mensaje()

        self.boton_enviar.disabled = True

        self.page.update()

        try:

            correo = self.campo_correo.value

            resultado = (
                self.autenticacion
                .enviar_codigo_recuperacion(correo)
            )

            if resultado:

                self.correo = (
                    self.autenticacion
                    .obtener_correo_recuperacion()
                )

                self.mostrar_paso_codigo()

                self.mostrar_mensaje(
                    "Si el correo está registrado, "
                    "recibirás un código de verificación.",
                    "#059669"
                )

            else:

                self.mostrar_mensaje(
                    self.autenticacion.ultimo_error,
                    "#DC2626"
                )

        except Exception:

            self.mostrar_mensaje(
                "Ocurrió un error al solicitar el código.",
                "#DC2626"
            )

        finally:

            self.boton_enviar.disabled = False

            self.page.update()

    # =====================================
    # PASO 2: VERIFICAR CODIGO
    # =====================================

    def mostrar_paso_codigo(self):

        self.campo_codigo = ft.TextField(
            label="Código de verificación",
            hint_text="00000000",
            prefix_icon=ft.Icons.PIN,
            keyboard_type=ft.KeyboardType.NUMBER,
            max_length=8,
            text_align=ft.TextAlign.CENTER,
            on_submit=self.verificar_codigo
        )

        self.boton_verificar = ft.Button(
            content="Verificar código",
            icon=ft.Icons.VERIFIED_USER,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.verificar_codigo
        )

        self.boton_reenviar = ft.Button(
            content="Reenviar código",
            icon=ft.Icons.REFRESH,
            on_click=self.reenviar_codigo
        )

        self.contenido.controls = [

            self.crear_indicador_pasos(2),

            ft.Text(
                "Verifica tu correo",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=self.color_texto
            ),

            ft.Text(
                "Ingresa el código de 8 dígitos "
                "enviado a:",
                size=14,
                color=self.color_secundario
            ),

            ft.Text(
                self.correo,
                size=14,
                weight=ft.FontWeight.BOLD,
                color=self.color_principal,
                selectable=True
            ),

            self.campo_codigo,

            self.boton_verificar,

            self.boton_reenviar,

            ft.Button(
                content="Cambiar correo electrónico",
                icon=ft.Icons.EDIT,
                on_click=self.cambiar_correo
            ),

            ft.Button(
                content="Cancelar",
                icon=ft.Icons.CLOSE,
                on_click=self.cancelar
            )

        ]

        self.page.update()

    # =====================================
    # VERIFICAR CODIGO
    # =====================================

    def verificar_codigo(self, e):

        self.ocultar_mensaje()

        self.boton_verificar.disabled = True

        self.boton_reenviar.disabled = True

        self.page.update()

        try:

            codigo = self.campo_codigo.value

            resultado = (
                self.autenticacion
                .verificar_codigo_recuperacion(
                    self.correo,
                    codigo
                )
            )

            if resultado:

                self.campo_codigo.value = ""

                self.mostrar_paso_contrasena()

                self.mostrar_mensaje(
                    "Código verificado correctamente.",
                    "#059669"
                )

            else:

                self.mostrar_mensaje(
                    self.autenticacion.ultimo_error,
                    "#DC2626"
                )

        except Exception:

            self.mostrar_mensaje(
                "No fue posible verificar el código.",
                "#DC2626"
            )

        finally:

            self.boton_verificar.disabled = False

            self.boton_reenviar.disabled = False

            self.page.update()

    # =====================================
    # REENVIAR CODIGO
    # =====================================

    def reenviar_codigo(self, e):

        self.ocultar_mensaje()

        self.boton_reenviar.disabled = True

        self.boton_verificar.disabled = True

        self.page.update()

        try:

            resultado = (
                self.autenticacion
                .enviar_codigo_recuperacion(
                    self.correo
                )
            )

            if resultado:

                self.campo_codigo.value = ""

                self.mostrar_mensaje(
                    "Si el correo está registrado, "
                    "recibirás un nuevo código.",
                    "#059669"
                )

            else:

                self.mostrar_mensaje(
                    self.autenticacion.ultimo_error,
                    "#DC2626"
                )

        except Exception:

            self.mostrar_mensaje(
                "No fue posible reenviar el código.",
                "#DC2626"
            )

        finally:

            self.boton_reenviar.disabled = False

            self.boton_verificar.disabled = False

            self.page.update()

    # =====================================
    # CAMBIAR CORREO
    # =====================================

    def cambiar_correo(self, e):

        self.autenticacion.cancelar_recuperacion()

        self.ocultar_mensaje()

        self.mostrar_paso_correo()

    # =====================================
    # PASO 3: NUEVA CONTRASENA
    # =====================================

    def mostrar_paso_contrasena(self):

        self.campo_contrasena = ft.TextField(
            label="Nueva contraseña",
            prefix_icon=ft.Icons.LOCK,
            password=True,
            can_reveal_password=True
        )

        self.campo_confirmar = ft.TextField(
            label="Confirmar contraseña",
            prefix_icon=ft.Icons.LOCK,
            password=True,
            can_reveal_password=True,
            on_submit=self.guardar_contrasena
        )

        self.boton_guardar = ft.Button(
            content="Cambiar contraseña",
            icon=ft.Icons.SAVE,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.guardar_contrasena
        )

        self.contenido.controls = [

            self.crear_indicador_pasos(3),

            ft.Text(
                "Establece tu nueva contraseña",
                size=20,
                weight=ft.FontWeight.BOLD,
                color=self.color_texto
            ),

            ft.Text(
                "La contraseña debe contener "
                "al menos 8 caracteres.",
                size=14,
                color=self.color_secundario
            ),

            self.campo_contrasena,

            self.campo_confirmar,

            self.boton_guardar,

            ft.Button(
                content="Cancelar",
                icon=ft.Icons.CLOSE,
                on_click=self.cancelar
            )

        ]

        self.page.update()

    # =====================================
    # GUARDAR NUEVA CONTRASENA
    # =====================================

    def guardar_contrasena(self, e):

        self.ocultar_mensaje()

        self.boton_guardar.disabled = True

        self.page.update()

        try:

            contrasena = (
                self.campo_contrasena.value or ""
            )

            confirmar = (
                self.campo_confirmar.value or ""
            )

            resultado = (
                self.autenticacion
                .restablecer_contrasena(
                    contrasena,
                    confirmar
                )
            )

            if resultado:

                self.campo_contrasena.value = ""

                self.campo_confirmar.value = ""

                self.mostrar_paso_final()

            else:

                self.mostrar_mensaje(
                    self.autenticacion.ultimo_error,
                    "#DC2626"
                )

        except Exception:

            self.mostrar_mensaje(
                "No fue posible cambiar la contraseña.",
                "#DC2626"
            )

        finally:

            self.boton_guardar.disabled = False

            self.page.update()

    # =====================================
    # PASO FINAL
    # =====================================

    def mostrar_paso_final(self):

        self.ocultar_mensaje()

        self.contenido.controls = [

            ft.Icon(
                ft.Icons.CHECK_CIRCLE,
                size=85,
                color="#059669"
            ),

            ft.Text(
                "¡Contraseña actualizada!",
                size=24,
                weight=ft.FontWeight.BOLD,
                color="#059669",
                text_align=ft.TextAlign.CENTER
            ),

            ft.Text(
                "Tu contraseña se cambió correctamente. "
                "Ya puedes iniciar sesión con tus "
                "nuevas credenciales.",
                size=14,
                color=self.color_secundario,
                text_align=ft.TextAlign.CENTER
            ),

            ft.Button(
                content="Iniciar sesión",
                icon=ft.Icons.LOGIN,
                bgcolor=self.color_principal,
                color="#FFFFFF",
                height=45,
                on_click=self.cancelar
            )

        ]

        self.page.update()

    # =====================================
    # INDICADOR DE PASOS
    # =====================================

    def crear_indicador_pasos(self, paso_actual):

        pasos = [
            (1, "Correo"),
            (2, "Código"),
            (3, "Contraseña")
        ]

        controles = []

        for numero, titulo in pasos:

            completado = numero < paso_actual

            actual = numero == paso_actual

            color = (
                "#059669"
                if completado
                else self.color_principal
                if actual
                else "#CBD5E1"
            )

            circulo = ft.Container(
                content=(
                    ft.Icon(
                        ft.Icons.CHECK,
                        color="#FFFFFF",
                        size=20
                    )
                    if completado
                    else ft.Text(
                        str(numero),
                        color="#FFFFFF",
                        weight=ft.FontWeight.BOLD
                    )
                ),
                bgcolor=color,
                width=35,
                height=35,
                border_radius=50,
                alignment=ft.Alignment.CENTER
            )

            controles.append(
                ft.Column(
                    controls=[
                        circulo,

                        ft.Text(
                            titulo,
                            size=11,
                            color=self.color_secundario
                        )
                    ],
                    horizontal_alignment=(
                        ft.CrossAxisAlignment.CENTER
                    ),
                    spacing=5
                )
            )

        return ft.Row(
            controls=controles,
            alignment=ft.MainAxisAlignment.SPACE_AROUND
        )

    # =====================================
    # MOSTRAR MENSAJES
    # =====================================

    def mostrar_mensaje(self, mensaje, color):

        self.mensaje.value = mensaje

        self.mensaje.color = color

        self.mensaje.visible = True

        self.page.update()

    # =====================================
    # OCULTAR MENSAJES
    # =====================================

    def ocultar_mensaje(self):

        self.mensaje.value = ""

        self.mensaje.visible = False

    # =====================================
    # CANCELAR RECUPERACION
    # =====================================

    def cancelar(self, e=None):

        self.autenticacion.cancelar_recuperacion()

        self.correo = ""

        self.regresar()