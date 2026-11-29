import logging
from abc import ABC, abstractmethod

# ==============================================================================
# CONFIGURACIÓN DEL SISTEMA DE REGISTRO Y AUDITORÍA (LOGS)
# ==============================================================================
logging.basicConfig(
    filename="sistema_software_fj.log",
    level=logging.INFO,
    format="%(asctime)s - [%(levelname)s] - %(message)s",
    encoding="utf-8",
)


# ==============================================================================
# JERARQUÍA DE EXCEPCIONES PERSONALIZADAS
# ==============================================================================
class SoftwareFJException(Exception):
    """Excepción base para todos los errores del sistema Software FJ."""


class ClienteInvalidoException(SoftwareFJException):
    """Lanzada cuando un dato de cliente no cumple con las reglas de negocio."""


class ServicioInvalidoException(SoftwareFJException):
    """Lanzada cuando un parámetro de cálculo o configuración de servicio es incorrecto."""


class ReservaInvalidaException(SoftwareFJException):
    """Lanzada al intentar procesar o manipular una reserva con datos corruptos o no válidos."""


# ==============================================================================
# ARQUITECTURA DE CLASES ORIENTADA A OBJETOS (POO)
# ==============================================================================
class EntidadBase(ABC):
    """Clase abstracta general que define el comportamiento básico de las entidades."""

    @abstractmethod
    def obtener_resumen(self):
        pass


class Cliente(EntidadBase):
    """Clase que representa a un Cliente con encapsulación y validaciones."""

    def __init__(self, id_cliente, nombre, email, telefono):
        self.id_cliente = id_cliente
        self.nombre = nombre
        self.email = email
        self.telefono = telefono

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, valor):
        if not valor or "@" not in valor or "." not in valor:
            raise ClienteInvalidoException(
                f"El correo electrónico '{valor}' no tiene un formato válido."
            )
        self._email = valor

    @property
    def nombre(self):
        return self._nombre

    @nombre.setter
    def nombre(self, valor):
        if not valor or len(valor.strip()) < 2:
            raise ClienteInvalidoException(
                "El nombre del cliente no puede estar vacío ni ser tan corto."
            )
        self._nombre = valor.strip()

    def obtener_resumen(self):
        return (
            f"Cliente [{self.id_cliente}]: {self.nombre} | "
            f"Email: {self.email} | Tel: {self.telefono}"
        )


class Servicio(ABC):
    """Clase abstracta base para la oferta de servicios comercializados por Software FJ."""

    def __init__(self, id_servicio, nombre_servicio, tarifa_base):
        self.id_servicio = id_servicio
        self.nombre_servicio = nombre_servicio
        self.tarifa_base = tarifa_base

    @abstractmethod
    def calcular_costo(self, duracion_horas, **kwargs):
        pass

    @abstractmethod
    def obtener_descripcion(self):
        pass


class ReservaSalas(Servicio):
    """Servicio de alquiler de salas con cálculo de impuestos y descuentos por tiempo."""

    def calcular_costo(self, duracion_horas, aplica_descuento=False, impuesto=0.19):
        if duracion_horas <= 0:
            raise ServicioInvalidoException(
                "La duración del alquiler de la sala debe ser superior a 0 horas."
            )
        subtotal = self.tarifa_base * duracion_horas
        if aplica_descuento and duracion_horas >= 5:
            subtotal *= 0.90  # 10% de descuento comercial
        total = subtotal * (1 + impuesto)
        return round(total, 2)

    def obtener_descripcion(self):
        return (
            f"Reserva de Sala (ID: {self.id_servicio}) - '{self.nombre_servicio}' "
            f"- Tarifa/Hora: ${self.tarifa_base:,.2f}"
        )


class AlquilerEquipos(Servicio):
    """Servicio de alquiler de tecnología con cargo por cantidad de equipos y seguro fijo."""

    def calcular_costo(self, duracion_horas, cantidad_equipos=1, seguro=5000):
        if duracion_horas <= 0 or cantidad_equipos <= 0:
            raise ServicioInvalidoException(
                "La duración y la cantidad de equipos deben ser enteros positivos."
            )
        subtotal = (self.tarifa_base * duracion_horas * cantidad_equipos) + seguro
        return round(subtotal, 2)

    def obtener_descripcion(self):
        return (
            f"Alquiler de Equipos (ID: {self.id_servicio}) - '{self.nombre_servicio}' "
            f"- Tarifa/Hora/Unidad: ${self.tarifa_base:,.2f}"
        )


