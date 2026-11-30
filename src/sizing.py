"""Series/parallel sizing of a battery pack for a multirotor eVTOL mission.

Model: equivalent open-circuit voltage plus one resistance per cell, lumped
cell temperature, and rotor power from momentum theory. Standard library only.
"""
from __future__ import annotations

import csv
import math
import tomllib
from dataclasses import dataclass
from pathlib import Path

G = 9.80665          # m/s^2
R_AIR = 287.05       # J/(kg K)
P_SEA_LEVEL = 101325.0

# Generic NMC/NCA open-circuit voltage curve (assumption, not cell specific).
OCV_TABLE = (
    (0.00, 3.00), (0.05, 3.30), (0.10, 3.45), (0.20, 3.55), (0.30, 3.62),
    (0.40, 3.68), (0.50, 3.75), (0.60, 3.84), (0.70, 3.93), (0.80, 4.00),
    (0.90, 4.08), (1.00, 4.18),
)


@dataclass(frozen=True)
class Cell:
    name: str
    capacity_ah: float      # datasheet minimum capacity
    i_cont_max_a: float
    dcir_ohm: float
    mass_kg: float
    diameter_m: float
    height_m: float


@dataclass(frozen=True)
class Result:
    cell: str
    series: int
    parallel: int
    case: str
    pack_mass_kg: float
    all_up_mass_kg: float
    nominal_energy_wh: float
    peak_power_w: float
    peak_cell_current_a: float
    min_cell_voltage_v: float
    max_cell_temperature_c: float
    final_soc: float
    failures: tuple[str, ...]

    @property
    def passed(self) -> bool:
        return not self.failures


def load_cells(path: str | Path) -> list[Cell]:
    with open(path, newline="", encoding="utf-8") as handle:
        return [
            Cell(
                name=row["name"],
                capacity_ah=float(row["capacity_min_ah"]),
                i_cont_max_a=float(row["i_cont_max_a"]),
                dcir_ohm=float(row["dcir_mohm"]) / 1000.0,
                mass_kg=float(row["mass_kg"]),
                diameter_m=float(row["diameter_mm"]) / 1000.0,
                height_m=float(row["height_mm"]) / 1000.0,
            )
            for row in csv.DictReader(handle)
        ]


def load_config(path: str | Path) -> dict:
    with open(path, "rb") as handle:
        return tomllib.load(handle)


def ocv(soc: float) -> float:
    """Open-circuit voltage by linear interpolation, clamped to 0..1."""
    soc = min(max(soc, 0.0), 1.0)
    for (s0, v0), (s1, v1) in zip(OCV_TABLE, OCV_TABLE[1:]):
        if soc <= s1:
            return v0 + (v1 - v0) * (soc - s0) / (s1 - s0)
    return OCV_TABLE[-1][1]


def hover_rotor_power_w(mass_kg: float, ambient_c: float, aircraft: dict) -> float:
    """Electrical power for the rotors in hover (momentum theory)."""
    density = P_SEA_LEVEL / (R_AIR * (ambient_c + 273.15))
    disk_area = aircraft["rotor_count"] * math.pi * (aircraft["rotor_diameter_m"] / 2) ** 2
    thrust = mass_kg * G
    ideal = thrust ** 1.5 / math.sqrt(2 * density * disk_area)
    return ideal / (aircraft["figure_of_merit"] * aircraft["drive_efficiency"])


def pack_current_a(power_w: float, emf_v: float, resistance_ohm: float) -> float | None:
    """Solve power = (emf - I*R) * I. Returns None if the pack cannot supply it."""
    if resistance_ohm == 0:
        return power_w / emf_v
    discriminant = emf_v ** 2 - 4 * resistance_ohm * power_w
    if discriminant < 0:
        return None
    return (emf_v - math.sqrt(discriminant)) / (2 * resistance_ohm)


def simulate(cell: Cell, parallel: int, case: dict, config: dict, dt: float = 1.0) -> Result:
    pack, model, limits = config["pack"], config["cell_model"], config["limits"]
    aircraft = config["aircraft"]
    series = pack["series"]

    pack_mass = series * parallel * cell.mass_kg * pack["mass_overhead_factor"]
    all_up = aircraft["dry_mass_kg"] + aircraft["payload_kg"] + pack_mass
    hover = hover_rotor_power_w(all_up, case["ambient_c"], aircraft)

    capacity_ah = cell.capacity_ah * case["capacity_factor"]
    r_cell = cell.dcir_ohm * model["resistance_factor"] * case["ageing_resistance_factor"]
    r_pack = series * r_cell / parallel + pack["interconnect_resistance_mohm"] / 1000.0

    area = math.pi * cell.diameter_m * cell.height_m
    h_a = model["heat_transfer_w_per_m2k"] * area
    heat_capacity = cell.mass_kg * model["specific_heat_j_per_kgk"]

    soc, temperature = 1.0, case["ambient_c"]
    peak_power = peak_current = 0.0
    min_voltage, max_temperature = float("inf"), temperature
    failures: list[str] = []

    for phase in config["mission"]:
        power = hover * phase["power_factor"] + aircraft["avionics_power_w"]
        peak_power = max(peak_power, power)
        for _ in range(int(round(phase["duration_s"] / dt))):
            emf = series * ocv(soc)
            current = pack_current_a(power, emf, r_pack)
            if current is None:
                failures.append("power not deliverable")
                break
            cell_current = current / parallel
            voltage = ocv(soc) - cell_current * r_cell
            heat = cell_current ** 2 * r_cell - h_a * (temperature - case["ambient_c"])
            temperature += heat * dt / heat_capacity
            soc -= cell_current * dt / 3600.0 / capacity_ah
            peak_current = max(peak_current, cell_current)
            min_voltage = min(min_voltage, voltage)
            max_temperature = max(max_temperature, temperature)
            if soc <= 0:
                failures.append("pack empty before end of mission")
                break
        if failures:
            break

    # A run that stops early reports only why it stopped: its extremes are incomplete.
    if not failures:
        if peak_current > cell.i_cont_max_a * limits["current_derating"]:
            failures.append("current")
        if min_voltage < limits["min_loaded_cell_voltage_v"]:
            failures.append("voltage")
        if max_temperature > limits["max_cell_temperature_c"]:
            failures.append("temperature")
        if soc < limits["min_final_soc"]:
            failures.append("reserve")

    return Result(
        cell=cell.name, series=series, parallel=parallel, case=case["name"],
        pack_mass_kg=pack_mass, all_up_mass_kg=all_up,
        nominal_energy_wh=series * parallel * cell.capacity_ah * 3.6,
        peak_power_w=peak_power, peak_cell_current_a=peak_current,
        min_cell_voltage_v=min_voltage, max_cell_temperature_c=max_temperature,
        final_soc=max(soc, 0.0), failures=tuple(failures),
    )


def sweep(cells: list[Cell], config: dict) -> list[Result]:
    return [
        simulate(cell, parallel, case, config)
        for cell in cells
        for parallel in config["pack"]["parallel_options"]
        for case in config["cases"]
    ]


def feasible_packs(results: list[Result]) -> list[Result]:
    """Configurations that pass every case, lightest first.

    Each entry is the result for the case with the lowest final state of charge.
    """
    grouped: dict[tuple[str, int], list[Result]] = {}
    for result in results:
        grouped.setdefault((result.cell, result.parallel), []).append(result)
    passing = [
        min(group, key=lambda r: r.final_soc)
        for group in grouped.values()
        if all(r.passed for r in group)
    ]
    return sorted(passing, key=lambda r: (r.pack_mass_kg, -r.final_soc))
