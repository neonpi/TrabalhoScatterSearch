from dataclasses import dataclass

#cliente = id (0), x (1) , y (2), demanda (3), ready_time (4), due_date (5), service_time(6))

@dataclass
class Cliente:
    id: int
    x: int
    y: int
    demanda: int
    ready_time: int
    due_date: int
    service_time: int