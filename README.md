# Analitzador de Qualitat de Xarxa (Latència, Jitter i Pèrdua de Paquets)

Projecte Final de **Fonaments d'Enginyeria de Software (FES)** - Curs 2026-2027 (UAB).  
**Equip:** Dirk Espinza Ascoy (NIU: 1796875) i Pol Gonzalez Asnesio (NIU: 1793105).

## Descripció
Aplicació modular de terminal en Python 3 (biblioteca estàndard) que llegeix registres de mesures de xarxa (CSV o JSON), calcula RTT (mitjà, mínim, màxim), jitter i percentatge de pèrdua, detecta pics i ràfegues de pèrdua, classifica la qualitat de l'enllaç (*Òptim*, *Acceptable*, *Degradat* o *Crític*) i permet exportar l'informe en JSON.

## Execució
```bash
python3 main.py