"""Canonical class-label helpers (21 PlantVillage classes).

``ml/configs/labels.json`` is the single source of truth for the mapping
between the raw dataset folder names and the project's canonical class names
plus their Persian display strings.
"""
from __future__ import annotations

import json
from pathlib import Path

from config import ROOT

LABELS_PATH = ROOT / "ml" / "configs" / "labels.json"


def _raw() -> dict:
    with open(LABELS_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_label_map() -> dict:
    """canonical class name -> {raw, plant, health, disease_fa}"""
    return _raw()["canonical"]


def load_plants() -> dict:
    """plant name -> {fa}"""
    return _raw()["plants"]


def canonical_classes() -> list[str]:
    """Deterministic, ordered canonical class list."""
    return sorted(load_label_map().keys())


def folder_to_canonical() -> dict:
    """raw dataset folder name -> canonical class name."""
    return {v["raw"]: k for k, v in load_label_map().items()}


def plant_fa(plant: str) -> str:
    return load_plants().get(plant, {}).get("fa", plant)


def plants_fa_map() -> dict:
    """Flat {plant_name: persian_name} for the backend."""
    return {k: v.get("fa", k) for k, v in load_plants().items()}
