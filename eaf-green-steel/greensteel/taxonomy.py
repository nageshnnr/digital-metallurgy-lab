"""
India's Taxonomy of Green Steel (Ministry of Steel, December 2024).

Steel from a plant with an emission intensity below 2.2 tCO2e per tonne of
finished steel is green; how green is the percentage by which it sits below
2.2. Stars: below 1.6 five, 1.6 to 2.0 four, 2.0 to 2.2 three. The thresholds
are reviewed every three years, so they live in data.py, not here.

The notification gives the bands as ranges without saying where an exact
boundary value falls. Here a value must be strictly below a limit to earn it:
exactly 1.6 is four star, exactly 2.0 is three star, exactly 2.2 is not green.
"""

from .data import TAXONOMY_THRESHOLD, TAXONOMY_FOUR_STAR, TAXONOMY_FIVE_STAR


def greenness(t_co2_per_tfs: float) -> float:
    """Percentage greenness: how far below 2.2 tCO2e/tfs, 0 if not green."""
    return max(0.0, (TAXONOMY_THRESHOLD - t_co2_per_tfs) / TAXONOMY_THRESHOLD * 100)


def stars(t_co2_per_tfs: float) -> int:
    if t_co2_per_tfs < TAXONOMY_FIVE_STAR:
        return 5
    if t_co2_per_tfs < TAXONOMY_FOUR_STAR:
        return 4
    if t_co2_per_tfs < TAXONOMY_THRESHOLD:
        return 3
    return 0


def label(t_co2_per_tfs: float) -> str:
    s = stars(t_co2_per_tfs)
    return "not green" if s == 0 else f"{s} star, {greenness(t_co2_per_tfs):.0f} % green"
