from typing import List, Optional


class MostraXarxa:
    """Representa un únic paquet enviat en una prova de connectivitat."""

    def __init__(self, enllac: str, sequencia: int, rebut: int, rtt_ms: Optional[float]):
        self.enllac = enllac
        self.sequencia = sequencia
        self.rebut = rebut  # 1 si s'ha rebut, 0 si s'ha perdut
        self.rtt_ms = rtt_ms  # float >= 0 si rebut == 1, None si rebut == 0

    def __repr__(self) -> str:
        return (
            f"MostraXarxa(enllac='{self.enllac}', seq={self.sequencia}, "
            f"rebut={self.rebut}, rtt_ms={self.rtt_ms})"
        )


class Enllac:
    """Agrupa totes les mostres corresponents a una mateixa connexió."""

    def __init__(self, identificador: str):
        self.identificador = identificador
        self.mostres: List[MostraXarxa] = []

    def afegir_mostra(self, mostra: MostraXarxa) -> None:
        self.mostres.append(mostra)

    def ordenar_mostres(self) -> None:
        self.mostres.sort(key=lambda m: m.sequencia)