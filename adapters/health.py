"""Use DLR's native Health_Index and degradation function."""
from types import SimpleNamespace
import numpy as np
from vendor.system_health_index_framework import Health_Index
from vendor.degradation_methods import exponential_degradation

def run_health(initial_health, cycles):
    index = Health_Index(_id="demo_part", start_value=np.array([initial_health]),
                         prediction_method=exponential_degradation)
    value = initial_health
    for cycle in range(1, cycles + 1):
        row = SimpleNamespace(cycle=cycle, excitation_energy_level=0.5,
                              initial_wear=0.0)
        value += index.prediction_method(index, row)
    return float(value)
