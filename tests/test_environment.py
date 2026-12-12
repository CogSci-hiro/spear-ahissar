from importlib import import_module

import numpy as np
from scipy.linalg import solve


def test_base_package_and_numerical_stack():
    import_module("ahissar")
    matrix = np.array([[3.0, 1.0], [1.0, 2.0]])
    result = solve(matrix, np.array([9.0, 8.0]))
    np.testing.assert_allclose(result, [2.0, 3.0])


def test_optional_imports():
    for name in ("brian2", "numba", "soundfile", "xarray", "zarr", "matplotlib"):
        import_module(name)


def test_brian2_synthetic_simulation():
    from brian2 import Network, NeuronGroup, ms, prefs

    original_target = prefs.codegen.target
    try:
        prefs.codegen.target = "numpy"
        neurons = NeuronGroup(
            1, "dv/dt = -v / (10*ms) : 1", method="exact", dt=0.1 * ms
        )
        neurons.v = 1.0
        Network(neurons).run(5 * ms)
        np.testing.assert_allclose(neurons.v[:], np.exp(-0.5))
    finally:
        prefs.codegen.target = original_target
