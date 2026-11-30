import math
from pathlib import Path

import pytest

from src.report import build_report
from src.sizing import (feasible_packs, hover_rotor_power_w, load_cells, load_config,
                        ocv, pack_current_a, simulate, sweep)

ROOT = Path(__file__).resolve().parents[1]


@pytest.fixture()
def cells():
    return load_cells(ROOT / "data" / "cells.csv")


@pytest.fixture()
def config():
    return load_config(ROOT / "config" / "design.toml")


def by_name(cells, suffix):
    return next(c for c in cells if c.name.endswith(suffix))


def test_ocv_limits_and_monotonic():
    values = [ocv(i / 100) for i in range(101)]
    assert values == sorted(values)
    assert ocv(-1) == 3.00 and ocv(2) == 4.18


@pytest.mark.parametrize("power", [100.0, 1500.0, 3000.0])
def test_current_solution_delivers_requested_power(power):
    current = pack_current_a(power, 45.0, 0.07)
    assert (45.0 - current * 0.07) * current == pytest.approx(power)


def test_power_beyond_pack_limit_is_rejected():
    limit = 45.0 ** 2 / (4 * 0.07)
    assert pack_current_a(limit * 1.01, 45.0, 0.07) is None


def test_hover_power_matches_hand_calculation(config):
    aircraft = config["aircraft"]
    density = 101325.0 / (287.05 * 298.15)
    area = 4 * math.pi * 0.28 ** 2
    expected = (12.0 * 9.80665) ** 1.5 / math.sqrt(2 * density * area) / (0.65 * 0.80)
    assert hover_rotor_power_w(12.0, 25.0, aircraft) == pytest.approx(expected)


def test_zero_resistance_gives_charge_balance(cells, config):
    """Without losses, charge drawn equals the integral of power over voltage."""
    config["cell_model"]["resistance_factor"] = 0.0
    config["pack"]["interconnect_resistance_mohm"] = 0.0
    config["mission"] = [{"name": "short", "duration_s": 1, "power_factor": 1.0}]
    cell = by_name(cells, "P45B")
    result = simulate(cell, 4, config["cases"][0], config)
    charge_ah = result.peak_power_w / (12 * ocv(1.0)) / 3600.0
    assert 1 - result.final_soc == pytest.approx(charge_ah / 4 / cell.capacity_ah)
    assert result.max_cell_temperature_c == pytest.approx(25.0)


def test_mass_and_energy(cells, config):
    result = simulate(by_name(cells, "P50B"), 5, config["cases"][0], config)
    assert result.pack_mass_kg == pytest.approx(60 * 0.071 * 1.35)
    assert result.all_up_mass_kg == pytest.approx(10.0 + result.pack_mass_kg)
    assert result.nominal_energy_wh == pytest.approx(60 * 4.85 * 3.6)


def test_more_parallel_cells_lower_cell_current(cells, config):
    cell = by_name(cells, "P45B")
    three = simulate(cell, 3, config["cases"][0], config)
    five = simulate(cell, 5, config["cases"][0], config)
    assert five.peak_cell_current_a < three.peak_cell_current_a
    assert five.max_cell_temperature_c < three.max_cell_temperature_c


def test_aged_pack_is_worse_than_new(cells, config):
    cell = by_name(cells, "P45B")
    new = simulate(cell, 5, config["cases"][0], config)
    aged = simulate(cell, 5, config["cases"][1], config)
    assert aged.final_soc < new.final_soc
    assert aged.min_cell_voltage_v < new.min_cell_voltage_v


def test_feasible_packs_pass_every_case_and_are_sorted(cells, config):
    results = sweep(cells, config)
    packs = feasible_packs(results)
    assert packs
    assert [p.pack_mass_kg for p in packs] == sorted(p.pack_mass_kg for p in packs)
    for pack in packs:
        assert all(r.passed for r in results
                   if (r.cell, r.parallel) == (pack.cell, pack.parallel))


def test_committed_results_are_up_to_date(cells, config):
    committed = (ROOT / "results" / "sizing_results.md").read_text(encoding="utf-8")
    assert committed == build_report(cells, config)
