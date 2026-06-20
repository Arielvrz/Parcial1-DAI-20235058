from abc import ABC, abstractmethod

class Bibliotecario:
    """Clase que representa al bibliotecario responsable de la atención."""
    def __init__(self, nombre_empleado: str, codigo_usuario: str):
        self.nombre_empleado: str = nombre_empleado
        self.codigo_usuario: str = codigo_usuario

    def __repr__(self) -> str:
        return f"Bibliotecario(nombre='{self.nombre_empleado}', codigo='{self.codigo_usuario}')"


class CuentaEstudiante:
    """Clase que representa la cuenta del estudiante cargada en la sesión."""
    def __init__(self, carnet: str):
        self.carnet: str = carnet

    def __repr__(self) -> str:
        return f"CuentaEstudiante(carnet='{self.carnet}')"


class Recurso(ABC):
    """Clase abstracta base para los recursos de la biblioteca."""
    def __init__(self, titulo: str):
        self.titulo: str = titulo

    @abstractmethod
    def calcular_multa(self) -> float:
        
        pass

    def __lt__(self, other: 'Recurso') -> bool:
        
        if not isinstance(other, Recurso):
            return NotImplemented
        
        if type(self).__name__ != type(other).__name__:
            return type(self).__name__ < type(other).__name__
        
        return self.titulo < other.titulo

    def __repr__(self) -> str:
        return f"{self.__class__.__name__}(titulo='{self.titulo}')"


class PrestamoLibro(Recurso):
    """Clase que representa el préstamo de un libro."""
    def __init__(self, titulo: str, dias_retraso: int):
        super().__init__(titulo)
        self.dias_retraso: int = dias_retraso

    def calcular_multa(self) -> float:
        """Multa: $2.50 * días de retraso."""
        return self.dias_retraso * 2.50

    def __repr__(self) -> str:
        return f"PrestamoLibro(titulo='{self.titulo}', dias_retraso={self.dias_retraso}, multa=${self.calcular_multa():.2f})"


class UsoSalaEstudio(Recurso):
    """Clase que representa el uso de una sala de estudio."""
    def __init__(self, titulo: str, horas_exceso: float, alumnos_en_espera: int):
        super().__init__(titulo)
        self.horas_exceso: float = horas_exceso
        self.alumnos_en_espera: int = alumnos_en_espera

    def calcular_multa(self) -> float:
        """Multa: horas de exceso * ((alumnos en espera * 0.25) + 1)."""
        return self.horas_exceso * ((self.alumnos_en_espera * 0.25) + 1.0)

    def __repr__(self) -> str:
        return (f"UsoSalaEstudio(titulo='{self.titulo}', horas_exceso={self.horas_exceso}, "
                f"alumnos_en_espera={self.alumnos_en_espera}, multa=${self.calcular_multa():.2f})")


class Registro:
    """Clase que representa la sesión de atención y registro de recursos."""
    def __init__(self, ide: str, nombre_empleado: str, codigo_usuario: str):
        self.ide: str = ide  # Número de carnet del estudiante
        # El objeto bibliotecario se mantiene en el constructor usando los datos indicados
        self.bibliotecario: Bibliotecario = Bibliotecario(nombre_empleado, codigo_usuario)
        # Se carga su cuenta en la sesión
        self.cuenta: CuentaEstudiante = CuentaEstudiante(ide)
        # Lista privada de recursos para seguridad
        self._recursos: list[Recurso] = []

    def agregar_recurso(self, recurso: Recurso) -> None:
        """Agrega un recurso a la atención. Lanza ValueError si se intenta agregar un 5to."""
        if len(self._recursos) >= 4:
            raise ValueError("Limite de recursos alcanzados por sesión")
        self._recursos.append(recurso)

    @property
    def recursos(self) -> tuple[Recurso, ...]:
        """
        Retorna la colección de recursos de forma inmutable (tupla)
        y ordenados automáticamente por tipo (gracias al método __lt__ de Recurso).
        """
        return tuple(sorted(self._recursos))

    def calcular_total_multas(self) -> float:
        """Calcula el total acumulado de multas de la sesión."""
        return sum(recurso.calcular_multa() for recurso in self._recursos)

    def __repr__(self) -> str:
        return (f"Registro(ide='{self.ide}', bibliotecario={self.bibliotecario.nombre_empleado}, "
                f"total_recursos={len(self._recursos)}, total_multa=${self.calcular_total_multas():.2f})")


if __name__ == "__main__":
    print("=== DEMOSTRACIÓN DEL SISTEMA DE BIBLIOTECA ===")
    
    # 1. Crear sesión de registro para un estudiante (carnet REG-2026-A)
    # atendido por la bibliotecaria Ana Gómez (código LIB-889)
    try:
        registro = Registro(
            ide="REG-2026-A",
            nombre_empleado="Ana Gómez",
            codigo_usuario="LIB-889"
        )
        print(f"\n[+] Sesión iniciada correctamente:")
        print(f"  - Registro IDE (Carnet): {registro.ide}")
        print(f"  - Bibliotecario Responsable: {registro.bibliotecario}")
        print(f"  - Cuenta Estudiante Cargada: {registro.cuenta}")
        
        # 2. El bibliotecario va agregando recursos a la atención
        # Agregamos recursos de diferentes tipos y en orden desordenado
        print("\n[+] Agregando recursos a la sesión...")
        
        recurso1 = UsoSalaEstudio(titulo="Sala A (Grupal)", horas_exceso=2.0, alumnos_en_espera=4)
        recurso2 = PrestamoLibro(titulo="Cálculo Diferencial", dias_retraso=3)
        recurso3 = UsoSalaEstudio(titulo="Sala B (Individual)", horas_exceso=1.5, alumnos_en_espera=0)
        recurso4 = PrestamoLibro(titulo="Introducción a la Programación", dias_retraso=1)
        
        for r in [recurso1, recurso2, recurso3, recurso4]:
            registro.agregar_recurso(r)
            print(f"  -> Agregado: {r}")

        # 3. Intentar agregar un 5to recurso para validar el límite
        print("\n[+] Intentando agregar un 5to recurso (límite es 4)...")
        recurso5 = PrestamoLibro(titulo="Álgebra Lineal", dias_retraso=2)
        try:
            registro.agregar_recurso(recurso5)
        except ValueError as e:
            print(f"  -> Capturado ValueError esperado: \"{e}\"")

        # 4. Seguridad de datos y ordenamiento automático (Inmutabilidad)
        # La propiedad recursos retorna una tupla (inmutable) ordenada por clase
        print("\n[+] Recuperando recursos desde fuera de la clase (debe ser inmutable y ordenado):")
        lista_recursos = registro.recursos
        print(f"  - Tipo de dato devuelto: {type(lista_recursos)}")
        
        print("\n[+] Recursos ordenados por tipo:")
        for r in lista_recursos:
            print(f"  - [{type(r).__name__}] {r.titulo} -> Multa: ${r.calcular_multa():.2f}")

        # Intentar modificar la tupla externamente
        try:
            # Esto debería arrojar TypeError porque las tuplas no soportan asignación de ítems
            lista_recursos[0] = recurso5 # type: ignore
        except TypeError as e:
            print(f"\n  -> Seguridad de datos probada: No se puede modificar la colección directamente ({e})")

        # 5. Cálculo total de las multas de la sesión (Polimorfismo)
        print(f"\n[+] Total de multas acumulado en la sesión: ${registro.calcular_total_multas():.2f}")
        
    except Exception as ex:
        print(f"Error inesperado durante la ejecución: {ex}")