class AsesoriaEspecializada(Servicio):
    """Servicio de consultoría con tarifa ajustada por la experiencia del profesional."""

    def calcular_costo(self, duracion_horas, nivel_consultor="SÉNIOR"):
        if duracion_horas <= 0:
            raise ServicioInvalidoException(
                "La duración de la asesoría técnica debe ser mayor a 0 horas."
            )
        multiplicador = 1.5 if nivel_consultor.upper() == "SÉNIOR" else 1.0
        total = self.tarifa_base * duracion_horas * multiplicador
        return round(total, 2)

    def obtener_descripcion(self):
        return (
            f"Asesoría Especializada (ID: {self.id_servicio}) - '{self.nombre_servicio}' "
            f"- Tarifa/Hora: ${self.tarifa_base:,.2f}"
        )


class Reserva:
    """Clase transaccional que relaciona un cliente y un servicio."""

    def __init__(self, id_reserva, cliente, servicio, duracion_horas):
        if not isinstance(cliente, Cliente):
            raise ReservaInvalidaException(
                "No se puede crear la reserva: El cliente especificado no es válido."
            )
        if not isinstance(servicio, Servicio):
            raise ReservaInvalidaException(
                "No se puede crear la reserva: El servicio especificado no es válido."
            )
        self.id_reserva = id_reserva
        self.cliente = cliente
        self.servicio = servicio
        self.duracion_horas = duracion_horas
        self.estado = "PENDIENTE"
        self.costo_total = 0.0

    def procesar_reserva(self, **kwargs):
        """Procesa la reserva aplicando control de excepciones y registro en log."""
        try:
            self.costo_total = self.servicio.calcular_costo(
                self.duracion_horas, **kwargs
            )
            self.estado = "CONFIRMADA"
            logging.info(
                f"PROCESO EXITOSO: Reserva {self.id_reserva} confirmada para "
                f"{self.cliente.nombre}. Valor total: ${self.costo_total:,.2f}"
            )
        except ServicioInvalidoException as e:
            self.estado = "FALLIDA"
            logging.error(
                f"FALLO EN RESERVA {self.id_reserva}: Parámetro inválido - {str(e)}"
            )
            raise ReservaInvalidaException(
                f"Error procesando la reserva {self.id_reserva} debido a "
                f"inconsistencias en el servicio"
            ) from e
        except Exception as e:
            self.estado = "ERROR_SISTEMA"
            logging.critical(
                f"ERROR CRÍTICO NO CONTROLADO EN RESERVA {self.id_reserva}: {str(e)}"
            )
            raise
        else:
            print(
                f"   [ÉXITO] Reserva {self.id_reserva} procesada correctamente. "
                f"Total a pagar: ${self.costo_total:,.2f}"
            )
        finally:
            print(
                f"   [AUDITORÍA] Registro final completado para la reserva "
                f"{self.id_reserva}. Estado asignado: {self.estado}"
            )


