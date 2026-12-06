import flet as ft

from servicios.autenticacion import Autenticacion
from interfaces.inicio import MenuPrincipal
from interfaces.recuperacion import InterfazRecuperacion


class StockManager:

    def __init__(self, page: ft.Page):

        self.page = page
        self.page.title = "StockManager"
        self.page.theme_mode = ft.ThemeMode.LIGHT
        self.page.bgcolor = "#F1F5F9"
        self.page.padding = 20

        self.autenticacion = Autenticacion()

    # =====================================
    # PANTALLA DE INICIO DE SESION
    # =====================================

    def iniciar(self):

        self.autenticacion.cancelar_recuperacion()

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.CENTER
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.CENTER
        )

        self.usuario = ft.TextField(
            label="Correo electrónico",
            prefix_icon=ft.Icons.PERSON,
            keyboard_type=ft.KeyboardType.EMAIL,
            width=300
        )

        self.contrasena = ft.TextField(
            label="Contraseña",
            prefix_icon=ft.Icons.LOCK,
            password=True,
            can_reveal_password=True,
            width=300,
            on_submit=self.iniciar_sesion
        )

        self.mensaje = ft.Text(
            "",
            size=14,
            text_align=ft.TextAlign.CENTER,
            width=300
        )

        formulario = ft.Column(
            controls=[

                ft.Icon(
                    ft.Icons.INVENTORY_2,
                    size=85,
                    color="#2563EB"
                ),

                ft.Text(
                    "StockManager",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color="#1E293B"
                ),

                ft.Text(
                    "Sistema de ventas e inventario",
                    size=16,
                    text_align=ft.TextAlign.CENTER
                ),

                self.usuario,

                self.contrasena,

                ft.Button(
                    content="Iniciar sesión",
                    width=300,
                    height=45,
                    bgcolor="#2563EB",
                    color="#FFFFFF",
                    on_click=self.iniciar_sesion
                ),

                ft.TextButton(
                    content="¿Olvidaste tu contraseña?",
                    on_click=self.abrir_recuperacion
                ),

                self.mensaje

            ],
            alignment=ft.MainAxisAlignment.CENTER,
            horizontal_alignment=(
                ft.CrossAxisAlignment.CENTER
            ),
            spacing=15
        )

        self.page.add(
            ft.Column(
                controls=[formulario],
                alignment=ft.MainAxisAlignment.CENTER,
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

    # =====================================
    # INICIAR SESION
    # =====================================

    def iniciar_sesion(self, e):

        usuario = self.usuario.value or ""

        contrasena = self.contrasena.value or ""

        if not usuario.strip() or not contrasena:

            self.mensaje.value = (
                "Completa todos los campos"
            )

            self.mensaje.color = "#DC2626"

            self.page.update()

            return

        self.mensaje.value = (
            "Verificando credenciales..."
        )

        self.mensaje.color = "#2563EB"

        self.page.update()

        acceso = self.autenticacion.iniciar_sesion(
            usuario,
            contrasena
        )

        if acceso:

            self.contrasena.value = ""

            menu = MenuPrincipal(
                self.page,
                self.autenticacion,
                self.iniciar
            )

            menu.mostrar()

        else:

            self.mensaje.value = (
                self.autenticacion.ultimo_error
                or "Usuario o contraseña incorrectos"
            )

            self.mensaje.color = "#DC2626"

            self.page.update()

    # =====================================
    # ABRIR RECUPERACION DE CONTRASENA
    # =====================================

    def abrir_recuperacion(self, e):

        self.contrasena.value = ""

        recuperacion = InterfazRecuperacion(
            self.page,
            self.autenticacion,
            self.iniciar
        )

        recuperacion.mostrar()


# =====================================
# FUNCION PRINCIPAL
# =====================================

def main(page: ft.Page):

    aplicacion = StockManager(page)

    aplicacion.iniciar()


# =====================================
# EJECUTAR APLICACION
# =====================================

if __name__ == "__main__":

    ft.run(main)