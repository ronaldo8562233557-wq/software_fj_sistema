"""
=============================================================================
SISTEMA INTEGRAL DE GESTIÓN DE CLIENTES, SERVICIOS Y RESERVAS
Empresa: Software FJ
=============================================================================
Descripción:
    Sistema orientado a objetos que gestiona clientes, servicios y reservas
    sin uso de bases de datos. Implementa abstracción, herencia, polimorfismo,
    encapsulación y manejo avanzado de excepciones.

Autores: Equipo de cinco (5) estudiantes
Curso:   Programación Orientada a Objetos
=============================================================================
"""

# ── Importaciones estándar ──────────────────────────────────────────────────
import os           # Manejo de rutas y sistema operativo
import re           # Expresiones regulares para validaciones
import uuid         # Generación de identificadores únicos
import logging      # Registro de eventos en archivo de logs
from abc import ABC, abstractmethod   # Clases abstractas
from datetime import datetime, date   # Manejo de fechas y horas
from typing import Optional, List     # Anotaciones de tipo


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 1 – CONFIGURACIÓN DEL SISTEMA DE LOGS
# ══════════════════════════════════════════════════════════════════════════════

def configurar_logs(ruta: str = "software_fj_eventos.log") -> logging.Logger:
    """
    Configura y retorna el logger del sistema.
    Registra simultáneamente en archivo y en consola.

    Args:
        ruta (str): Ruta del archivo de log.

    Returns:
        logging.Logger: Instancia del logger configurado.
    """
    logger = logging.getLogger("SoftwareFJ")   # Nombre único del logger
    logger.setLevel(logging.DEBUG)             # Captura todos los niveles

    # Formato detallado para cada entrada del log
    formato = logging.Formatter(
        fmt="%(asctime)s | %(levelname)-8s | %(name)s | %(message)s",
        datefmt="%Y-%m-%d %H:%M:%S"
    )

    # Handler para escribir en archivo (modo 'a' = append, no sobreescribe)
    manejador_archivo = logging.FileHandler(ruta, encoding="utf-8", mode="a")
    manejador_archivo.setLevel(logging.DEBUG)
    manejador_archivo.setFormatter(formato)

    # Handler para mostrar en consola solo WARNING y superiores
    manejador_consola = logging.StreamHandler()
    manejador_consola.setLevel(logging.WARNING)
    manejador_consola.setFormatter(formato)

    # Evitar duplicar handlers si la función se llama varias veces
    if not logger.handlers:
        logger.addHandler(manejador_archivo)
        logger.addHandler(manejador_consola)

    return logger


# Instancia global del logger; usada en todo el módulo
logger = configurar_logs()


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 2 – EXCEPCIONES PERSONALIZADAS
# ══════════════════════════════════════════════════════════════════════════════

class ErrorSistemaFJ(Exception):
    """
    Excepción base del sistema Software FJ.
    Todas las excepciones personalizadas heredan de esta clase,
    lo que permite capturar cualquier error del sistema con un solo except.
    """

    def __init__(self, mensaje: str, codigo: str = "ERR_GENERAL"):
        """
        Args:
            mensaje (str): Descripción legible del error.
            codigo  (str): Código interno para clasificar el tipo de error.
        """
        super().__init__(mensaje)          # Llama al constructor de Exception
        self.codigo = codigo               # Código identificador del error
        self.timestamp = datetime.now()    # Marca temporal del momento del error
        # Registrar automáticamente en el log al instanciar la excepción
        logger.error(f"[{self.codigo}] {mensaje}")


class ErrorValidacionCliente(ErrorSistemaFJ):
    """Se lanza cuando los datos de un cliente son inválidos o incompletos."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_CLIENTE")


class ErrorServicioNoDisponible(ErrorSistemaFJ):
    """Se lanza cuando un servicio no está disponible o no existe."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_SERVICIO")


class ErrorReservaInvalida(ErrorSistemaFJ):
    """Se lanza cuando una reserva no puede crearse por parámetros incorrectos."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_RESERVA")


class ErrorOperacionNoPermitida(ErrorSistemaFJ):
    """Se lanza cuando se intenta una operación no permitida en el estado actual."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_OPERACION")


class ErrorCalculoCosto(ErrorSistemaFJ):
    """Se lanza cuando hay inconsistencias en el cálculo del costo de un servicio."""

    def __init__(self, mensaje: str):
        super().__init__(mensaje, "ERR_COSTO")


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 3 – CLASE ABSTRACTA BASE: EntidadSistema
# ══════════════════════════════════════════════════════════════════════════════

class EntidadSistema(ABC):
    """
    Clase abstracta que representa cualquier entidad gestionada por el sistema.
    Establece el contrato mínimo que deben cumplir Cliente, Servicio y Reserva.
    Implementa: ABSTRACCIÓN.
    """

    def __init__(self):
        # Identificador único universal generado automáticamente
        self._id: str = str(uuid.uuid4())[:8].upper()
        # Fecha y hora de creación de la entidad
        self._fecha_creacion: datetime = datetime.now()

    # ── Propiedades de solo lectura ──────────────────────────────────────────

    @property
    def id(self) -> str:
        """Retorna el identificador único de la entidad."""
        return self._id

    @property
    def fecha_creacion(self) -> datetime:
        """Retorna la fecha y hora en que fue creada la entidad."""
        return self._fecha_creacion

    # ── Métodos abstractos que DEBEN implementar las subclases ───────────────

    @abstractmethod
    def validar(self) -> bool:
        """
        Valida la integridad de los datos de la entidad.
        Returns:
            bool: True si todos los datos son válidos.
        Raises:
            ErrorSistemaFJ: Si algún dato es inválido.
        """
        pass

    @abstractmethod
    def describir(self) -> str:
        """
        Retorna una descripción textual detallada de la entidad.
        Returns:
            str: Descripción formateada.
        """
        pass

    def __str__(self) -> str:
        """Representación en cadena usando el método describir()."""
        return self.describir()


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 4 – CLASE CLIENTE
# ══════════════════════════════════════════════════════════════════════════════

