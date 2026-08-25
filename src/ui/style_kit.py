"""Boite a outils visuelle : cartes KPI, tableaux stylises, couleurs d'ecart.

Adapte, avec son autorisation, de la bibliotheque de composants Streamlit de
l'application interne dont cette demo s'inspire (memes fonctions, meme rendu).
Aucune donnee ni logique metier propre a un fournisseur reel n'est presente ici :
ce module ne fait que du rendu visuel generique.
"""
from __future__ import annotations

from pathlib import Path

import pandas as pd
import streamlit as st

DISPLAY_EPSILON_2_DEC = 0.005

COLOR_PANEL = "#ffffff"
COLOR_PANEL_SOFT = "#dbdddf"
COLOR_BORDER = "#d7dee8"
COLOR_TEXT = "#1f2937"
COLOR_MUTED = "#64748b"
COLOR_INFO = "#2563eb"
COLOR_SUCCESS = "#16a34a"
COLOR_WARNING = "#b45309"
COLOR_DANGER = "#b91c1c"
COLOR_DANGER_BG = "#fee2e2"


def apply_global_theme() -> None:
    css_path = Path(__file__).resolve().parent / "metrics.css"
    if css_path.exists():
        st.markdown(f"<style>{css_path.read_text(encoding='utf-8')}</style>", unsafe_allow_html=True)


# === CARTES DE KPI ===============================================================

def kpi_card_recap(col, title, value, delta_text, delta_color) -> None:
    with col:
        html = f"""
        <div style="background-color:{COLOR_PANEL}; padding:16px; border-radius:12px; border:1px solid {COLOR_BORDER}; text-align:center;">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value}</div>
        <div style="font-size:12px; margin-top:8px; color:{delta_color}; font-weight:600;">{delta_text}</div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)


def kpi_card_recap_small(col, title, value, subtitle="") -> None:
    with col:
        html = f"""
        <div style="background-color:{COLOR_PANEL}; padding:16px; border-radius:12px; border:1px solid {COLOR_BORDER}; text-align:center;">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value}</div>
        <div style="font-size:12px; margin-top:8px; color:{COLOR_INFO}; font-weight:600;">{subtitle}</div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)


def kpi_card_compa2(col, title1, title2, value1, value2, delta_text="", delta_color="#9ca3af") -> None:
    with col:
        delta_html = (
            f'<div style="font-size:12px; margin-top:8px; color:{delta_color}; font-weight:600; text-align:center;">{delta_text}</div>'
            if delta_text
            else ""
        )
        html = f"""
        <div style="background-color:{COLOR_PANEL}; padding:16px; border-radius:12px; border:1px solid {COLOR_BORDER};">
        <div style="display:flex;justify-content:space-between;text-align:center;line-height:1.1;">
        <div style="flex:1;border-right:1px solid {COLOR_BORDER};">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title1}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value1}</div>
        </div>
        <div style="flex:1;">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title2}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value2}</div>
        </div>
        </div>
        {delta_html}
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)


def kpi_card_compa3(col, title1, title2, title3, value1, value2, value3) -> None:
    with col:
        html = f"""
        <div style="background-color:{COLOR_PANEL}; padding:16px; border-radius:12px; border:1px solid {COLOR_BORDER};min-height:95px;display:flex;align-items:center;">
        <div style="display:flex;width:100%;text-align:center;line-height:1.1;">
        <div style="flex:1;border-right:1px solid {COLOR_BORDER};">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title1}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value1}</div>
        </div>
        <div style="flex:1;border-right:1px solid {COLOR_BORDER};">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title2}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value2}</div>
        </div>
        <div style="flex:1;">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title3}</div>
        <div style="font-size:18px; color:{COLOR_TEXT}; font-weight:700; margin-top:4px;">{value3}</div>
        </div>
        </div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)


def kpi_card_ecart(col, title, value, value_color=COLOR_TEXT) -> None:
    with col:
        html = f"""
        <div style="background-color:{COLOR_PANEL}; padding:16px; border-radius:12px; border:1px solid {COLOR_BORDER}; text-align:center;min-height:95px;display:flex;align-items:center;justify-content:center;flex-direction:column;">
        <div style="font-size:18px; color:{COLOR_MUTED}; font-weight:600;">{title}</div>
        <div style="font-size:18px; color:{value_color}; font-weight:700; margin-top:4px;">{value}</div>
        </div>
        """
        st.markdown(html, unsafe_allow_html=True)


_ICON_KPI_STYLES = {
    "cart": ("#dbeafe", "#2563eb", '<circle cx="9" cy="20" r="1.5"/><circle cx="17" cy="20" r="1.5"/><path d="M3 4h2l2.4 12.2a2 2 0 0 0 2 1.6h7.2a2 2 0 0 0 2-1.6L21 8H6"/>'),
    "package": ("#ede9fe", "#7c3aed", '<path d="M3 8l9-5 9 5-9 5-9-5z"/><path d="M3 8v9l9 5 9-5V8"/><path d="M12 13V22"/>'),
    "moneybag": ("#dcfce7", "#16a34a", '<path d="M9 3h6l2 4H7l2-4z"/><path d="M6 7h12l1.5 4A7 7 0 0 1 12 21 7 7 0 0 1 4.5 11L6 7z"/>'),
    "alarm": ("#fee2e2", "#dc2626", '<circle cx="12" cy="13" r="8"/><path d="M12 9v4l3 2"/><path d="M5 3 2 6M19 3l3 3"/>'),
    "checkcircle": ("#dcfce7", "#16a34a", '<circle cx="12" cy="12" r="9"/><path d="M8 12l3 3 5-6"/>'),
    "document": ("#ede9fe", "#7c3aed", '<path d="M7 3h7l4 4v14H7z"/><path d="M14 3v4h4"/><path d="M9.5 12h5M9.5 15h5M9.5 9h2"/>'),
    "shieldalert": ("#fee2e2", "#dc2626", '<path d="M12 3l7 3v6c0 5-3.5 7.5-7 9-3.5-1.5-7-4-7-9V6l7-3z"/><path d="M12 8v4"/><path d="M12 15h.01"/>'),
}


