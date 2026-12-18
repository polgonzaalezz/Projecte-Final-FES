import csv
import json
import math
import os
from typing import Dict, List
from models import Enllac, MostraXarxa


class ErrorValidacio(Exception):
    """Excepció personalitzada per a errors de format o validació de dades."""


CAMP_OBLIGATORIS = {"enllac", "sequencia", "rebut", "rtt_ms"}


def _validar_i_crear_mostra(fila: dict, num_linia: int) -> MostraXarxa:
    if not CAMP_OBLIGATORIS.issubset(fila.keys()):
        falten = CAMP_OBLIGATORIS - set(fila.keys())
        raise ErrorValidacio(f"Línia/registre {num_linia}: falten camps obligatoris {falten}.")

    enllac = str(fila["enllac"]).strip() if fila["enllac"] is not None else ""
    if not enllac:
        raise ErrorValidacio(f"Línia/registre {num_linia}: el camp 'enllac' no pot estar buit.")

    try:
        sequencia = int(fila["sequencia"])
    except (ValueError, TypeError):
        raise ErrorValidacio(f"Línia/registre {num_linia}: 'sequencia' ha de ser un enter positiu.")
    if sequencia < 1:
        raise ErrorValidacio(f"Línia/registre {num_linia}: 'sequencia' ha de ser >= 1.")

    try:
        rebut = int(fila["rebut"])
    except (ValueError, TypeError):
        raise ErrorValidacio(f"Línia/registre {num_linia}: 'rebut' ha de ser 0 o 1.")
    if rebut not in (0, 1):
        raise ErrorValidacio(f"Línia/registre {num_linia}: 'rebut' només pot valer 0 o 1.")

    raw_rtt = fila["rtt_ms"]
    if rebut == 0:
        if raw_rtt not in (None, "", "null"):
            raise ErrorValidacio(
                f"Línia/registre {num_linia}: si 'rebut' és 0, 'rtt_ms' ha d'estar buit o ser null."
            )
        rtt_ms = None
    else:
        if raw_rtt in (None, ""):
            raise ErrorValidacio(
                f"Línia/registre {num_linia}: si 'rebut' és 1, 'rtt_ms' és obligatori."
            )
        try:
            rtt_ms = float(raw_rtt)
        except (ValueError, TypeError):
            raise ErrorValidacio(f"Línia/registre {num_linia}: 'rtt_ms' ha de ser un nombre vàlid.")
        if not math.isfinite(rtt_ms) or rtt_ms < 0:
            raise ErrorValidacio(
                f"Línia/registre {num_linia}: 'rtt_ms' ha de ser un nombre finit no negatiu."
            )

    return MostraXarxa(enllac=enllac, sequencia=sequencia, rebut=rebut, rtt_ms=rtt_ms)


def llegir_fitxer(ruta: str) -> Dict[str, Enllac]:
    if not os.path.isfile(ruta):
        raise ErrorValidacio(f"El fitxer '{ruta}' no existeix.")
    if os.path.getsize(ruta) == 0:
        raise ErrorValidacio("El fitxer està buit.")

    ext = os.path.splitext(ruta)[1].lower()
    mostres: List[MostraXarxa] = []

    if ext == ".csv":
        with open(ruta, mode="r", encoding="utf-8", newline="") as f:
            lector = csv.DictReader(f)
            if not lector.fieldnames:
                raise ErrorValidacio("El fitxer CSV no té capçalera.")
            for i, fila in enumerate(lector, start=2):
                mostres.append(_validar_i_crear_mostra(fila, i))
    elif ext == ".json":
        try:
            with open(ruta, mode="r", encoding="utf-8") as f:
                dades = json.load(f)
        except json.JSONDecodeError as e:
            raise ErrorValidacio(f"Error de sintaxi JSON: {e}")
        if not isinstance(dades, list):
            raise ErrorValidacio("El fitxer JSON ha de contenir una llista d'objectes.")
        for i, fila in enumerate(dades, start=1):
            if not isinstance(fila, dict):
                raise ErrorValidacio(f"Registre {i}: cada element JSON ha de ser un objecte.")
            mostres.append(_validar_i_crear_mostra(fila, i))
    else:
        raise ErrorValidacio("Format no suportat. Utilitza un fitxer .csv o .json.")

    if not mostres:
        raise ErrorValidacio("El fitxer no conté cap registre de dades.")

    # Agrupar per enllaç i validar seqüències consecutives des d'1 sense duplicats
    enllacos: Dict[str, Enllac] = {}
    for m in mostres:
        if m.enllac not in enllacos:
            enllacos[m.enllac] = Enllac(m.enllac)
        enllacos[m.enllac].afegir_mostra(m)

    for enllac_id, enllac in enllacos.items():
        enllac.ordenar_mostres()
        seqs = [m.sequencia for m in enllac.mostres]
        if len(seqs) != len(set(seqs)):
            raise ErrorValidacio(f"L'enllaç '{enllac_id}' conté números de seqüència duplicats.")
        esperat = list(range(1, len(seqs) + 1))
        if seqs != esperat:
            raise ErrorValidacio(
                f"L'enllaç '{enllac_id}' no té una seqüència consecutiva des d'1."
            )

    return enllacos


def exportar_informe_json(resultats: List[dict], ruta_sortida: str) -> None:
    with open(ruta_sortida, mode="w", encoding="utf-8") as f:
        json.dump(resultats, f, indent=4, ensure_ascii=False)