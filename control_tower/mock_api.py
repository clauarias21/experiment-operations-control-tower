"""Local mock API-shaped data access; no network calls."""

from __future__ import annotations

import pandas as pd


def list_experiments(frame: pd.DataFrame) -> list[dict]:
    return frame.where(pd.notna(frame), None).to_dict(orient="records")


def get_experiment(frame: pd.DataFrame, project_id: str) -> dict | None:
    matches = frame.loc[frame["project_id"] == project_id]
    return None if matches.empty else matches.iloc[0].where(pd.notna(matches.iloc[0]), None).to_dict()


def list_suppliers(frame: pd.DataFrame) -> list[dict]:
    supplier_rows = frame.loc[frame["target_supplier"].astype(str).ne(""), ["target_supplier", "target_order_status", "target_eta"]]
    return supplier_rows.rename(columns={"target_supplier": "supplier"}).where(pd.notna(supplier_rows), None).to_dict(orient="records")