def render_icon_kpi_card(col, title, value, subtitle, icon_name, value_color=None, card_bg=None) -> None:
    bg_color, fg_color, paths = _ICON_KPI_STYLES.get(icon_name, ("#e8f0fe", COLOR_INFO, ""))
    icon_svg = (
        f'<svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="{fg_color}" '
        f'stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">{paths}</svg>'
    )
    html = (
        f'<div style="background:{card_bg or COLOR_PANEL};border:1px solid {COLOR_BORDER};border-radius:14px;padding:18px;">'
        f'<div style="width:38px;height:38px;border-radius:50%;background:{bg_color};display:flex;align-items:center;justify-content:center;margin-bottom:10px;">{icon_svg}</div>'
        f'<div style="font-size:13px;color:{COLOR_MUTED};">{title}</div>'
        f'<div style="font-size:20px;font-weight:700;color:{value_color or COLOR_TEXT};margin-top:2px;">{value}</div>'
        f'<div style="font-size:12px;color:{COLOR_MUTED};margin-top:6px;">{subtitle}</div>'
        '</div>'
    )
    with col:
        st.markdown(html, unsafe_allow_html=True)


def render_status_table(status_col_label, status_rows, value_columns, status_colors, total_row=None) -> None:
    """Tableau avec puce coloree par statut + colonnes numeriques alignees a droite.

    status_rows: liste de (label_statut, [valeurs deja formatees en str, ...])
    """
    columns_template = f"2fr {' '.join(['1fr'] * len(value_columns))}"
    header_cells = f'<div style="font-size:12px;color:{COLOR_MUTED};font-weight:600;">{status_col_label}</div>'
    for label in value_columns:
        header_cells += f'<div style="font-size:12px;color:{COLOR_MUTED};font-weight:600;text-align:right;">{label}</div>'
    header_html = f'<div style="display:grid;grid-template-columns:{columns_template};gap:16px;padding:0 4px 10px 4px;border-bottom:1px solid #eef1f5;">{header_cells}</div>'

    rows_html = ""
    for status_label, values in status_rows:
        dot_color = status_colors.get(status_label, COLOR_MUTED)
        cells = (
            f'<div style="display:flex;align-items:center;gap:8px;font-size:14px;color:{COLOR_TEXT};">'
            f'<span style="width:9px;height:9px;border-radius:50%;background:{dot_color};flex-shrink:0;"></span>'
            f'<span>{status_label}</span></div>'
        )
        for value in values:
            cells += f'<div style="text-align:right;font-size:14px;color:{COLOR_TEXT};">{value}</div>'
        rows_html += f'<div style="display:grid;grid-template-columns:{columns_template};gap:16px;align-items:center;padding:12px 4px;border-bottom:1px solid #f1f5f9;">{cells}</div>'

    total_html = ""
    if total_row is not None:
        total_label, total_values = total_row
        cells = f'<div style="font-weight:700;color:{COLOR_INFO};">{total_label}</div>'
        for value in total_values:
            cells += f'<div style="text-align:right;font-weight:700;color:{COLOR_INFO};">{value}</div>'
        total_html = f'<div style="display:grid;grid-template-columns:{columns_template};gap:16px;align-items:center;padding:12px 4px 4px 4px;">{cells}</div>'

    st.markdown(
        f'<div style="background:{COLOR_PANEL};border:1px solid {COLOR_BORDER};border-radius:14px;padding:16px 20px;">{header_html}{rows_html}{total_html}</div>',
        unsafe_allow_html=True,
    )


# === COULEURS D'ECART A LA LIGNE =================================================

def _cell_style(color=COLOR_TEXT, weight=600, bg=COLOR_PANEL_SOFT) -> str:
    return f"background-color: {bg}; color: {color}; font-weight: {weight};"


def color_diff_poids(val) -> str:
    if pd.isna(val):
        return ""
    if val > 5:
        return _cell_style(COLOR_DANGER, 700)
    if val < -5:
        return _cell_style(COLOR_WARNING, 700)
    return _cell_style()


def color_diff_qte(val) -> str:
    if pd.isna(val):
        return ""
    if val != 0:
        return _cell_style(COLOR_DANGER, 700)
    return _cell_style()


def color_diff_px_unit(val) -> str:
    try:
        v = float(val)
    except (TypeError, ValueError):
        return ""
    if abs(v) >= DISPLAY_EPSILON_2_DEC:
        return _cell_style(COLOR_DANGER, 700)
    return _cell_style()


def background_ecart(val) -> str:
    return f"background-color: {COLOR_PANEL_SOFT};"