# ==============================================================================
# SIMULACIÓN CONTROLADA DE 10 OPERACIONES (PRUEBA DE ROBUSTEZ Y ESTABILIDAD)
# ==============================================================================
def ejecutar_simulacion_sistema():
    print("=" * 70)
    print("   INICIANDO SIMULACIÓN OPERATIVA DE SOFTWARE FJ (PRUEBA FASE 4)      ")
    print("=" * 70)
    lista_clientes = []
    lista_servicios = []
    lista_reservas = []

    # 1. Registro Válido de Cliente
    print("--- Operación 1: Registro correcto de Cliente 1 ---")
    try:
        c1 = Cliente(
            "C01", "María Fernanda Rodríguez", "maria.rodriguez@email.com", "3104567890"
        )
        lista_clientes.append(c1)
        logging.info(f"Cliente registrado con éxito: {c1.obtener_resumen()}")
        print(f"   {c1.obtener_resumen()}")
    except ClienteInvalidoException as e:
        print(f"   [ERROR] {e}")

    # 2. Registro Inválido de Cliente (Email incorrecto)
    print("--- Operación 2: Intento de registro con Email sin '@' ---")
    try:
        c_bad = Cliente(
            "C02", "Juan Carlos Pérez", "correo_invalido_sin_arroba", "3159876543"
        )
        lista_clientes.append(c_bad)
    except ClienteInvalidoException as e:
        logging.error(f"Captura exitosa de error en Cliente C02: {e}")
        print(f"   [EXCEPCIÓN CONTROLADA] No se creó el cliente: {e}")

    # 3. Registro Válido de Cliente 2
    print("--- Operación 3: Registro correcto de Cliente 2 ---")
    try:
        c2 = Cliente(
            "C03", "Carlos Andrés Mendoza", "carlos.mendoza@empresa.com", "3201112233"
        )
        lista_clientes.append(c2)
        logging.info(f"Cliente registrado con éxito: {c2.obtener_resumen()}")
        print(f"   {c2.obtener_resumen()}")
    except ClienteInvalidoException as e:
        print(f"   [ERROR] {e}")

    # 4. Creación de Servicio (Sala)
    print("--- Operación 4: Creación de Servicio de Reserva de Salas ---")
    s1 = ReservaSalas("S01", "Sala Conferencia Ejecutiva", tarifa_base=60000)
    lista_servicios.append(s1)
    logging.info(f"Servicio configurado: {s1.obtener_descripcion()}")
    print(f"   {s1.obtener_descripcion()}")

    # 5. Creación de Servicio (Asesoría)
    print("--- Operación 5: Creación de Servicio de Asesoría Especializada ---")
    s2 = AsesoriaEspecializada(
        "S02", "Consultoría en Arquitectura de Software", tarifa_base=150000
    )
    lista_servicios.append(s2)
    logging.info(f"Servicio configurado: {s2.obtener_descripcion()}")
    print(f"   {s2.obtener_descripcion()}")

    # 6. Reserva Válida
    print("--- Operación 6: Procesamiento de Reserva Válida de Sala ---")
    try:
        r1 = Reserva("R01", lista_clientes[0], s1, duracion_horas=6)
        r1.procesar_reserva(aplica_descuento=True)
        lista_reservas.append(r1)
        print()
    except ReservaInvalidaException as e:
        print(f"   [FALLO EN RESERVA] {e}")

    # 7. Reserva Fallida (Horas negativas)
    print("--- Operación 7: Intento de Reserva con duración inválida (-3 horas) ---")
    try:
        r2 = Reserva("R02", lista_clientes[0], s1, duracion_horas=-3)
        r2.procesar_reserva()
        lista_reservas.append(r2)
    except ReservaInvalidaException as e:
        print(f"   [EXCEPCIÓN CONTROLADA EXITOSAMENTE] {e}")

    # 8. Reserva Asesoría Sénior
    print("--- Operación 8: Procesamiento de Reserva Válida de Asesoría ---")
    try:
        r3 = Reserva("R03", lista_clientes[1], s2, duracion_horas=4)
        r3.procesar_reserva(nivel_consultor="SÉNIOR")
        lista_reservas.append(r3)
        print()
    except ReservaInvalidaException as e:
        print(f"   [FALLO EN RESERVA] {e}")

    # 9. Reserva Equipos (0 Equipos)
    print("--- Operación 9: Intento de Reserva de Equipos con cantidad igual a 0 ---")
    s3 = AlquilerEquipos("S03", "Laptops Cómputo Alto Rendimiento", tarifa_base=30000)
    lista_servicios.append(s3)
    try:
        r4 = Reserva("R04", lista_clientes[0], s3, duracion_horas=5)
        r4.procesar_reserva(cantidad_equipos=0)
        lista_reservas.append(r4)
    except ReservaInvalidaException as e:
        print(f"   [EXCEPCIÓN CONTROLADA EXITOSAMENTE] {e}")

    # 10. Reserva Cliente Nulo
    print("--- Operación 10: Intento de Reserva asignando un objeto Cliente no válido ---")
    try:
        r5 = Reserva("R05", None, s1, duracion_horas=2)
        r5.procesar_reserva()
    except ReservaInvalidaException as e:
        logging.error(f"Captura exitosa en Reserva R05: {e}")
        print(f"   [EXCEPCIÓN CONTROLADA EXITOSAMENTE] {e}")

    print("=" * 70)
    print("   SIMULACIÓN COMPLETADA CON ÉXITO Y SIN INTERRUPCIONES DEL SISTEMA   ")
    print("   Se generó el archivo 'sistema_software_fj.log' con los detalles.   ")
    print("=" * 70)


if __name__ == "__main__":
    ejecutar_simulacion_sistema()
