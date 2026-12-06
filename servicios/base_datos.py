
from supabase import create_client, Client
from configuracion import SUPABASE_URL, SUPABASE_KEY


class BaseDatos:

    def __init__(self):
        self.__cliente: Client = create_client(
            SUPABASE_URL,
            SUPABASE_KEY
        )

    @property
    def cliente(self):
        return self.__cliente

    def obtener_tabla(self, nombre):
        return self.__cliente.table(nombre)

    def iniciar_sesion(self, correo, contrasena):
        return self.__cliente.auth.sign_in_with_password({
            "email": correo,
            "password": contrasena
        })

    def cerrar_sesion(self):
        self.__cliente.auth.sign_out()

    def obtener_perfil(self, id_usuario):

        respuesta = (
            self.obtener_tabla("perfiles")
            .select("*")
            .eq("id", id_usuario)
            .single()
            .execute()
        )

        return respuesta.data
