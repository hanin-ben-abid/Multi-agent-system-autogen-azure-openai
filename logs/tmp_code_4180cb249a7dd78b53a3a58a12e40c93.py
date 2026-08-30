# src/mon_package/utils/number_utils.py
"""
number_utils.py - utilitaires numériques

Ce module fournit des fonctions utilitaires pour la manipulation de nombres.
"""

import math
from typing import Union

__all__ = ["is_even"]
__author__ = "Équipe Projet"
__license__ = "MIT"
__version__ = "1.0.0"

def is_even(value: Union[int, float]) -> bool:
    """
    Détermine si un nombre est pair.

    Paramètres:
      - value (int | float): Le nombre à tester.
        - int: accepté directement.
        - float: accepté uniquement s'il est fini (non NaN/inf) et représente un entier (ex. 4.0).

    Retour:
      - bool: True si le nombre est pair, False sinon.

    Exceptions:
      - TypeError: si le type n'est pas numérique attendu (ex. str, list, dict, None, bool).
      - ValueError: si un float n'est pas un entier (ex. 3.5), ou s'il est NaN/inf.

    Comportement:
      - Zéro est considéré pair.
      - Les nombres négatifs sont pris en charge.
      - Les très grands entiers sont acceptés.
      - Les booléens ne sont pas acceptés (malgré leur héritage de int) pour éviter les ambiguïtés.

    Complexité:
      - Temps: O(1)
      - Mémoire: O(1)

    Exemples (texte):
      - is_even(4) -> True
      - is_even(5) -> False
      - is_even(0) -> True
      - is_even(-2) -> True
      - is_even(4.0) -> True
      - is_even(3.5) -> ValueError
      - is_even(float('inf')) -> ValueError
      - is_even('3') -> TypeError
      - is_even(True) -> TypeError
    """
    if isinstance(value, bool):
        raise TypeError("Les booléens ne sont pas des entiers valides pour is_even.")

    if isinstance(value, int):
        return (value % 2) == 0

    if isinstance(value, float):
        if not math.isfinite(value):
            raise ValueError("Les nombres non finis (NaN/inf) ne sont pas des entiers valides.")
        if not value.is_integer():
            raise ValueError("Le float fourni n'est pas un entier.")
        return (int(value) % 2) == 0

    raise TypeError("Type d'entrée non pris en charge: attendu int ou float.")


# src/mon_package/__init__.py
"""
mon_package - package principal
Expose l'API publique du package.
"""

from .utils.number_utils import is_even

__all__ = ["is_even"]
__author__ = "Équipe Projet"
__license__ = "MIT"
__version__ = "1.0.0"


# tests/test_number_utils_is_even.py
# Tests unitaires pour is_even (pytest).

import pytest

from mon_package import is_even

def test_even_positive():
    assert is_even(4) is True

def test_odd_positive():
    assert is_even(5) is False

def test_zero_is_even():
    assert is_even(0) is True

def test_even_negative():
    assert is_even(-4) is True

def test_odd_negative():
    assert is_even(-5) is False

def test_float_integer_even():
    assert is_even(4.0) is True

def test_float_integer_odd():
    assert is_even(-3.0) is False

def test_float_non_integer_raises_value_error():
    with pytest.raises(ValueError):
        is_even(3.5)
    with pytest.raises(ValueError):
        is_even(-2.7)

def test_float_nan_inf_raises_value_error():
    with pytest.raises(ValueError):
        is_even(float('nan'))
    with pytest.raises(ValueError):
        is_even(float('inf'))
    with pytest.raises(ValueError):
        is_even(float('-inf'))

def test_non_numeric_types_raise_type_error():
    for bad in ("3", None, [2], {"n": 2}):
        with pytest.raises(TypeError):
            is_even(bad)

def test_bool_input_raises_type_error():
    with pytest.raises(TypeError):
        is_even(True)
    with pytest.raises(TypeError):
        is_even(False)

def test_very_large_integers():
    big_even = 10 ** 100  # pair
    big_odd = big_even + 1  # impair
    assert is_even(big_even) is True
    assert is_even(big_odd) is False