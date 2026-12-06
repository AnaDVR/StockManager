
from abc import ABC, abstractmethod


class Usuario(ABC):

    def __init__(self, id_usuario, nombre, correo):
        self.__id_usuario = id_usuario
        self.__nombre = nombre
        self.__correo = correo

    @property
    def id_usuario(self):
        return self.__id_usuario

    @property
    def nombre(self):
        return self.__nombre

    @nombre.setter
    def nombre(self, nuevo_nombre):
        if not nuevo_nombre.strip():
            raise ValueError("El nombre no puede estar vacío")
        self.__nombre = nuevo_nombre

    @property
    def correo(self):
        return self.__correo

    @abstractmethod
    def obtener_rol(self):
        pass

    @abstractmethod
    def obtener_permisos(self):
        pass

    def tiene_permiso(self, permiso):
        return permiso in self.obtener_permisos()

    def mostrar_informacion(self):
        return {
            "id": self.id_usuario,
            "nombre": self.nombre,
            "correo": self.correo,
            "rol": self.obtener_rol()
        }
