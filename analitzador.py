from typing import Dict, List, Optional
from models import Enllac


class AnalitzadorQualitat:
    """Calcula mètriques, incidències i classificació d'un objecte Enllac."""

    def __init__(self, enllac: Enllac):
        self.enllac = enllac
        self.enllac.ordenar_mostres()

    def calcular_metriques(self) -> Dict[str, Optional[float]]:
        mostres = self.enllac.mostres
        n_enviats = len(mostres)
        rtts = [m.rtt_ms for m in mostres if m.rebut == 1 and m.rtt_ms is not None]
        n_rebuts = len(rtts)
        n_perduts = n_enviats - n_rebuts

        perdua_pct = round(100.0 * n_perduts / n_enviats, 2) if n_enviats > 0 else 0.0

        if n_rebuts == 0:
            rtt_mitja = None
            rtt_min = None
            rtt_max = None
        else:
            rtt_mitja = round(sum(rtts) / n_rebuts, 2)
            rtt_min = round(min(rtts), 2)
            rtt_max = round(max(rtts), 2)

        # Jitter: mitjana de diferències absolutes entre parelles consecutives rebudes
        diferencies: List[float] = []
        for i in range(len(mostres) - 1):
            m1, m2 = mostres[i], mostres[i + 1]
            if m1.rebut == 1 and m2.rebut == 1 and m1.rtt_ms is not None and m2.rtt_ms is not None:
                diferencies.append(abs(m2.rtt_ms - m1.rtt_ms))

        jitter = round(sum(diferencies) / len(diferencies), 2) if diferencies else None

        return {
            "enviats": n_enviats,
            "rebuts": n_rebuts,
            "perduts": n_perduts,
            "rtt_mitja_ms": rtt_mitja,
            "rtt_min_ms": rtt_min,
            "rtt_max_ms": rtt_max,
            "jitter_ms": jitter,
            "perdua_pct": perdua_pct,
        }

    def detectar_incidencies(self, rtt_mitja: Optional[float]) -> Dict[str, List]:
        pics: List[int] = []
        rafegues: List[Dict[str, int]] = []

        if rtt_mitja is not None:
            for m in self.enllac.mostres:
                if m.rebut == 1 and m.rtt_ms is not None:
                    if m.rtt_ms > 2 * rtt_mitja and m.rtt_ms > 100.0:
                        pics.append(m.sequencia)

        comptador = 0
        inici_rafega = None
        for m in self.enllac.mostres:
            if m.rebut == 0:
                if comptador == 0:
                    inici_rafega = m.sequencia
                comptador += 1
            else:
                if comptador >= 3 and inici_rafega is not None:
                    rafegues.append({"inici": inici_rafega, "fi": m.sequencia - 1, "mida": comptador})
                comptador = 0
                inici_rafega = None

        if comptador >= 3 and inici_rafega is not None:
            rafegues.append({
                "inici": inici_rafega,
                "fi": self.enllac.mostres[-1].sequencia,
                "mida": comptador,
            })

        return {"pics_seq": pics, "rafegues": rafegues}

    def classificar(self, metriques: Dict[str, Optional[float]]) -> Dict[str, str]:
        rtt = metriques["rtt_mitja_ms"]
        jitter = metriques["jitter_ms"]
        perdua = metriques["perdua_pct"] if metriques["perdua_pct"] is not None else 100.0

        if rtt is None:
            return {"qualitat": "Crític", "recomanacio": "Revisar connexió"}

        provisional = jitter is None
        j_val = jitter if jitter is not None else 0.0

        if rtt <= 50 and j_val <= 10 and perdua <= 1:
            qualitat, recomanacio = "Òptim", "Temps real / VoIP"
        elif rtt <= 100 and j_val <= 30 and perdua <= 3:
            qualitat, recomanacio = "Acceptable", "Navegació general"
        elif rtt <= 250 and j_val <= 60 and perdua <= 10:
            qualitat, recomanacio = "Degradat", "Ús limitat"
        else:
            qualitat, recomanacio = "Crític", "Revisar connexió"

        if provisional:
            recomanacio += " (diagnòstic provisional: jitter N/D)"

        return {"qualitat": qualitat, "recomanacio": recomanacio}

    def analitzar(self) -> dict:
        metriques = self.calcular_metriques()
        incidencies = self.detectar_incidencies(metriques["rtt_mitja_ms"])
        classificacio = self.classificar(metriques)
        return {
            "enllac": self.enllac.identificador,
            "metriques": metriques,
            "incidencies": incidencies,
            "qualitat": classificacio["qualitat"],
            "recomanacio": classificacio["recomanacio"],
        }