class Cliente(EntidadSistema):
    """
    Representa un cliente de Software FJ.
    Implementa: ENCAPSULACIÓN (atributos privados con propiedades),
                HERENCIA (hereda de EntidadSistema).

    Atributos privados:
        _nombre    : Nombre completo del cliente.
        _email     : Correo electrónico único del cliente.
        _telefono  : Número telefónico de contacto.
        _activo    : Estado lógico (activo / inactivo).
        _reservas  : Lista interna de reservas asociadas al cliente.
    """

    # Patrón de email válido (RFC simplificado)
    _PATRON_EMAIL = re.compile(r"^[\w\.\+\-]+@[\w\-]+\.[a-zA-Z]{2,}$")
    # Patrón de teléfono: 7 a 15 dígitos, permite + y espacios
    _PATRON_TELEFONO = re.compile(r"^\+?[\d\s\-]{7,15}$")

    def __init__(self, nombre: str, email: str, telefono: str):
        """
        Crea un nuevo cliente con validación inmediata de sus datos.

        Args:
            nombre   (str): Nombre completo (mín. 3 caracteres).
            email    (str): Correo electrónico válido.
            telefono (str): Número de teléfono válido.

        Raises:
            ErrorValidacionCliente: Si algún dato no supera la validación.
        """
        super().__init__()                    # Genera ID y fecha de creación
        self._nombre: str = ""               # Se asignan vacíos antes de validar
        self._email: str = ""
        self._telefono: str = ""
        self._activo: bool = True            # Todo cliente inicia activo
        self._reservas: List = []            # Lista interna de reservas

        # Asignación a través de setters para aplicar validaciones
        self.nombre = nombre
        self.email = email
        self.telefono = telefono

        # Registrar creación exitosa en el log
        logger.info(f"Cliente creado: ID={self._id} | Nombre={self._nombre}")

    # ── Propiedades con getter y setter (ENCAPSULACIÓN) ──────────────────────

    @property
    def nombre(self) -> str:
        return self._nombre

    @nombre.setter
    def nombre(self, valor: str):
        """Valida y asigna el nombre del cliente."""
        if not isinstance(valor, str) or len(valor.strip()) < 3:
            raise ErrorValidacionCliente(
                f"Nombre inválido: '{valor}'. Debe tener al menos 3 caracteres."
            )
        self._nombre = valor.strip().title()   # Capitaliza cada palabra

    @property
    def email(self) -> str:
        return self._email

    @email.setter
    def email(self, valor: str):
        """Valida y asigna el email usando expresión regular."""
        if not isinstance(valor, str) or not self._PATRON_EMAIL.match(valor.strip()):
            raise ErrorValidacionCliente(
                f"Email inválido: '{valor}'. Formato esperado: usuario@dominio.com"
            )
        self._email = valor.strip().lower()

    @property
    def telefono(self) -> str:
        return self._telefono

    @telefono.setter
    def telefono(self, valor: str):
        """Valida y asigna el teléfono usando expresión regular."""
        if not isinstance(valor, str) or not self._PATRON_TELEFONO.match(valor.strip()):
            raise ErrorValidacionCliente(
                f"Teléfono inválido: '{valor}'. Debe tener entre 7 y 15 dígitos."
            )
        self._telefono = valor.strip()

    @property
    def activo(self) -> bool:
        return self._activo

    @property
    def reservas(self) -> List:
        """Retorna una copia de la lista interna para preservar encapsulación."""
        return list(self._reservas)

    # ── Métodos públicos ─────────────────────────────────────────────────────

    def agregar_reserva(self, reserva) -> None:
        """Agrega una reserva a la lista interna del cliente."""
        self._reservas.append(reserva)
        logger.info(f"Reserva {reserva.id} vinculada al cliente {self._id}")

    def desactivar(self) -> None:
        """Desactiva el cliente, impidiendo nuevas reservas."""
        self._activo = False
        logger.warning(f"Cliente desactivado: {self._id} - {self._nombre}")

    def validar(self) -> bool:
        """
        Implementación del método abstracto. Verifica estado del cliente.

        Returns:
            bool: True si el cliente tiene todos los datos requeridos.
        Raises:
            ErrorValidacionCliente: Si algún dato está vacío o es inválido.
        """
        try:
            if not self._nombre:
                raise ErrorValidacionCliente("El nombre no puede estar vacío.")
            if not self._email:
                raise ErrorValidacionCliente("El email no puede estar vacío.")
            if not self._telefono:
                raise ErrorValidacionCliente("El teléfono no puede estar vacío.")
            return True
        except ErrorValidacionCliente:
            raise    # Re-lanza para que el llamador pueda manejarlo

    def describir(self) -> str:
        """Descripción completa y formateada del cliente."""
        estado = "ACTIVO" if self._activo else "INACTIVO"
        return (
            f"┌─ CLIENTE ────────────────────────────────\n"
            f"│  ID       : {self._id}\n"
            f"│  Nombre   : {self._nombre}\n"
            f"│  Email    : {self._email}\n"
            f"│  Teléfono : {self._telefono}\n"
            f"│  Estado   : {estado}\n"
            f"│  Reservas : {len(self._reservas)}\n"
            f"└──────────────────────────────────────────"
        )


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 5 – CLASE ABSTRACTA: Servicio  +  TRES SERVICIOS ESPECIALIZADOS
# ══════════════════════════════════════════════════════════════════════════════

