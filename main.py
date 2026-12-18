from analitzador import AnalitzadorQualitat
from fitxers import ErrorValidacio, exportar_informe_json, llegir_fitxer


def _fmt(valor) -> str:
    return "N/D" if valor is None else str(valor)


def mostrar_resum(resultats: list) -> None:
    print("\n" + "=" * 95)
    print(f"{'Enllaç':<10} {'Env/Reb/Per':<13} {'RTT(m/min/M)':<18} {'Jitter':<8} {'Pèrdua':<8} {'Qualitat':<11} {'Recomanació'}")
    print("-" * 95)
    for r in resultats:
        m = r["metriques"]
        erp = f"{m['enviats']}/{m['rebuts']}/{m['perduts']}"
        rtts = f"{_fmt(m['rtt_mitja_ms'])}/{_fmt(m['rtt_min_ms'])}/{_fmt(m['rtt_max_ms'])}"
        print(
            f"{r['enllac']:<10} {erp:<13} {rtts:<18} {_fmt(m['jitter_ms']):<8} "
            f"{m['perdua_pct']}%{'':<4} {r['qualitat']:<11} {r['recomanacio']}"
        )
        inc = r["incidencies"]
        if inc["pics_seq"] or inc["rafegues"]:
            print(f"   ↳ Incidències -> Pics (seq): {inc['pics_seq']} | Ràfegues: {inc['rafegues']}")
    print("=" * 95 + "\n")


def main() -> None:
    print("=== Analitzador de Qualitat de Xarxa (FES 2026-2027 - Beta L3) ===")
    while True:
        ruta = input("\nIntrodueix la ruta del fitxer CSV/JSON (o 's' per sortir): ").strip()
        if ruta.lower() == "s":
            print("Sortint del programa.")
            break
        try:
            enllacos = llegir_fitxer(ruta)
        except ErrorValidacio as e:
            print(f"[ERROR DE VALIDACIÓ] {e}")
            continue
        except Exception as e:
            print(f"[ERROR] No s'ha pogut processar el fitxer: {e}")
            continue

        resultats = [AnalitzadorQualitat(enllac).analitzar() for enllac in enllacos.values()]
        mostrar_resum(resultats)

        desar = input("Vols exportar l'informe a JSON? (s/n): ").strip().lower()
        if desar == "s":
            ruta_out = input("Nom del fitxer de sortida (ex: informe.json): ").strip() or "informe.json"
            exportar_informe_json(resultats, ruta_out)
            print(f"Informe desat correctament a '{ruta_out}'.")


if __name__ == "__main__":
    main()