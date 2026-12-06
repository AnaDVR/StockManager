import flet as ft

from datetime import date
from decimal import InvalidOperation

from servicios.productos import ServicioProductos
from modelos.perecedero import ProductoPerecedero
from modelos.no_perecedero import ProductoNoPerecedero


class InterfazProductos:

    def __init__(self, page, autenticacion, regresar):

        self.page = page
        self.autenticacion = autenticacion
        self.regresar = regresar

        self.servicio = ServicioProductos(autenticacion)

        self.usuario = autenticacion.obtener_usuario_actual()

        self.es_administrador = (
            self.usuario.obtener_rol() == "Administrador"
        )

        self.productos = []
        self.producto_editado = None
        self.estado_filtro = "Activos"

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

        self.buscador = ft.TextField(
            label="Buscar por nombre, código o categoría",
            prefix_icon=ft.Icons.SEARCH,
            on_change=self.filtrar_productos
        )

        self.filtro_estado = ft.Dropdown(
            label="Estado de productos",
            value=self.estado_filtro,
            options=[
                ft.DropdownOption(
                    key="Activos",
                    text="Activos"
                ),

                ft.DropdownOption(
                    key="Desactivados",
                    text="Desactivados"
                ),

                ft.DropdownOption(
                    key="Todos",
                    text="Todos"
                )
            ],
            visible=self.es_administrador,
            on_select=self.cambiar_filtro_estado
        )

        self.mensaje = ft.Text("", size=14)

        self.total = ft.Text(
            "0",
            size=30,
            weight=ft.FontWeight.BOLD,
            color="#2563EB"
        )

        self.stock_bajo = ft.Text(
            "0",
            size=30,
            weight=ft.FontWeight.BOLD,
            color="#EA580C"
        )

        self.agotados = ft.Text(
            "0",
            size=30,
            weight=ft.FontWeight.BOLD,
            color="#DC2626"
        )

        self.lista = ft.ResponsiveRow(
            controls=[],
            spacing=15,
            run_spacing=15
        )

        botones = [

            ft.Button(
                content="Regresar",
                icon=ft.Icons.ARROW_BACK,
                on_click=lambda e: self.regresar()
            ),

            ft.Button(
                content="Actualizar",
                icon=ft.Icons.REFRESH,
                on_click=lambda e: self.cargar_productos()
            )

        ]

        if self.es_administrador:

            botones.append(
                ft.Button(
                    content="Nuevo producto",
                    icon=ft.Icons.ADD,
                    bgcolor="#2563EB",
                    color="#FFFFFF",
                    on_click=lambda e: self.mostrar_formulario()
                )
            )

        self.page.add(
            ft.Column(
                controls=[

                    ft.Text(
                        "Productos",
                        size=32,
                        weight=ft.FontWeight.BOLD,
                        color="#1E293B"
                    ),

                    ft.Text(
                        "Administración del catálogo",
                        color="#64748B"
                    ),

                    ft.Row(
                        controls=botones,
                        wrap=True
                    ),

                    ft.Divider(),

                    ft.ResponsiveRow(
                        controls=[

                            self.crear_indicador(
                                "Productos",
                                self.total,
                                ft.Icons.INVENTORY_2,
                                "#2563EB"
                            ),

                            self.crear_indicador(
                                "Stock bajo",
                                self.stock_bajo,
                                ft.Icons.WARNING,
                                "#EA580C"
                            ),

                            self.crear_indicador(
                                "Agotados",
                                self.agotados,
                                ft.Icons.ERROR,
                                "#DC2626"
                            )

                        ]
                    ),

                    self.filtro_estado,

                    self.buscador,

                    self.mensaje,

                    self.lista

                ],
                spacing=15,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.cargar_productos()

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
                        color=color,
                        size=30
                    ),

                    ft.Text(
                        titulo,
                        color="#64748B"
                    ),

                    valor

                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                )
            ),
            bgcolor="#FFFFFF",
            border_radius=15,
            padding=20,
            col={"xs": 12, "sm": 4}
        )

    # =====================================
    # CARGAR PRODUCTOS
    # =====================================

    def cargar_productos(self):

        try:

            self.productos = (
                self.servicio.listar_productos(
                    incluir_inactivos=self.es_administrador
                )
            )

            activos = [
                p for p in self.productos
                if p["activo"]
            ]

            self.total.value = str(
                len(activos)
            )

            self.stock_bajo.value = str(
                sum(
                    1 for p in activos
                    if 0 < p["stock"] <= p["stock_minimo"]
                )
            )

            self.agotados.value = str(
                sum(
                    1 for p in activos
                    if p["stock"] == 0
                )
            )

            self.mensaje.value = ""

            self.filtrar_productos()

        except Exception as error:

            self.mensaje.value = (
                f"Error al consultar productos: {error}"
            )

            self.mensaje.color = "#DC2626"

        self.page.update()

    # =====================================
    # CAMBIAR FILTRO DE ESTADO
    # =====================================

    def cambiar_filtro_estado(self, e):

        if self.es_administrador:

            self.estado_filtro = self.filtro_estado.value

            self.filtrar_productos()

    # =====================================
    # FILTRAR PRODUCTOS
    # =====================================

    def filtrar_productos(self, e=None):

        texto = (
            self.buscador.value or ""
        ).strip().lower()

        productos = self.productos

        if not self.es_administrador:

            productos = [
                p for p in productos
                if p["activo"]
            ]

        elif self.estado_filtro == "Activos":

            productos = [
                p for p in productos
                if p["activo"]
            ]

        elif self.estado_filtro == "Desactivados":

            productos = [
                p for p in productos
                if not p["activo"]
            ]

        filtrados = [
            p for p in productos
            if texto in str(p["nombre"]).lower()
            or texto in str(p["codigo"]).lower()
            or texto in str(p["categoria"]).lower()
        ]

        self.actualizar_lista(filtrados)

    # =====================================
    # ACTUALIZAR LISTA
    # =====================================

    def actualizar_lista(self, productos):

        self.lista.controls.clear()

        if not productos:

            self.lista.controls.append(
                ft.Container(
                    content=ft.Column(
                        controls=[

                            ft.Icon(
                                ft.Icons.INVENTORY_2,
                                size=65,
                                color="#94A3B8"
                            ),

                            ft.Text(
                                "No se encontraron productos",
                                size=18
                            )

                        ],
                        horizontal_alignment=(
                            ft.CrossAxisAlignment.CENTER
                        )
                    ),
                    bgcolor="#FFFFFF",
                    padding=30,
                    border_radius=15,
                    col={"xs": 12}
                )
            )

        else:

            for producto in productos:

                self.lista.controls.append(
                    self.crear_tarjeta(producto)
                )

        self.page.update()

    # =====================================
    # CONSTRUIR OBJETO PRODUCTO
    # =====================================

    def construir_objeto(self, datos):

        argumentos = {
            "codigo": datos["codigo"],
            "nombre": datos["nombre"],
            "categoria": datos["categoria"],

            # El vendedor no recibe el costo real.
            "costo": (
                datos["costo"]
                if self.es_administrador
                else "0.00"
            ),

            "precio": datos["precio"],
            "stock": datos["stock"],
            "stock_minimo": datos["stock_minimo"]
        }

        if datos["tipo"] == "Perecedero":

            return ProductoPerecedero(
                **argumentos,
                fecha_caducidad=datos["fecha_caducidad"]
            )

        return ProductoNoPerecedero(
            **argumentos
        )

    # =====================================
    # CREAR TARJETA DE PRODUCTO
    # =====================================

    def crear_tarjeta(self, datos):

        producto = self.construir_objeto(datos)

        activo = datos["activo"]

        if activo:

            estado = producto.obtener_estado()

        else:

            estado = "Desactivado"

        colores = {
            "Disponible": "#059669",
            "Stock bajo": "#EA580C",
            "Agotado": "#DC2626",
            "Caducado": "#DC2626",
            "Próximo a caducar": "#EA580C",
            "No disponible": "#64748B",
            "Desactivado": "#DC2626"
        }

        controles = [

            ft.Icon(
                ft.Icons.INVENTORY_2,
                size=40,
                color="#2563EB" if activo else "#94A3B8"
            ),

            ft.Text(
                producto.nombre,
                size=22,
                weight=ft.FontWeight.BOLD
            ),

            ft.Text(
                f"Código: {producto.codigo}"
            ),

            ft.Text(
                f"Categoría: {producto.categoria}"
            ),

            ft.Text(
                f"Tipo: {producto.obtener_tipo()}"
            ),

            ft.Divider(),

            ft.Text(
                f"${producto.precio:.2f}",
                size=25,
                weight=ft.FontWeight.BOLD,
                color="#059669"
            ),

            ft.Text(
                f"Existencias: {producto.stock}"
            ),

            ft.Text(
                estado,
                color=colores.get(
                    estado,
                    "#64748B"
                ),
                weight=ft.FontWeight.BOLD
            )

        ]

        if isinstance(
            producto,
            ProductoPerecedero
        ):

            controles.append(
                ft.Text(
                    f"Caducidad: {producto.fecha_caducidad}"
                )
            )

        # Información financiera exclusiva
        # del administrador.

        if self.es_administrador:

            controles.extend([

                ft.Text(
                    f"Costo: ${producto.costo:.2f}"
                ),

                ft.Text(
                    f"Ganancia: ${producto.calcular_ganancia():.2f}"
                ),

                ft.Text(
                    f"Margen: {producto.calcular_margen():.2f}%"
                )

            ])

            if activo:

                controles.append(
                    ft.Row(
                        controls=[

                            ft.Button(
                                content="Editar",
                                icon=ft.Icons.EDIT,
                                on_click=lambda e: (
                                    self.mostrar_formulario(datos)
                                )
                            ),

                            ft.Button(
                                content="Desactivar",
                                color="#DC2626",
                                on_click=lambda e: (
                                    self.confirmar_desactivacion(datos)
                                )
                            )

                        ],
                        wrap=True
                    )
                )

            else:

                controles.append(
                    ft.Button(
                        content="Reactivar producto",
                        icon=ft.Icons.REFRESH,
                        bgcolor="#059669",
                        color="#FFFFFF",
                        on_click=lambda e: (
                            self.reactivar_producto(
                                datos["codigo"]
                            )
                        )
                    )
                )

        return ft.Container(
            content=ft.Column(
                controls=controles,
                spacing=8
            ),
            bgcolor="#FFFFFF",
            padding=20,
            border_radius=15,
            col={"xs": 12, "sm": 6, "lg": 4}
        )

    # =====================================
    # FORMULARIO DE PRODUCTOS
    # =====================================

    def mostrar_formulario(self, producto=None):

        if not self.es_administrador:
            return

        self.producto_editado = producto

        datos = producto or {}

        self.page.clean()

        self.codigo = ft.TextField(
            label="Código del producto",
            value=datos.get("codigo", ""),
            disabled=producto is not None
        )

        self.nombre = ft.TextField(
            label="Nombre del producto",
            value=datos.get("nombre", "")
        )

        self.categoria = ft.TextField(
            label="Categoría",
            value=datos.get("categoria", "")
        )

        self.costo = ft.TextField(
            label="Costo de compra ($)",
            value=str(datos.get("costo", ""))
        )

        self.precio = ft.TextField(
            label="Precio de venta ($)",
            value=str(datos.get("precio", ""))
        )

        self.stock = ft.TextField(
            label="Existencias iniciales",
            value=str(datos.get("stock", 0)),
            disabled=producto is not None
        )

        self.stock_minimo = ft.TextField(
            label="Stock mínimo",
            value=str(datos.get("stock_minimo", 5))
        )

        self.tipo = ft.Dropdown(
            label="Tipo de producto",
            value=datos.get(
                "tipo",
                "No perecedero"
            ),
            options=[

                ft.DropdownOption(
                    key="Perecedero",
                    text="Perecedero"
                ),

                ft.DropdownOption(
                    key="No perecedero",
                    text="No perecedero"
                )

            ],
            on_select=self.cambiar_tipo
        )

        self.fecha = ft.TextField(
            label="Fecha de caducidad",
            hint_text="AAAA-MM-DD",
            value=str(
                datos.get("fecha_caducidad") or ""
            ),
            visible=(
                self.tipo.value == "Perecedero"
            )
        )

        self.error_formulario = ft.Text(
            "",
            color="#DC2626"
        )

        self.boton_guardar = ft.Button(
            content="Guardar producto",
            icon=ft.Icons.SAVE,
            bgcolor="#2563EB",
            color="#FFFFFF",
            on_click=self.guardar_producto
        )

        formulario = ft.Column(
            controls=[

                self.codigo,

                self.nombre,

                self.categoria,

                self.costo,

                self.precio,

                self.stock,

                self.stock_minimo,

                self.tipo,

                self.fecha,

                self.error_formulario,

                ft.Row(
                    controls=[

                        ft.Button(
                            content="Cancelar",
                            on_click=lambda e: self.mostrar()
                        ),

                        self.boton_guardar

                    ],
                    wrap=True
                )

            ],
            spacing=15
        )

        self.page.add(
            ft.Column(
                controls=[

                    ft.Text(
                        "Editar producto"
                        if producto
                        else "Registrar producto",
                        size=30,
                        weight=ft.FontWeight.BOLD
                    ),

                    ft.Container(
                        content=formulario,
                        bgcolor="#FFFFFF",
                        padding=25,
                        border_radius=15,
                        width=650
                    )

                ],
                horizontal_alignment=(
                    ft.CrossAxisAlignment.CENTER
                ),
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

    # =====================================
    # CAMBIAR TIPO DE PRODUCTO
    # =====================================

    def cambiar_tipo(self, e):

        self.fecha.visible = (
            self.tipo.value == "Perecedero"
        )

        self.page.update()

    # =====================================
    # GUARDAR PRODUCTO
    # =====================================

    def guardar_producto(self, e):

        if not self.es_administrador:
            return

        if self.boton_guardar.disabled:
            return

        self.boton_guardar.disabled = True

        self.error_formulario.value = ""

        self.page.update()

        try:

            # Limpiar espacios y tabulaciones.

            codigo = (
                self.codigo.value or ""
            ).strip()

            nombre = (
                self.nombre.value or ""
            ).strip()

            categoria = (
                self.categoria.value or ""
            ).strip()

            costo = (
                self.costo.value or ""
            ).strip()

            precio = (
                self.precio.value or ""
            ).strip()

            stock = (
                self.stock.value or ""
            ).strip()

            stock_minimo = (
                self.stock_minimo.value or ""
            ).strip()

            # Validar campos obligatorios.

            if not codigo:

                raise ValueError(
                    "El código es obligatorio"
                )

            if not nombre:

                raise ValueError(
                    "El nombre es obligatorio"
                )

            if not categoria:

                raise ValueError(
                    "La categoría es obligatoria"
                )

            if not costo or not precio:

                raise ValueError(
                    "Introduce el costo y el precio"
                )

            if not stock or not stock_minimo:

                raise ValueError(
                    "Introduce las existencias y el stock mínimo"
                )

            # Validar existencias.

            try:

                stock = int(stock)

                stock_minimo = int(stock_minimo)

            except ValueError:

                raise ValueError(
                    "Las existencias y el stock mínimo "
                    "deben ser números enteros"
                )

            if stock < 0 or stock_minimo < 0:

                raise ValueError(
                    "Las existencias no pueden ser negativas"
                )

            argumentos = {
                "codigo": codigo,
                "nombre": nombre,
                "categoria": categoria,
                "costo": costo,
                "precio": precio,
                "stock": stock,
                "stock_minimo": stock_minimo
            }

            fecha_caducidad = None

            # Construir producto según su tipo.

            if self.tipo.value == "Perecedero":

                fecha_texto = (
                    self.fecha.value or ""
                ).strip()

                if not fecha_texto:

                    raise ValueError(
                        "La fecha de caducidad es obligatoria"
                    )

                try:

                    fecha_caducidad = date.fromisoformat(
                        fecha_texto
                    )

                    if fecha_caducidad.isoformat() != fecha_texto:

                        raise ValueError()

                except ValueError:

                    raise ValueError(
                        "Introduce una fecha válida "
                        "con el formato AAAA-MM-DD"
                    )

                producto = ProductoPerecedero(
                    **argumentos,
                    fecha_caducidad=fecha_caducidad
                )

            else:

                producto = ProductoNoPerecedero(
                    **argumentos
                )

            # Validar valores monetarios.

            if producto.costo < 0:

                raise ValueError(
                    "El costo no puede ser negativo"
                )

            if producto.precio <= 0:

                raise ValueError(
                    "El precio debe ser mayor a cero"
                )

            # Actualizar producto existente.

            if self.producto_editado:

                resultado = (
                    self.servicio.actualizar_producto(
                        self.producto_editado["codigo"],
                        producto,
                        fecha_caducidad
                    )
                )

            # Registrar producto nuevo.

            else:

                resultado = (
                    self.servicio.registrar_producto(
                        producto,
                        fecha_caducidad
                    )
                )

            if not resultado:

                raise RuntimeError(
                    "No se confirmó el guardado"
                )

        except InvalidOperation:

            self.error_formulario.value = (
                "Introduce valores monetarios válidos"
            )

            self.boton_guardar.disabled = False

            self.page.update()

            return

        except Exception as error:

            self.error_formulario.value = str(error)

            self.boton_guardar.disabled = False

            self.page.update()

            return

        self.estado_filtro = "Activos"

        self.mostrar()

        if not self.mensaje.value:

            self.mensaje.value = (
                "Producto guardado correctamente"
            )

            self.mensaje.color = "#059669"

        self.page.update()

    # =====================================
    # CONFIRMAR DESACTIVACION
    # =====================================

    def confirmar_desactivacion(self, datos):

        if not self.es_administrador:
            return

        self.page.clean()

        self.error_desactivacion = ft.Text(
            "",
            color="#DC2626"
        )

        self.page.add(
            ft.Column(
                controls=[

                    ft.Icon(
                        ft.Icons.WARNING,
                        size=65,
                        color="#EA580C"
                    ),

                    ft.Text(
                        "Desactivar producto",
                        size=28,
                        weight=ft.FontWeight.BOLD
                    ),

                    ft.Text(
                        f"¿Deseas desactivar {datos['nombre']}?"
                    ),

                    ft.Text(
                        "El producto dejará de aparecer "
                        "en el catálogo activo, pero sus "
                        "datos permanecerán guardados."
                    ),

                    self.error_desactivacion,

                    ft.Row(
                        controls=[

                            ft.Button(
                                content="Cancelar",
                                on_click=lambda e: self.mostrar()
                            ),

                            ft.Button(
                                content="Desactivar",
                                bgcolor="#DC2626",
                                color="#FFFFFF",
                                on_click=lambda e: (
                                    self.desactivar_producto(
                                        datos["codigo"]
                                    )
                                )
                            )

                        ],
                        wrap=True
                    )

                ],
                spacing=20,
                scroll=ft.ScrollMode.AUTO,
                expand=True
            )
        )

        self.page.update()

    # =====================================
    # DESACTIVAR PRODUCTO
    # =====================================

    def desactivar_producto(self, codigo):

        if not self.es_administrador:
            return

        try:

            resultado = (
                self.servicio.desactivar_producto(codigo)
            )

            if not resultado:

                raise RuntimeError(
                    "No se confirmó la desactivación"
                )

        except Exception as error:

            self.error_desactivacion.value = str(error)

            self.page.update()

            return

        self.mostrar()

        if not self.mensaje.value:

            self.mensaje.value = (
                "Producto desactivado correctamente"
            )

            self.mensaje.color = "#059669"

        self.page.update()

    # =====================================
    # REACTIVAR PRODUCTO
    # =====================================

    def reactivar_producto(self, codigo):

        if not self.es_administrador:
            return

        try:

            resultado = (
                self.servicio.reactivar_producto(codigo)
            )

            if not resultado:

                raise RuntimeError(
                    "No se confirmó la reactivación"
                )

        except Exception as error:

            self.mensaje.value = str(error)

            self.mensaje.color = "#DC2626"

            self.page.update()

            return

        self.estado_filtro = "Activos"

        self.mostrar()

        if not self.mensaje.value:

            self.mensaje.value = (
                "Producto reactivado correctamente"
            )

            self.mensaje.color = "#059669"

        self.page.update()