class Servicio(EntidadSistema, ABC):
    """
    Clase abstracta que representa un servicio ofrecido por Software FJ.
    Implementa: ABSTRACCIÓN, HERENCIA (base para los tres servicios).
    Las subclases deben implementar: calcular_costo() y describir().
    """

    # Tasa de IVA vigente (19 %)
    TASA_IVA: float = 0.19

    def __init__(self, nombre: str, precio_base: float, disponible: bool = True):
        """
        Args:
            nombre      (str)  : Nombre del servicio.
            precio_base (float): Precio base por unidad (hora, día, sesión).
            disponible  (bool) : Si el servicio puede ser reservado.

        Raises:
            ErrorServicioNoDisponible: Si el precio base es negativo o cero.
        """
        super().__init__()
        if precio_base <= 0:
            raise ErrorServicioNoDisponible(
                f"Precio base inválido ({precio_base}). Debe ser mayor que cero."
            )
        self._nombre: str = nombre.strip()
        self._precio_base: float = precio_base
        self._disponible: bool = disponible
        logger.info(f"Servicio creado: {self._nombre} | Base=${self._precio_base:.2f}")

    # ── Propiedades ──────────────────────────────────────────────────────────

    @property
    def nombre(self) -> str:
        return self._nombre

    @property
    def precio_base(self) -> float:
        return self._precio_base

    @property
    def disponible(self) -> bool:
        return self._disponible

    @disponible.setter
    def disponible(self, valor: bool):
        self._disponible = valor

    # ── Método abstracto central ─────────────────────────────────────────────

    @abstractmethod
    def calcular_costo(self, duracion: float, con_iva: bool = False,
                       descuento: float = 0.0) -> float:
        """
        Calcula el costo total del servicio (POLIMORFISMO).

        Args:
            duracion  (float): Unidades de tiempo contratadas.
            con_iva   (bool) : Si se aplica IVA al costo.
            descuento (float): Porcentaje de descuento (0.0 – 1.0).

        Returns:
            float: Costo total calculado.
        """
        pass

    # ── Método concreto compartido ────────────────────────────────────────────

    def validar(self) -> bool:
        """Verifica que el servicio tenga nombre y precio base válidos."""
        try:
            if not self._nombre:
                raise ErrorServicioNoDisponible("El servicio no tiene nombre.")
            if self._precio_base <= 0:
                raise ErrorCalculoCosto("Precio base debe ser positivo.")
            if not self._disponible:
                raise ErrorServicioNoDisponible(
                    f"El servicio '{self._nombre}' no está disponible actualmente."
                )
            return True
        except (ErrorServicioNoDisponible, ErrorCalculoCosto):
            raise

    def _aplicar_modificadores(self, costo_base: float,
                                con_iva: bool, descuento: float) -> float:
        """
        Método auxiliar protegido: aplica descuento e IVA sobre un costo base.
        Evitar duplicar esta lógica en cada subclase.

        Args:
            costo_base (float): Costo antes de modificadores.
            con_iva    (bool) : Aplicar IVA.
            descuento  (float): Porcentaje de descuento (0.0 – 1.0).

        Returns:
            float: Costo final modificado.

        Raises:
            ErrorCalculoCosto: Si el descuento está fuera del rango permitido.
        """
        if not (0.0 <= descuento <= 1.0):
            raise ErrorCalculoCosto(
                f"Descuento {descuento} fuera de rango. Debe estar entre 0.0 y 1.0."
            )
        costo = costo_base * (1 - descuento)   # Aplica descuento
        if con_iva:
            costo *= (1 + self.TASA_IVA)        # Aplica IVA
        return round(costo, 2)                 # Redondea a 2 decimales


# ─────────────────────────────────────────────────────────────────────────────
# 5.1  SERVICIO ESPECIALIZADO 1: ReservaSala
# ─────────────────────────────────────────────────────────────────────────────

