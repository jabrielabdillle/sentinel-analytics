import numpy as np
from src.sentinel.analysis import psi

def test_psi_identical_distribution():
    assert psi(np.arange(100),np.arange(100)) == 0

def test_psi_detects_shift_and_handles_constant_reference():
    assert psi(np.arange(100),np.arange(100)+100) > 1
    assert np.isfinite(psi(np.ones(100),np.ones(30)*2))
