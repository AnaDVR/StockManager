import flet as ft

from interfaces.productos import InterfazProductos
from interfaces.inventario import InterfazInventario
from interfaces.ventas import InterfazVentas
from interfaces.historial import InterfazHistorial
from interfaces.reportes import InterfazReportes
from interfaces.proveedores import InterfazProveedores
from interfaces.clientes import InterfazClientes
from interfaces.usuarios import InterfazUsuarios

class MenuPrincipal:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar
        self.usuario = autenticacion.obtener_usuario_actual()

    def crear_tarjeta(self, titulo, descripcion, icono, color):

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(
                        icono,
                        size=40,
                        color=color
                    ),
                    ft.Text(
                        titulo,
                        size=20,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        descripcion,
                        size=13,
                        color="#64748B",
                        text_align=ft.TextAlign.CENTER
                    ),
                    ft.Button(
                        content="Abrir",
                        on_click=lambda e: self.abrir_modulo(titulo)
                    )
                ],
                horizontal_alignment=ft.CrossAxisAlignment.CENTER
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={"xs": 12, "sm": 6, "lg": 4}
        )

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        modulos = [
            (
                "Productos",
                "Registro y consulta de productos",
                ft.Icons.INVENTORY_2,
                "#2563EB",
                "ver_productos"
            ),
            (
                "Inventario",
                "Control de existencias",
                ft.Icons.WAREHOUSE,
                "#7C3AED",
                "ver_inventario"
            ),
            (
                "Punto de venta",
                "Registrar nuevas ventas",
                ft.Icons.SHOPPING_CART,
                "#059669",
                "registrar_ventas"
            ),
            (
                "Historial",
                "Consultar ventas realizadas",
                ft.Icons.HISTORY,
                "#EA580C",
                "ver_historial"
            ),
            (
                "Reportes",
                "Estadísticas y ganancias",
                ft.Icons.BAR_CHART,
                "#0891B2",
                "ver_reportes"
            ),
            (
                "Proveedores",
                "Administrar proveedores",
                ft.Icons.LOCAL_SHIPPING,
                "#DB2777",
                "gestionar_proveedores"
            ),
            (
                "Clientes",
                "Administrar clientes",
                ft.Icons.PEOPLE,
                "#4F46E5",
                "gestionar_clientes"
            ),
            (
                "Usuarios",
                "Administrar cuentas",
                ft.Icons.MANAGE_ACCOUNTS,
                "#475569",
                "gestionar_usuarios"
            )
        ]

        tarjetas = []

        for titulo, descripcion, icono, color, permiso in modulos:

            if self.autenticacion.verificar_permiso(permiso):

                tarjetas.append(
                    self.crear_tarjeta(
                        titulo,
                        descripcion,
                        icono,
                        color
                    )
                )

        encabezado = ft.Row(
            controls=[
                ft.Text(
                    "StockManager",
                    size=32,
                    weight=ft.FontWeight.BOLD,
                    color="#1E293B"
                ),
                ft.Button(
                    content="Cerrar sesión",
                    icon=ft.Icons.LOGOUT,
                    bgcolor="#DC2626",
                    color="#FFFFFF",
                    height=45,
                    on_click=self.cerrar_sesion
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            wrap=True
        )

        self.mensaje_sesion = ft.Text(
            "",
            color="#DC2626",
            size=13
        )

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,
                    ft.Text(
                        f"Bienvenido, {self.usuario.nombre}",
                        size=22
                    ),
                    ft.Text(
                        f"Rol: {self.usuario.obtener_rol()}",
                        color="#64748B"
                    ),
                    self.mensaje_sesion,
                    ft.Divider(),
                    ft.Text(
                        "Panel principal",
                        size=24,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.ResponsiveRow(
                        controls=tarjetas,
                        spacing=15,
                        run_spacing=15
                    )
                ],
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

    def abrir_modulo(self, titulo):

        # =====================================
        # MÓDULO DE PRODUCTOS
        # =====================================

        if titulo == "Productos":

            if not self.autenticacion.verificar_permiso(
                "ver_productos"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para acceder a productos."
                )

                self.page.update()
                return

            interfaz = InterfazProductos(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return

        # =====================================
        # MÓDULO DE INVENTARIO
        # =====================================

        if titulo == "Inventario":

            if not self.autenticacion.verificar_permiso(
                "ver_inventario"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para acceder al inventario."
                )

                self.page.update()
                return

            interfaz = InterfazInventario(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return

        # =====================================
        # MÓDULO DE PUNTO DE VENTA
        # =====================================

        if titulo == "Punto de venta":

            if not self.autenticacion.verificar_permiso(
                "registrar_ventas"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para registrar ventas."
                )

                self.page.update()
                return

            interfaz = InterfazVentas(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return

        # =====================================
        # MÓDULO DE HISTORIAL
        # =====================================

        if titulo == "Historial":

            if not self.autenticacion.verificar_permiso(
                "ver_historial"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para consultar el historial."
                )

                self.page.update()
                return

            interfaz = InterfazHistorial(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return

        # =====================================
        # MÓDULO DE REPORTES
        # =====================================

        if titulo == "Reportes":

            if not self.autenticacion.verificar_permiso(
                "ver_reportes"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para consultar reportes."
                )

                self.page.update()
                return

            interfaz = InterfazReportes(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return
        
                # =====================================
        # MODULO DE PROVEEDORES
        # =====================================

        if titulo == "Proveedores":

            if not self.autenticacion.verificar_permiso(
                "gestionar_proveedores"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para acceder a Proveedores."
                )

                self.page.update()

                return

            interfaz = InterfazProveedores(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return
        
                # =====================================
        # MODULO DE CLIENTES
        # =====================================

        if titulo == "Clientes":

            if not self.autenticacion.verificar_permiso(
                "gestionar_clientes"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para acceder a Clientes."
                )

                self.page.update()

                return

            interfaz = InterfazClientes(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return
        
                # =====================================
        # MODULO DE USUARIOS
        # =====================================

        if titulo == "Usuarios":

            if not self.autenticacion.verificar_permiso(
                "gestionar_usuarios"
            ):

                self.mensaje_sesion.value = (
                    "No tienes permiso para acceder a Usuarios."
                )

                self.page.update()

                return

            interfaz = InterfazUsuarios(
                self.page,
                self.autenticacion,
                self.mostrar
            )

            interfaz.mostrar()

            return
        


        # =====================================
        # MÓDULOS PENDIENTES DE IMPLEMENTACIÓN
        # =====================================

        self.page.clean()

        self.page.add(
            ft.Column(
                controls=[
                    ft.Text(
                        titulo,
                        size=30,
                        weight=ft.FontWeight.BOLD
                    ),
                    ft.Text(
                        "Módulo pendiente de implementación"
                    ),
                    ft.Button(
                        content="Regresar al menú",
                        icon=ft.Icons.ARROW_BACK,
                        on_click=lambda e: self.mostrar()
                    )
                ],
                spacing=20
            )
        )

        self.page.update()

    def cerrar_sesion(self, e):

        try:

            self.autenticacion.cerrar_sesion()

        except Exception:

            print(
                "No se pudo confirmar el cierre remoto de sesión."
            )

        finally:

            self.usuario = None
            self.regresar()