class ReservaSala(Servicio):
    """
    Servicio de reserva de salas de reuniones o conferencias.
    El costo se calcula por horas. Capacidad mínima: 5 personas.
    Implementa: POLIMORFISMO (sobreescribe calcular_costo y describir).
    """

    def __init__(self, nombre: str, precio_hora: float,
                 capacidad: int, equipada: bool = False):
        """
        Args:
            nombre      (str) : Nombre o código de la sala.
            precio_hora (float): Precio por hora de uso.
            capacidad   (int) : Número máximo de personas.
            equipada    (bool): Si la sala tiene equipos audiovisuales incluidos.

        Raises:
            ErrorServicioNoDisponible: Si capacidad < 1.
        """
        super().__init__(nombre, precio_hora)
        if capacidad < 1:
            raise ErrorServicioNoDisponible(
                f"Capacidad inválida ({capacidad}). Debe ser al menos 1."
            )
        self._capacidad: int = capacidad
        self._equipada: bool = equipada

    @property
    def capacidad(self) -> int:
        return self._capacidad

    def calcular_costo(self, duracion: float,
                       con_iva: bool = False, descuento: float = 0.0) -> float:
        """
        Calcula costo de la sala por horas.
        Si la sala está equipada, se agrega un 15 % adicional.

        Args:
            duracion (float): Horas de uso (debe ser > 0).

        Returns:
            float: Costo total.

        Raises:
            ErrorCalculoCosto: Si la duración no es positiva.
        """
        if duracion <= 0:
            raise ErrorCalculoCosto(
                f"Duración inválida ({duracion}h). Debe ser mayor que cero."
            )
        # Costo base = precio_hora × horas
        costo = self._precio_base * duracion
        # Recargo del 15 % si la sala incluye equipos
        if self._equipada:
            costo *= 1.15
        return self._aplicar_modificadores(costo, con_iva, descuento)

    def describir(self) -> str:
        equipada_txt = "Sí (recargo 15%)" if self._equipada else "No"
        disponible_txt = "DISPONIBLE" if self._disponible else "NO DISPONIBLE"
        return (
            f"┌─ SALA ───────────────────────────────────\n"
            f"│  ID          : {self._id}\n"
            f"│  Nombre      : {self._nombre}\n"
            f"│  Precio/hora : ${self._precio_base:.2f}\n"
            f"│  Capacidad   : {self._capacidad} personas\n"
            f"│  Equipada    : {equipada_txt}\n"
            f"│  Estado      : {disponible_txt}\n"
            f"└──────────────────────────────────────────"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 5.2  SERVICIO ESPECIALIZADO 2: AlquilerEquipo
# ─────────────────────────────────────────────────────────────────────────────

class AlquilerEquipo(Servicio):
    """
    Servicio de alquiler de equipos tecnológicos (laptops, proyectores, etc.).
    El costo se calcula por días de alquiler.
    Implementa: POLIMORFISMO.
    """

    def __init__(self, nombre: str, precio_dia: float,
                 tipo_equipo: str, cantidad_disponible: int = 1):
        """
        Args:
            nombre               (str)  : Nombre del equipo.
            precio_dia           (float): Precio por día de alquiler.
            tipo_equipo          (str)  : Categoría del equipo (laptop, proyector…).
            cantidad_disponible  (int)  : Unidades disponibles para alquilar.

        Raises:
            ErrorServicioNoDisponible: Si cantidad_disponible < 1.
        """
        super().__init__(nombre, precio_dia)
        if cantidad_disponible < 1:
            raise ErrorServicioNoDisponible(
                f"Cantidad disponible inválida ({cantidad_disponible})."
            )
        self._tipo_equipo: str = tipo_equipo.strip()
        self._cantidad_disponible: int = cantidad_disponible

    @property
    def cantidad_disponible(self) -> int:
        return self._cantidad_disponible

    def calcular_costo(self, duracion: float,
                       con_iva: bool = False, descuento: float = 0.0) -> float:
        """
        Calcula costo por días de alquiler.
        Descuento automático del 10 % para alquileres de 7 días o más.

        Args:
            duracion (float): Días de alquiler (entero > 0).

        Returns:
            float: Costo total.

        Raises:
            ErrorCalculoCosto: Si la duración es inválida.
        """
        if duracion <= 0 or not isinstance(duracion, (int, float)):
            raise ErrorCalculoCosto(
                f"Duración inválida ({duracion} días). Debe ser un número positivo."
            )
        # Descuento automático por volumen (7+ días)
        descuento_auto = 0.10 if duracion >= 7 else 0.0
        # El descuento manual se suma al automático (sin superar 1.0)
        descuento_total = min(descuento + descuento_auto, 1.0)
        costo = self._precio_base * duracion
        return self._aplicar_modificadores(costo, con_iva, descuento_total)

    def describir(self) -> str:
        disponible_txt = "DISPONIBLE" if self._disponible else "NO DISPONIBLE"
        return (
            f"┌─ EQUIPO ─────────────────────────────────\n"
            f"│  ID          : {self._id}\n"
            f"│  Nombre      : {self._nombre}\n"
            f"│  Tipo        : {self._tipo_equipo}\n"
            f"│  Precio/día  : ${self._precio_base:.2f}\n"
            f"│  Unidades    : {self._cantidad_disponible}\n"
            f"│  Estado      : {disponible_txt}\n"
            f"└──────────────────────────────────────────"
        )


# ─────────────────────────────────────────────────────────────────────────────
# 5.3  SERVICIO ESPECIALIZADO 3: AsesoriaEspecializada
# ─────────────────────────────────────────────────────────────────────────────

class AsesoriaEspecializada(Servicio):
    """
    Servicio de asesoría técnica o profesional por sesiones.
    El costo se calcula por número de sesiones de 1 hora cada una.
    Implementa: POLIMORFISMO.
    """

    # Áreas de especialización válidas
    AREAS_VALIDAS = {
        "software", "hardware", "redes", "seguridad",
        "bases de datos", "inteligencia artificial", "gestión de proyectos"
    }

    def __init__(self, nombre: str, precio_sesion: float,
                 area: str, nivel: str = "básico"):
        """
        Args:
            nombre        (str)  : Nombre de la asesoría.
            precio_sesion (float): Precio por sesión de una hora.
            area          (str)  : Área de especialización.
            nivel         (str)  : Nivel ('básico', 'intermedio', 'avanzado').

        Raises:
            ErrorServicioNoDisponible: Si el área o nivel son inválidos.
        """
        super().__init__(nombre, precio_sesion)
        area_lower = area.strip().lower()
        if area_lower not in self.AREAS_VALIDAS:
            raise ErrorServicioNoDisponible(
                f"Área '{area}' no válida. Opciones: {self.AREAS_VALIDAS}"
            )
        nivel_lower = nivel.strip().lower()
        if nivel_lower not in ("básico", "intermedio", "avanzado"):
            raise ErrorServicioNoDisponible(
                f"Nivel '{nivel}' no válido. Opciones: básico, intermedio, avanzado."
            )
        self._area: str = area_lower
        self._nivel: str = nivel_lower

    # Multiplicadores de precio según el nivel de la asesoría
    _MULTIPLICADOR_NIVEL = {"básico": 1.0, "intermedio": 1.3, "avanzado": 1.6}

    def calcular_costo(self, duracion: float,
                       con_iva: bool = False, descuento: float = 0.0) -> float:
        """
        Calcula costo total de asesorías por número de sesiones.
        El precio se ajusta según el nivel de la asesoría.

        Args:
            duracion (float): Número de sesiones (debe ser ≥ 1).

        Returns:
            float: Costo total.

        Raises:
            ErrorCalculoCosto: Si el número de sesiones es inválido.
        """
        if duracion < 1:
            raise ErrorCalculoCosto(
                f"Número de sesiones inválido ({duracion}). Mínimo: 1 sesión."
            )
        # Ajusta precio base según el nivel de dificultad
        multiplicador = self._MULTIPLICADOR_NIVEL.get(self._nivel, 1.0)
        costo = self._precio_base * multiplicador * duracion
        return self._aplicar_modificadores(costo, con_iva, descuento)

    def describir(self) -> str:
        disponible_txt = "DISPONIBLE" if self._disponible else "NO DISPONIBLE"
        return (
            f"┌─ ASESORÍA ───────────────────────────────\n"
            f"│  ID            : {self._id}\n"
            f"│  Nombre        : {self._nombre}\n"
            f"│  Área          : {self._area.capitalize()}\n"
            f"│  Nivel         : {self._nivel.capitalize()}\n"
            f"│  Precio/sesión : ${self._precio_base:.2f}\n"
            f"│  Estado        : {disponible_txt}\n"
            f"└──────────────────────────────────────────"
        )


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 6 – CLASE RESERVA
# ══════════════════════════════════════════════════════════════════════════════

class Reserva(EntidadSistema):
    """
    Representa una reserva que asocia un Cliente con un Servicio.
    Implementa: HERENCIA, ENCAPSULACIÓN, MANEJO DE EXCEPCIONES.

    Estados posibles de la reserva:
        PENDIENTE  → estado inicial al crear la reserva.
        CONFIRMADA → después de confirmar() exitosamente.
        CANCELADA  → después de cancelar().
        PROCESADA  → después de procesar() (servicio entregado).
    """

    # Constantes de estado (evita strings duplicados en el código)
    ESTADO_PENDIENTE  = "PENDIENTE"
    ESTADO_CONFIRMADA = "CONFIRMADA"
    ESTADO_CANCELADA  = "CANCELADA"
    ESTADO_PROCESADA  = "PROCESADA"

    def __init__(self, cliente: Cliente, servicio: Servicio,
                 duracion: float, con_iva: bool = False, descuento: float = 0.0):
        """
        Args:
            cliente   (Cliente) : Objeto cliente válido.
            servicio  (Servicio): Objeto servicio válido.
            duracion  (float)   : Duración (horas, días o sesiones según servicio).
            con_iva   (bool)    : Si se aplica IVA al cálculo.
            descuento (float)   : Descuento porcentual (0.0 – 1.0).

        Raises:
            ErrorReservaInvalida       : Si cliente o servicio son inválidos.
            ErrorServicioNoDisponible  : Si el servicio no está disponible.
        """
        super().__init__()

        # ── Validación del cliente ──────────────────────────────────────────
        try:
            if not isinstance(cliente, Cliente):
                raise ErrorReservaInvalida("El parámetro 'cliente' debe ser una instancia de Cliente.")
            cliente.validar()   # Dispara excepción si el cliente tiene datos inválidos
        except ErrorValidacionCliente as exc:
            # Encadenamiento de excepción: la causa original se preserva
            raise ErrorReservaInvalida(
                f"No se puede crear la reserva: cliente inválido. Detalle: {exc}"
            ) from exc

        # ── Validación del servicio ─────────────────────────────────────────
        try:
            if not isinstance(servicio, Servicio):
                raise ErrorReservaInvalida("El parámetro 'servicio' debe ser una instancia de Servicio.")
            servicio.validar()
        except ErrorServicioNoDisponible as exc:
            raise ErrorReservaInvalida(
                f"Servicio no disponible: {exc}"
            ) from exc

        # ── Validación de duración ─────────────────────────────────────────
        if duracion <= 0:
            raise ErrorReservaInvalida(
                f"Duración inválida ({duracion}). Debe ser un valor positivo."
            )

        # ── Asignación de atributos ────────────────────────────────────────
        self._cliente: Cliente = cliente
        self._servicio: Servicio = servicio
        self._duracion: float = duracion
        self._con_iva: bool = con_iva
        self._descuento: float = descuento
        self._estado: str = self.ESTADO_PENDIENTE
        self._costo_total: float = 0.0       # Se calcula al confirmar
        self._fecha_confirmacion: Optional[datetime] = None

        # Registrar la reserva en el historial del cliente
        cliente.agregar_reserva(self)
        logger.info(
            f"Reserva creada: ID={self._id} | "
            f"Cliente={cliente.nombre} | Servicio={servicio.nombre}"
        )

    # ── Propiedades ──────────────────────────────────────────────────────────

    @property
    def estado(self) -> str:
        return self._estado

    @property
    def costo_total(self) -> float:
        return self._costo_total

    @property
    def cliente(self) -> Cliente:
        return self._cliente

    @property
    def servicio(self) -> Servicio:
        return self._servicio

    # ── Métodos de ciclo de vida ──────────────────────────────────────────────

    def confirmar(self) -> float:
        """
        Confirma la reserva: calcula el costo y cambia estado a CONFIRMADA.

        Returns:
            float: Costo total calculado.

        Raises:
            ErrorOperacionNoPermitida : Si la reserva no está en estado PENDIENTE.
            ErrorCalculoCosto         : Si ocurre un error en el cálculo.
        """
        try:
            # Solo se pueden confirmar reservas en estado PENDIENTE
            if self._estado != self.ESTADO_PENDIENTE:
                raise ErrorOperacionNoPermitida(
                    f"No se puede confirmar la reserva {self._id}. "
                    f"Estado actual: {self._estado}. Se requiere: PENDIENTE."
                )
            # Calcular costo delegando al método polimórfico del servicio
            self._costo_total = self._servicio.calcular_costo(
                self._duracion, self._con_iva, self._descuento
            )
            self._estado = self.ESTADO_CONFIRMADA
            self._fecha_confirmacion = datetime.now()
            logger.info(
                f"Reserva CONFIRMADA: {self._id} | "
                f"Costo=${self._costo_total:.2f}"
            )
            return self._costo_total

        except ErrorCalculoCosto as exc:
            logger.error(f"Error al calcular costo en reserva {self._id}: {exc}")
            raise    # Re-lanza para que el llamador decida cómo manejarla
        else:
            # Este bloque solo ejecuta si NO hubo excepción
            logger.debug(f"Reserva {self._id} confirmada sin errores.")
        finally:
            # Este bloque SIEMPRE ejecuta (con o sin excepción)
            logger.debug(f"Proceso de confirmación finalizado para reserva {self._id}.")

    def cancelar(self, motivo: str = "Sin motivo especificado") -> None:
        """
        Cancela la reserva. Solo se pueden cancelar reservas PENDIENTE o CONFIRMADA.

        Args:
            motivo (str): Razón de la cancelación.

        Raises:
            ErrorOperacionNoPermitida: Si la reserva ya fue procesada o cancelada.
        """
        try:
            if self._estado in (self.ESTADO_CANCELADA, self.ESTADO_PROCESADA):
                raise ErrorOperacionNoPermitida(
                    f"No se puede cancelar la reserva {self._id}. "
                    f"Estado actual: {self._estado}."
                )
            self._estado = self.ESTADO_CANCELADA
            logger.warning(
                f"Reserva CANCELADA: {self._id} | Motivo: {motivo}"
            )
        except ErrorOperacionNoPermitida:
            raise

    def procesar(self) -> None:
        """
        Marca la reserva como procesada (servicio entregado).
        Solo se pueden procesar reservas CONFIRMADAS.

        Raises:
            ErrorOperacionNoPermitida: Si la reserva no está confirmada.
        """
        try:
            if self._estado != self.ESTADO_CONFIRMADA:
                raise ErrorOperacionNoPermitida(
                    f"No se puede procesar la reserva {self._id}. "
                    f"Estado actual: {self._estado}. Se requiere: CONFIRMADA."
                )
            self._estado = self.ESTADO_PROCESADA
            logger.info(f"Reserva PROCESADA: {self._id}")
        except ErrorOperacionNoPermitida:
            raise

    # ── Métodos abstractos implementados ─────────────────────────────────────

    def validar(self) -> bool:
        """Verifica que la reserva tenga todos sus datos esenciales."""
        if not self._cliente or not self._servicio:
            raise ErrorReservaInvalida("Reserva sin cliente o servicio asignado.")
        if self._duracion <= 0:
            raise ErrorReservaInvalida("Duración de reserva inválida.")
        return True

    def describir(self) -> str:
        """Descripción completa y formateada de la reserva."""
        confirmacion = (
            self._fecha_confirmacion.strftime("%Y-%m-%d %H:%M:%S")
            if self._fecha_confirmacion else "N/A"
        )
        iva_txt = "Sí" if self._con_iva else "No"
        return (
            f"┌─ RESERVA ────────────────────────────────\n"
            f"│  ID            : {self._id}\n"
            f"│  Estado        : {self._estado}\n"
            f"│  Cliente       : {self._cliente.nombre} (ID: {self._cliente.id})\n"
            f"│  Servicio      : {self._servicio.nombre}\n"
            f"│  Duración      : {self._duracion}\n"
            f"│  Con IVA       : {iva_txt}\n"
            f"│  Descuento     : {self._descuento * 100:.0f}%\n"
            f"│  Costo Total   : ${self._costo_total:.2f}\n"
            f"│  Confirmación  : {confirmacion}\n"
            f"└──────────────────────────────────────────"
        )


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 7 – GESTOR DEL SISTEMA (fachada principal)
# ══════════════════════════════════════════════════════════════════════════════

class GestorSistema:
    """
    Fachada que coordina todas las operaciones del sistema Software FJ.
    Mantiene listas internas de clientes, servicios y reservas.
    Implementa ENCAPSULACIÓN a nivel de sistema.
    """

    def __init__(self):
        """Inicializa las listas internas del sistema."""
        self._clientes: List[Cliente] = []    # Lista de todos los clientes
        self._servicios: List[Servicio] = []  # Lista de todos los servicios
        self._reservas: List[Reserva] = []    # Lista de todas las reservas
        logger.info("Sistema Software FJ iniciado correctamente.")
        print("=" * 60)
        print("   SISTEMA SOFTWARE FJ — Gestión de Servicios")
        print("=" * 60)

    # ── Registro de clientes ─────────────────────────────────────────────────

    def registrar_cliente(self, nombre: str, email: str, telefono: str
                          ) -> Optional[Cliente]:
        """
        Intenta registrar un cliente con los datos proporcionados.
        Maneja excepciones para mantener el sistema activo ante datos inválidos.

        Args:
            nombre, email, telefono: Datos del cliente.

        Returns:
            Cliente si se creó exitosamente, None si hubo error.
        """
        print(f"\n▶ Registrando cliente: {nombre}")
        try:
            cliente = Cliente(nombre, email, telefono)
            self._clientes.append(cliente)
            print(f"  ✔ Cliente registrado exitosamente. ID: {cliente.id}")
            return cliente
        except ErrorValidacionCliente as exc:
            print(f"  ✘ Error de validación: {exc}")
            return None
        except ErrorSistemaFJ as exc:
            print(f"  ✘ Error del sistema: {exc}")
            return None

    # ── Registro de servicios ────────────────────────────────────────────────

    def registrar_servicio(self, servicio: Servicio) -> bool:
        """
        Agrega un servicio previamente creado al catálogo del sistema.

        Args:
            servicio (Servicio): Instancia de cualquier subclase de Servicio.

        Returns:
            bool: True si se registró, False si hubo error.
        """
        print(f"\n▶ Registrando servicio: {servicio.nombre}")
        try:
            servicio.validar()
            self._servicios.append(servicio)
            print(f"  ✔ Servicio registrado. ID: {servicio.id}")
            return True
        except (ErrorServicioNoDisponible, ErrorSistemaFJ) as exc:
            print(f"  ✘ Error: {exc}")
            return False

    # ── Gestión de reservas ──────────────────────────────────────────────────

    def crear_reserva(self, cliente: Cliente, servicio: Servicio,
                      duracion: float, con_iva: bool = False,
                      descuento: float = 0.0) -> Optional[Reserva]:
        """
        Crea una reserva y la agrega al sistema.

        Returns:
            Reserva creada o None si falló.
        """
        print(f"\n▶ Creando reserva: {getattr(cliente,'nombre','?')} → {getattr(servicio,'nombre','?')}")
        try:
            reserva = Reserva(cliente, servicio, duracion, con_iva, descuento)
            self._reservas.append(reserva)
            print(f"  ✔ Reserva creada. ID: {reserva.id} | Estado: {reserva.estado}")
            return reserva
        except (ErrorReservaInvalida, ErrorSistemaFJ) as exc:
            print(f"  ✘ Error al crear reserva: {exc}")
            return None

    def confirmar_reserva(self, reserva: Reserva) -> bool:
        """
        Confirma una reserva existente.

        Returns:
            bool: True si se confirmó, False si hubo error.
        """
        if reserva is None:
            print("  ✘ No hay reserva que confirmar (valor nulo).")
            return False
        print(f"\n▶ Confirmando reserva: {reserva.id}")
        try:
            costo = reserva.confirmar()
            print(f"  ✔ Reserva confirmada. Costo total: ${costo:.2f}")
            return True
        except (ErrorOperacionNoPermitida, ErrorCalculoCosto, ErrorSistemaFJ) as exc:
            print(f"  ✘ Error: {exc}")
            return False

    def cancelar_reserva(self, reserva: Reserva, motivo: str = "") -> bool:
        """Cancela una reserva existente."""
        if reserva is None:
            return False
        print(f"\n▶ Cancelando reserva: {reserva.id}")
        try:
            reserva.cancelar(motivo or "Cancelado por el sistema")
            print(f"  ✔ Reserva cancelada.")
            return True
        except (ErrorOperacionNoPermitida, ErrorSistemaFJ) as exc:
            print(f"  ✘ Error: {exc}")
            return False

    def procesar_reserva(self, reserva: Reserva) -> bool:
        """Marca una reserva confirmada como procesada."""
        if reserva is None:
            return False
        print(f"\n▶ Procesando reserva: {reserva.id}")
        try:
            reserva.procesar()
            print(f"  ✔ Reserva procesada exitosamente.")
            return True
        except (ErrorOperacionNoPermitida, ErrorSistemaFJ) as exc:
            print(f"  ✘ Error: {exc}")
            return False

    # ── Reportes ─────────────────────────────────────────────────────────────

    def reporte_general(self) -> None:
        """Imprime un resumen del estado actual del sistema."""
        print("\n" + "=" * 60)
        print("   REPORTE GENERAL DEL SISTEMA")
        print("=" * 60)
        print(f"  Clientes registrados : {len(self._clientes)}")
        print(f"  Servicios disponibles: {len(self._servicios)}")
        print(f"  Total de reservas    : {len(self._reservas)}")
        # Conteo por estado de reservas
        estados = {}
        for r in self._reservas:
            estados[r.estado] = estados.get(r.estado, 0) + 1
        for estado, cantidad in estados.items():
            print(f"    → {estado}: {cantidad}")
        # Costo total de reservas confirmadas y procesadas
        ingresos = sum(
            r.costo_total for r in self._reservas
            if r.estado in (Reserva.ESTADO_CONFIRMADA, Reserva.ESTADO_PROCESADA)
        )
        print(f"  Ingresos proyectados : ${ingresos:.2f}")
        print("=" * 60)


# ══════════════════════════════════════════════════════════════════════════════
# SECCIÓN 8 – SIMULACIÓN DE 10 OPERACIONES COMPLETAS
# ══════════════════════════════════════════════════════════════════════════════

def ejecutar_simulacion():
    """
    Simula 10 operaciones completas del sistema, incluyendo casos válidos
    e inválidos, demostrando el manejo robusto de excepciones.
    El sistema NO se detiene ante ningún error.
    """
    gestor = GestorSistema()   # Instanciar el gestor principal

    print("\n" + "─" * 60)
    print("  BLOQUE A — REGISTRO DE CLIENTES (válidos e inválidos)")
    print("─" * 60)

    # ── Operación 1: Cliente válido ──────────────────────────────────────────
    print("\n[OP-01] Registro de cliente válido")
    c1 = gestor.registrar_cliente("Ana Martínez López", "ana.martinez@gmail.com", "3001234567")

    # ── Operación 2: Cliente con email inválido ──────────────────────────────
    print("\n[OP-02] Registro con email inválido (debe fallar con gracia)")
    c2 = gestor.registrar_cliente("Carlos Pérez", "correo_sin_arroba", "3109876543")
    # c2 será None; el sistema continúa sin interrupciones

    # ── Operación 3: Cliente con nombre demasiado corto ──────────────────────
    print("\n[OP-03] Registro con nombre inválido (2 caracteres)")
    c3 = gestor.registrar_cliente("Jo", "jo@empresa.com", "3205551234")
    # c3 será None

    # ── Operación 4: Segundo cliente válido ──────────────────────────────────
    print("\n[OP-04] Registro de segundo cliente válido")
    c4 = gestor.registrar_cliente("Luis Fernando Gómez", "lfgomez@hotmail.com", "+573158887766")

    print("\n" + "─" * 60)
    print("  BLOQUE B — CREACIÓN DE SERVICIOS")
    print("─" * 60)

    # ── Operación 5: Servicios válidos ───────────────────────────────────────
    print("\n[OP-05] Creación de servicios válidos")

    try:
        sala_a = ReservaSala("Sala Conferencias A", 50000, capacidad=20, equipada=True)
        gestor.registrar_servicio(sala_a)
        print(sala_a.describir())
    except ErrorSistemaFJ as exc:
        print(f"  ✘ Error al crear sala: {exc}")

    try:
        laptop = AlquilerEquipo("Laptop Dell i7", 35000, "laptop", cantidad_disponible=5)
        gestor.registrar_servicio(laptop)
        print(laptop.describir())
    except ErrorSistemaFJ as exc:
        print(f"  ✘ Error al crear equipo: {exc}")

    try:
        asesoria_sw = AsesoriaEspecializada(
            "Asesoría en Desarrollo de Software", 80000,
            area="software", nivel="avanzado"
        )
        gestor.registrar_servicio(asesoria_sw)
        print(asesoria_sw.describir())
    except ErrorSistemaFJ as exc:
        print(f"  ✘ Error al crear asesoría: {exc}")

    # ── Operación 6: Servicio con precio inválido ────────────────────────────
    print("\n[OP-06] Intento de crear servicio con precio negativo (debe fallar)")
    try:
        sala_invalida = ReservaSala("Sala Inválida", -100, capacidad=10)
        gestor.registrar_servicio(sala_invalida)
    except ErrorServicioNoDisponible as exc:
        print(f"  ✘ Error capturado correctamente: {exc}")
    except ErrorSistemaFJ as exc:
        print(f"  ✘ Error del sistema: {exc}")

    # ── Operación 7: Servicio con área inválida ──────────────────────────────
    print("\n[OP-07] Asesoría con área no válida (debe fallar)")
    try:
        asesoria_invalida = AsesoriaEspecializada(
            "Asesoría de Magia", 90000, area="magia", nivel="básico"
        )
    except ErrorServicioNoDisponible as exc:
        print(f"  ✘ Error capturado: {exc}")

    print("\n" + "─" * 60)
    print("  BLOQUE C — RESERVAS (exitosas y fallidas)")
    print("─" * 60)

    # ── Operación 8: Reserva válida → confirmar → procesar ───────────────────
    print("\n[OP-08] Reserva válida: sala de conferencias con IVA y descuento")
    r1 = gestor.crear_reserva(c1, sala_a, duracion=3, con_iva=True, descuento=0.10)
    gestor.confirmar_reserva(r1)
    print(r1.describir())
    gestor.procesar_reserva(r1)
    print(f"  Estado final: {r1.estado}")

    # ── Operación 9: Reserva válida → cancelar ───────────────────────────────
    print("\n[OP-09] Reserva de alquiler de equipo, luego cancelada")
    r2 = gestor.crear_reserva(c4, laptop, duracion=7, con_iva=False, descuento=0.0)
    gestor.confirmar_reserva(r2)
    gestor.cancelar_reserva(r2, "Cliente solicitó cancelación por cambio de planes")
    print(r2.describir())

    # ── Operación 10: Intentar cancelar una reserva ya procesada ────────────
    print("\n[OP-10] Intentar cancelar reserva ya PROCESADA (debe fallar con gracia)")
    gestor.cancelar_reserva(r1, "Intento inválido de cancelación")

    # ── Operación extra: Reserva sin cliente válido (c2 = None) ─────────────
    print("\n[EXTRA-01] Reserva con cliente nulo (c2 falló al registrarse)")
    if c2 is None:
        print("  ✘ No se puede crear reserva: cliente inválido (era None).")
    else:
        gestor.crear_reserva(c2, sala_a, duracion=2)

    # ── Operación extra: Duración negativa ──────────────────────────────────
    print("\n[EXTRA-02] Reserva con duración negativa (debe fallar)")
    gestor.crear_reserva(c1, asesoria_sw, duracion=-5)

    # ── Operación extra: Descuento fuera de rango ────────────────────────────
    print("\n[EXTRA-03] Reserva con descuento inválido (1.5 = 150 %)")
    r3 = gestor.crear_reserva(c1, laptop, duracion=2, con_iva=True, descuento=0.20)
    if r3:
        # Intentar confirmar con descuento inválido
        try:
            # Forzamos un cálculo con descuento inválido directamente
            laptop.calcular_costo(2, con_iva=True, descuento=1.5)
        except ErrorCalculoCosto as exc:
            print(f"  ✘ Error de cálculo capturado: {exc}")

    # ── Operación extra: Asesoría con 5 sesiones sin IVA ────────────────────
    print("\n[EXTRA-04] Asesoría de software nivel avanzado, 5 sesiones")
    r4 = gestor.crear_reserva(c4, asesoria_sw, duracion=5, con_iva=False, descuento=0.05)
    gestor.confirmar_reserva(r4)
    print(r4.describir())

    # ── Reporte final ────────────────────────────────────────────────────────
    gestor.reporte_general()

    # Mostrar ubicación del archivo de logs
    print(f"\n  📄 Archivo de logs: software_fj_eventos.log")
    print("  Sistema finalizado correctamente. ✔\n")


# ══════════════════════════════════════════════════════════════════════════════
# PUNTO DE ENTRADA
# ══════════════════════════════════════════════════════════════════════════════

if __name__ == "__main__":
    ejecutar_simulacion()
