from decimal import Decimal
from datetime import date, datetime


class ServicioReportes:

    def __init__(self, autenticacion):

        self.__autenticacion = autenticacion
        self.__base_datos = autenticacion.base_datos

    def verificar_acceso(self):

        if not self.__autenticacion.sesion_activa():

            raise PermissionError(
                "Debes iniciar sesión."
            )

        usuario = (
            self.__autenticacion.obtener_usuario_actual()
        )

        if usuario.obtener_rol() != "Administrador":

            raise PermissionError(
                "Los reportes son exclusivos del administrador."
            )

        if not self.__autenticacion.verificar_permiso(
            "ver_reportes"
        ):

            raise PermissionError(
                "No tienes permiso para consultar reportes."
            )

    def validar_fechas(
        self,
        fecha_inicio=None,
        fecha_fin=None
    ):

        try:

            inicio = (
                date.fromisoformat(str(fecha_inicio))
                if fecha_inicio else None
            )

            fin = (
                date.fromisoformat(str(fecha_fin))
                if fecha_fin else None
            )

        except (ValueError, TypeError):

            raise ValueError(
                "Las fechas deben tener el formato AAAA-MM-DD."
            )

        if inicio and fin and inicio > fin:

            raise ValueError(
                "La fecha inicial no puede superar la final."
            )

        return inicio, fin

    def obtener_reportes(
        self,
        fecha_inicio=None,
        fecha_fin=None
    ):

        self.verificar_acceso()

        inicio, fin = self.validar_fechas(
            fecha_inicio,
            fecha_fin
        )

        parametros = {
            "p_fecha_inicio": (
                inicio.isoformat() if inicio else None
            ),
            "p_fecha_fin": (
                fin.isoformat() if fin else None
            )
        }

        respuesta = (
            self.__base_datos.cliente
            .rpc(
                "obtener_reportes_financieros",
                parametros
            )
            .execute()
        )

        datos = respuesta.data

        if not isinstance(datos, dict):

            raise ValueError(
                "No se recibió un reporte válido."
            )

        return self.procesar_reportes(datos)

    def procesar_reportes(self, datos):

        reporte = {
            "total_ventas": int(
                datos.get("total_ventas") or 0
            ),

            "unidades_vendidas": int(
                datos.get("unidades_vendidas") or 0
            ),

            "subtotal": self.convertir_decimal(
                datos.get("subtotal")
            ),

            "descuentos": self.convertir_decimal(
                datos.get("descuentos")
            ),

            "ingresos": self.convertir_decimal(
                datos.get("ingresos")
            ),

            "costos": self.convertir_decimal(
                datos.get("costos")
            ),

            "ganancia_bruta": self.convertir_decimal(
                datos.get("ganancia_bruta")
            ),

            "margen_bruto": self.convertir_decimal(
                datos.get("margen_bruto")
            ),

            "ticket_promedio": self.convertir_decimal(
                datos.get("ticket_promedio")
            ),

            "productos_mas_vendidos": [],

            "ventas_diarias": [],

            "metodos_pago": []
        }

        for producto in (
            datos.get("productos_mas_vendidos") or []
        ):

            importe = self.convertir_decimal(
                producto.get("importe")
            )

            costo = self.convertir_decimal(
                producto.get("costo")
            )

            reporte["productos_mas_vendidos"].append({

                "codigo": producto.get("codigo"),

                "nombre": producto.get(
                    "nombre",
                    "Producto desconocido"
                ),

                "unidades": int(
                    producto.get("unidades") or 0
                ),

                "importe": importe,

                "costo": costo,

                "ganancia_antes_descuentos": (
                    importe - costo
                )

            })

        for venta in (
            datos.get("ventas_diarias") or []
        ):

            reporte["ventas_diarias"].append({

                "dia": venta.get("dia"),

                "ventas": int(
                    venta.get("ventas") or 0
                ),

                "ingresos": self.convertir_decimal(
                    venta.get("ingresos")
                )

            })

        for metodo in (
            datos.get("metodos_pago") or []
        ):

            reporte["metodos_pago"].append({

                "metodo_pago": metodo.get(
                    "metodo_pago"
                ),

                "ventas": int(
                    metodo.get("ventas") or 0
                ),

                "importe": self.convertir_decimal(
                    metodo.get("importe")
                )

            })

        return reporte

    def convertir_decimal(self, valor):

        return Decimal(
            str(valor if valor is not None else 0)
        )

    def obtener_reporte_hoy(self):

        hoy = date.today()

        return self.obtener_reportes(
            hoy,
            hoy
        )

    def obtener_reporte_mes(self):

        hoy = date.today()

        primer_dia = hoy.replace(day=1)

        return self.obtener_reportes(
            primer_dia,
            hoy
        )

    def obtener_reporte_anual(self):

        hoy = date.today()

        primer_dia = hoy.replace(
            month=1,
            day=1
        )

        return self.obtener_reportes(
            primer_dia,
            hoy
        )

    def obtener_reporte_general(self):

        return self.obtener_reportes()

    def formatear_moneda(self, cantidad):

        cantidad = self.convertir_decimal(
            cantidad
        )

        return f"${cantidad:,.2f}"

    def formatear_porcentaje(self, cantidad):

        cantidad = self.convertir_decimal(
            cantidad
        )

        return f"{cantidad:,.2f}%"

    def formatear_fecha(self, fecha):

        if not fecha:

            return "Sin fecha"

        try:

            fecha_convertida = datetime.strptime(
                str(fecha),
                "%Y-%m-%d"
            )

            return fecha_convertida.strftime(
                "%d/%m/%Y"
            )

        except (ValueError, TypeError):

            return str(fecha)