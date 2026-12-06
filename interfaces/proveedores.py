import flet as ft

from modelos.proveedor import Proveedor
from servicios.proveedores import ServicioProveedores


class InterfazProveedores:

    def __init__(
        self,
        page,
        autenticacion,
        regresar
    ):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioProveedores(
            autenticacion
        )

        self.proveedores = []
        self.id_edicion = None

        self.color_principal = "#DB2777"
        self.color_texto = "#1E293B"
        self.color_secundario = "#64748B"

    # =====================================
    # MOSTRAR INTERFAZ
    # =====================================

    def mostrar(self):

        self.page.clean()

        self.page.horizontal_alignment = (
            ft.CrossAxisAlignment.STRETCH
        )

        self.page.vertical_alignment = (
            ft.MainAxisAlignment.START
        )

        encabezado = ft.Row(
            controls=[
                ft.Text(
                    "Proveedores",
                    size=30,
                    weight=ft.FontWeight.BOLD,
                    color=self.color_texto
                ),

                ft.Button(
                    content="Regresar",
                    icon=ft.Icons.ARROW_BACK,
                    on_click=lambda e: self.regresar()
                )
            ],
            alignment=ft.MainAxisAlignment.SPACE_BETWEEN
        )

        subtitulo = ft.Text(
            "Administración y registro de proveedores",
            size=14,
            color=self.color_secundario
        )

        self.mensaje = ft.Text(
            "",
            size=14
        )

        self.indicadores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.buscador = ft.TextField(
            label="Buscar proveedor",
            hint_text="Nombre, empresa, teléfono o correo",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.aplicar_filtros,
            expand=True
        )

        self.filtro_empresa = ft.Dropdown(
            label="Empresa",
            value="todas",
            options=[
                ft.DropdownOption(
                    key="todas",
                    text="Todas las empresas"
                )
            ],
            on_select=self.aplicar_filtros,
            expand=True
        )

        self.lista_proveedores = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        self.contador_resultados = ft.Text(
            "",
            color=self.color_secundario,
            size=13
        )

        barra_acciones = ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Button(
                                content="Nuevo proveedor",
                                icon=ft.Icons.ADD,
                                bgcolor=self.color_principal,
                                color="#FFFFFF",
                                height=45,
                                on_click=self.nuevo_proveedor
                            ),

                            ft.Button(
                                content="Actualizar",
                                icon=ft.Icons.REFRESH,
                                on_click=self.actualizar_lista
                            )
                        ],
                        wrap=True
                    ),

                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(
                                content=self.buscador,
                                col={
                                    "xs": 12,
                                    "md": 7
                                }
                            ),

                            ft.Container(
                                content=self.filtro_empresa,
                                col={
                                    "xs": 12,
                                    "md": 5
                                }
                            )
                        ]
                    )
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20
        )

        self.crear_formulario()

        self.page.add(
            ft.Column(
                controls=[
                    encabezado,
                    subtitulo,
                    ft.Divider(),
                    self.mensaje,
                    self.indicadores,
                    barra_acciones,
                    self.formulario,
                    ft.Text(
                        "Proveedores registrados",
                        size=22,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto
                    ),
                    self.contador_resultados,
                    self.lista_proveedores
                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

        self.cargar_proveedores()

    # =====================================
    # CREAR FORMULARIO
    # =====================================

    def crear_formulario(self):

        self.titulo_formulario = ft.Text(
            "Nuevo proveedor",
            size=22,
            weight=ft.FontWeight.BOLD,
            color=self.color_texto
        )

        self.campo_nombre = ft.TextField(
            label="Nombre del proveedor *",
            prefix_icon=ft.Icons.PERSON
        )

        self.campo_empresa = ft.TextField(
            label="Empresa",
            prefix_icon=ft.Icons.BUSINESS
        )

        self.campo_telefono = ft.TextField(
            label="Teléfono",
            prefix_icon=ft.Icons.PHONE,
            keyboard_type=ft.KeyboardType.PHONE
        )

        self.campo_correo = ft.TextField(
            label="Correo electrónico",
            prefix_icon=ft.Icons.EMAIL,
            keyboard_type=ft.KeyboardType.EMAIL
        )

        self.campo_direccion = ft.TextField(
            label="Dirección",
            prefix_icon=ft.Icons.LOCATION_ON,
            multiline=True,
            min_lines=2,
            max_lines=4
        )

        self.mensaje_formulario = ft.Text(
            "",
            color="#DC2626",
            size=13
        )

        self.boton_guardar = ft.Button(
            content="Guardar proveedor",
            icon=ft.Icons.SAVE,
            bgcolor=self.color_principal,
            color="#FFFFFF",
            height=45,
            on_click=self.guardar_proveedor
        )

        self.formulario = ft.Container(
            content=ft.Column(
                controls=[
                    self.titulo_formulario,

                    ft.Text(
                        "Los campos con * son obligatorios.",
                        color=self.color_secundario,
                        size=12
                    ),

                    ft.Divider(),

                    ft.ResponsiveRow(
                        controls=[
                            ft.Container(
                                content=self.campo_nombre,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            ),

                            ft.Container(
                                content=self.campo_empresa,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            ),

                            ft.Container(
                                content=self.campo_telefono,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            ),

                            ft.Container(
                                content=self.campo_correo,
                                col={
                                    "xs": 12,
                                    "md": 6
                                }
                            ),

                            ft.Container(
                                content=self.campo_direccion,
                                col=12
                            )
                        ],
                        spacing=15,
                        run_spacing=15
                    ),

                    self.mensaje_formulario,

                    ft.Row(
                        controls=[
                            self.boton_guardar,

                            ft.Button(
                                content="Cancelar",
                                icon=ft.Icons.CLOSE,
                                on_click=self.cancelar_formulario
                            )
                        ],
                        wrap=True
                    )
                ],
                spacing=15
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            visible=False
        )

    # =====================================
    # CREAR INDICADORES
    # =====================================

    def crear_indicador(
        self,
        titulo,
        valor,
        icono,
        color
    ):

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Icon(
                        icono,
                        size=32,
                        color=color
                    ),

                    ft.Text(
                        str(valor),
                        size=28,
                        weight=ft.FontWeight.BOLD,
                        color=self.color_texto
                    ),

                    ft.Text(
                        titulo,
                        size=13,
                        color=self.color_secundario
                    )
                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                spacing=8
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={
                "xs": 6,
                "md": 3
            }
        )

    # =====================================
    # ACTUALIZAR INDICADORES
    # =====================================

    def actualizar_indicadores(self):

        total = len(self.proveedores)

        empresas = {
            str(p.get("empresa")).strip().casefold()
            for p in self.proveedores
            if p.get("empresa")
        }

        con_contacto = sum(
            1
            for p in self.proveedores
            if p.get("telefono") or p.get("correo")
        )

        sin_contacto = total - con_contacto

        self.indicadores.controls = [

            self.crear_indicador(
                "Proveedores",
                total,
                ft.Icons.LOCAL_SHIPPING,
                "#DB2777"
            ),

            self.crear_indicador(
                "Empresas",
                len(empresas),
                ft.Icons.BUSINESS,
                "#2563EB"
            ),

            self.crear_indicador(
                "Con contacto",
                con_contacto,
                ft.Icons.PHONE,
                "#059669"
            ),

            self.crear_indicador(
                "Sin contacto",
                sin_contacto,
                ft.Icons.WARNING,
                "#EA580C"
            )
        ]

    # =====================================
    # CARGAR PROVEEDORES
    # =====================================

    def cargar_proveedores(self):

        try:

            self.proveedores = (
                self.servicio.listar_proveedores()
            )

            self.actualizar_indicadores()

            self.actualizar_empresas()

            self.aplicar_filtros()

            return True

        except Exception as error:

            self.mostrar_mensaje(
                f"Error al cargar proveedores: {error}",
                "#DC2626"
            )

            return False

    # =====================================
    # ACTUALIZAR EMPRESAS
    # =====================================

    def actualizar_empresas(self):

        empresas = sorted(
            {
                str(p.get("empresa")).strip()
                for p in self.proveedores
                if p.get("empresa")
            },
            key=str.casefold
        )

        valor_anterior = self.filtro_empresa.value

        opciones = [
            ft.DropdownOption(
                key="todas",
                text="Todas las empresas"
            )
        ]

        for empresa in empresas:

            opciones.append(
                ft.DropdownOption(
                    key=f"empresa:{empresa}",
                    text=empresa
                )
            )

        self.filtro_empresa.options = opciones

        valores_validos = [
            "todas"
        ] + [
            f"empresa:{empresa}"
            for empresa in empresas
        ]

        if valor_anterior in valores_validos:

            self.filtro_empresa.value = valor_anterior

        else:

            self.filtro_empresa.value = "todas"

    # =====================================
    # APLICAR FILTROS
    # =====================================

    def aplicar_filtros(self, e=None):

        texto = str(
            self.buscador.value or ""
        ).strip().casefold()

        empresa = (
            self.filtro_empresa.value or "todas"
        )

        resultados = []

        for proveedor in self.proveedores:

            campos = [
                proveedor.get("id"),
                proveedor.get("nombre"),
                proveedor.get("empresa"),
                proveedor.get("telefono"),
                proveedor.get("correo"),
                proveedor.get("direccion")
            ]

            coincide_texto = (
                not texto
                or any(
                    texto in str(
                        campo or ""
                    ).casefold()
                    for campo in campos
                )
            )

            coincide_empresa = (
                empresa == "todas"
                or empresa == (
                    "empresa:"
                    + str(
                        proveedor.get("empresa") or ""
                    ).strip()
                )
            )

            if coincide_texto and coincide_empresa:

                resultados.append(proveedor)

        self.mostrar_proveedores(resultados)

    # =====================================
    # MOSTRAR PROVEEDORES
    # =====================================

    def mostrar_proveedores(self, proveedores):

        self.lista_proveedores.controls.clear()

        self.contador_resultados.value = (
            f"Mostrando {len(proveedores)} de "
            f"{len(self.proveedores)} proveedores"
        )

        if not proveedores:

            self.lista_proveedores.controls.append(

                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Icon(
                                ft.Icons.LOCAL_SHIPPING,
                                size=55,
                                color="#94A3B8"
                            ),

                            ft.Text(
                                "No se encontraron proveedores",
                                size=18,
                                weight=ft.FontWeight.BOLD
                            ),

                            ft.Text(
                                "Registra un proveedor o modifica "
                                "los filtros de búsqueda.",
                                color=self.color_secundario,
                                text_align=ft.TextAlign.CENTER
                            )
                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        )
                    ),
                    bgcolor="#FFFFFF",
                    border_radius=15,
                    padding=30,
                    col=12
                )
            )

        else:

            for proveedor in proveedores:

                self.lista_proveedores.controls.append(
                    self.crear_tarjeta(proveedor)
                )

        self.page.update()

    # =====================================
    # CREAR TARJETA DE PROVEEDOR
    # =====================================

    def crear_tarjeta(self, proveedor):

        id_proveedor = proveedor.get("id")

        nombre = (
            proveedor.get("nombre")
            or "Sin nombre"
        )

        empresa = (
            proveedor.get("empresa")
            or "Sin empresa registrada"
        )

        telefono = (
            proveedor.get("telefono")
            or "Sin teléfono"
        )

        correo = (
            proveedor.get("correo")
            or "Sin correo"
        )

        direccion = (
            proveedor.get("direccion")
            or "Sin dirección"
        )

        fecha = self.servicio.formatear_fecha(
            proveedor.get("fecha_registro")
        )

        return ft.Container(
            content=ft.Column(
                controls=[
                    ft.Row(
                        controls=[
                            ft.Container(
                                content=ft.Icon(
                                    ft.Icons.LOCAL_SHIPPING,
                                    color=self.color_principal,
                                    size=32
                                ),
                                bgcolor="#FCE7F3",
                                padding=12,
                                border_radius=12
                            ),

                            ft.Column(
                                controls=[
                                    ft.Text(
                                        nombre,
                                        size=18,
                                        weight=ft.FontWeight.BOLD,
                                        color=self.color_texto
                                    ),

                                    ft.Text(
                                        empresa,
                                        size=13,
                                        color=self.color_secundario
                                    )
                                ],
                                spacing=3,
                                expand=True
                            )
                        ]
                    ),

                    ft.Divider(),

                    self.crear_dato(
                        ft.Icons.BADGE,
                        "ID",
                        str(id_proveedor)
                    ),

                    self.crear_dato(
                        ft.Icons.PHONE,
                        "Teléfono",
                        telefono
                    ),

                    self.crear_dato(
                        ft.Icons.EMAIL,
                        "Correo",
                        correo
                    ),

                    self.crear_dato(
                        ft.Icons.LOCATION_ON,
                        "Dirección",
                        direccion
                    ),

                    self.crear_dato(
                        ft.Icons.CALENDAR_MONTH,
                        "Fecha de registro",
                        fecha
                    ),

                    ft.Divider(),

                    ft.Button(
                        content="Editar proveedor",
                        icon=ft.Icons.EDIT,
                        bgcolor="#2563EB",
                        color="#FFFFFF",
                        on_click=lambda e, id_p=id_proveedor:
                            self.editar_proveedor(id_p)
                    )
                ],
                spacing=12
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={
                "xs": 12,
                "md": 6,
                "xl": 4
            }
        )

    # =====================================
    # CREAR FILA DE INFORMACION
    # =====================================

    def crear_dato(self, icono, titulo, valor):

        return ft.Row(
            controls=[
                ft.Icon(
                    icono,
                    size=20,
                    color=self.color_secundario
                ),

                ft.Column(
                    controls=[
                        ft.Text(
                            titulo,
                            size=11,
                            color=self.color_secundario
                        ),

                        ft.Text(
                            valor,
                            size=14,
                            color=self.color_texto
                        )
                    ],
                    spacing=2,
                    expand=True
                )
            ],
            vertical_alignment=(
                ft.CrossAxisAlignment.START
            )
        )

    # =====================================
    # NUEVO PROVEEDOR
    # =====================================

    def nuevo_proveedor(self, e):

        self.id_edicion = None

        self.limpiar_formulario()

        self.titulo_formulario.value = (
            "Nuevo proveedor"
        )

        self.boton_guardar.content = (
            "Guardar proveedor"
        )

        self.mensaje.value = ""

        self.formulario.visible = True

        self.page.update()

    # =====================================
    # EDITAR PROVEEDOR
    # =====================================

    def editar_proveedor(self, id_proveedor):

        try:

            proveedor = (
                self.servicio.obtener_proveedor(
                    id_proveedor
                )
            )

            if proveedor is None:

                raise ValueError(
                    "El proveedor no existe."
                )

            self.id_edicion = id_proveedor

            self.campo_nombre.value = proveedor.nombre
            self.campo_empresa.value = proveedor.empresa
            self.campo_telefono.value = proveedor.telefono
            self.campo_correo.value = proveedor.correo
            self.campo_direccion.value = proveedor.direccion

            self.titulo_formulario.value = (
                f"Editar proveedor #{id_proveedor}"
            )

            self.boton_guardar.content = (
                "Guardar cambios"
            )

            self.mensaje.value = ""
            self.mensaje_formulario.value = ""

            self.formulario.visible = True

            self.page.update()

        except Exception as error:

            self.mostrar_mensaje(
                f"Error: {error}",
                "#DC2626"
            )

    # =====================================
    # GUARDAR PROVEEDOR
    # =====================================

    def guardar_proveedor(self, e):

        self.mensaje_formulario.value = ""

        self.boton_guardar.disabled = True

        self.page.update()

        try:

            proveedor = Proveedor(
                nombre=self.campo_nombre.value,
                empresa=self.campo_empresa.value,
                telefono=self.campo_telefono.value,
                correo=self.campo_correo.value,
                direccion=self.campo_direccion.value
            )

            if self.id_edicion is None:

                self.servicio.registrar_proveedor(
                    proveedor
                )

                mensaje = (
                    "Proveedor registrado correctamente."
                )

            else:

                self.servicio.actualizar_proveedor(
                    self.id_edicion,
                    proveedor
                )

                mensaje = (
                    "Proveedor actualizado correctamente."
                )

            self.formulario.visible = False

            self.id_edicion = None

            self.limpiar_formulario()

            self.buscador.value = ""

            self.filtro_empresa.value = "todas"

            if self.cargar_proveedores():

                self.mostrar_mensaje(
                    mensaje,
                    "#059669"
                )

        except Exception as error:

            self.mensaje_formulario.value = str(error)

        finally:

            self.boton_guardar.disabled = False

            self.page.update()

    # =====================================
    # LIMPIAR FORMULARIO
    # =====================================

    def limpiar_formulario(self):

        self.campo_nombre.value = ""
        self.campo_empresa.value = ""
        self.campo_telefono.value = ""
        self.campo_correo.value = ""
        self.campo_direccion.value = ""

        self.mensaje_formulario.value = ""

    # =====================================
    # CANCELAR FORMULARIO
    # =====================================

    def cancelar_formulario(self, e):

        self.id_edicion = None

        self.limpiar_formulario()

        self.formulario.visible = False

        self.page.update()

    # =====================================
    # ACTUALIZAR LISTA
    # =====================================

    def actualizar_lista(self, e):

        if self.cargar_proveedores():

            self.mostrar_mensaje(
                "Lista de proveedores actualizada.",
                "#059669"
            )

    # =====================================
    # MOSTRAR MENSAJES
    # =====================================

    def mostrar_mensaje(self, mensaje, color):

        self.mensaje.value = mensaje
        self.mensaje.color = color

        self.page.update()