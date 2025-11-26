from __future__ import annotations
from abc import ABC, abstractmethod
from typing import List
import itertools

class Empleado(ABC):
    _ids = itertools.count(1)
    def __init__(self, nombre: str, salario_base: float):
        self.nombre, self.salario_base = nombre, salario_base
        self.id_empleado = next(Empleado._ids)
        self.proyectos: List[Proyecto] = []

    @abstractmethod
    def calcular_salario(self) -> float: ...
    @abstractmethod
    def limite_proyectos(self) -> int: ...

    @property
    def cantidad_proyectos(self): return len(self.proyectos)
    def tiene_cupo(self): return self.cantidad_proyectos < self.limite_proyectos()

    def asignar_proyecto(self, proyecto: Proyecto):
        if proyecto in self.proyectos: return print(f"[Aviso] {self.nombre} ya está en '{proyecto.nombre}'.")
        if not self.tiene_cupo(): raise ValueError(f"[Error] {self.nombre} alcanzó el límite de {self.limite_proyectos()} proyectos.")
        self.proyectos.append(proyecto); proyecto.agregar_empleado(self)

    def mostrar_ficha(self):
        print(f"| ID:{self.id_empleado} | {self.nombre:<10} | {self.__class__.__name__:<12} | ${self.calcular_salario():,.2f}")

class Desarrollador(Empleado):
    def __init__(self, nombre, salario_base, nivel, lenguajes):
        super().__init__(nombre, salario_base); self.nivel, self.lenguajes = nivel, lenguajes
    def calcular_salario(self): return self.salario_base + {"Junior":200,"SemiSenior":500,"Senior":1000}.get(self.nivel,0)
    def limite_proyectos(self): return 3

class Disenador(Empleado):
    def __init__(self, nombre, salario_base, especialidad, herramientas):
        super().__init__(nombre, salario_base); self.especialidad, self.herramientas = especialidad, herramientas
    def calcular_salario(self):
        s, tools = self.salario_base, [h.lower() for h in self.herramientas]
        if "figma" in tools: s += 300
        if len(tools) >= 3: s += 400
        return s
    def limite_proyectos(self): return 2

class Gerente(Empleado):
    def __init__(self, nombre, salario_base, area):
        super().__init__(nombre, salario_base); self.area, self.equipo = area, []
    def supervisar(self, e): 
        if isinstance(e, Gerente): return print(f"[Error] {self.nombre} no supervisa gerentes.")
        if e not in self.equipo: self.equipo.append(e)
    def calcular_salario(self): return self.salario_base + sum(e.calcular_salario() for e in self.equipo)*0.15
    def limite_proyectos(self): return 0
    def asignar_proyecto(self, p): print(f"[Denegado] {self.nombre} no participa en proyectos.")

class Proyecto:
    def __init__(self, nombre, presupuesto):
        self.nombre, self.presupuesto, self.equipo = nombre, presupuesto, []
    def agregar_empleado(self, e):
        if isinstance(e, Gerente): return print(f"[Error] No se agrega gerente {e.nombre}.")
        if e not in self.equipo and e.tiene_cupo(): self.equipo.append(e); 
        else: raise ValueError(f"[Error] {e.nombre} sin cupo.")
    def costo_equipo(self): return sum(e.calcular_salario() for e in self.equipo)
    def es_viable(self): return self.costo_equipo() <= self.presupuesto*0.7

if __name__ == "__main__":
    dev1, dev2 = Desarrollador("Juan",1500,"Senior",["Python","Django","SQL"]), Desarrollador("Ana",1000,"Junior",["HTML","CSS"])
    dis, ger = Disenador("Luis",1200,"UI/UX",["Figma","Photoshop","Illustrator"]), Gerente("Carlos",3000,"Tecnología")
    for e in [dev1,dev2,dis,ger]: e.mostrar_ficha()
    ger.supervisar(dev1); ger.supervisar(dev2); ger.supervisar(dis)
    print(f"\nGerente {ger.nombre} supervisa {len(ger.equipo)} personas. Salario: ${ger.calcular_salario():,.2f}")
    web, app = Proyecto("Web Corporativa",10000), Proyecto("App Móvil",5000)
    dev1.asignar_proyecto(web); web.agregar_empleado(dis); dev1.asignar_proyecto(app); ger.asignar_proyecto(web)
    for p in [web,app]: print(f"\nProyecto {p.nombre}: Presupuesto ${p.presupuesto:,.2f}, Costo ${p.costo_equipo():,.2f}, Estado: {'VIABLE' if p.es_viable() else 'RIESGO'}")
