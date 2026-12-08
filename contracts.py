"""Validate the shared scenario contract before executing either model."""
import math

def validate(data, config):
    health, cycles, emissions = data
    if not all(math.isfinite(x) for x in data):
        raise ValueError("Inputs must be finite")
    if not 0 <= health <= 1 or cycles < 0 or not cycles.is_integer():
        raise ValueError("Health must be in [0,1]; cycles must be a non-negative integer")
    if emissions < 0 or not 0 <= config["threshold"] <= 1:
        raise ValueError("Invalid emissions or threshold")
    if type(config["iterations"]) is not int or config["iterations"] < 1:
        raise ValueError("Iterations must be a positive integer")
