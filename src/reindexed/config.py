"""Acquisition parameters and unit cell. Only the cell metric enters the method."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Experiment:
    wavelength: float = 0.02508          # Angstrom, 200 kV
    calibration: float = 0.00583         # 1/Angstrom per pixel
    precession_deg: float = 1.0          # precession semi-angle
    shape: tuple[int, int] = (512, 512)
    chip_gap: tuple[int, int] = (254, 259)   # rows/columns masked on both axes


@dataclass(frozen=True)
class Cell:
    a: float = 11.429
    b: float = 6.597
    c: float = 11.395
    alpha: float = 90.0
    beta: float = 95.750
    gamma: float = 90.0
