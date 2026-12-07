from typing import TYPE_CHECKING, Literal

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
import scipy.constants as consts
from optype.numpy.ctypeslib import Complex128
from scipy.integrate import solve_ivp

if TYPE_CHECKING:
    from scipy.integrate._ivp.ivp import OdeResult

type Complex = npt.NDArray[np.complex128]
type Real = npt.NDArray[np.float64]
type Matrix = npt.NDArray[np.number]
type OdeComplex = OdeResult[np.complex128]
type Vec3 = np.ndarray[tuple[Literal[3]], np.dtype[np.float64]]


def hamiltonian(mag_field: Vec3) -> Complex:
    mu_B = consts.value("Bohr magneton")
    g_e = consts.value("electron g factor")

    B_x, B_y, B_z = mag_field
    return g_e * mu_B / 2 * np.array([[B_z, B_x - 1j * B_y], [B_x + 1j * B_y, -B_z]])


def commutator(a: Matrix, b: Matrix) -> Matrix:
    return a @ b - b @ a


def equation(hamiltonian: Complex):
    def _equation(_time: float, density_vec: Complex):
        rho: Complex = density_vec.reshape(2, 2)
        return ((-1j / consts.hbar) * commutator(hamiltonian, rho)).ravel()

    return _equation


# time
T_MIN = 0
T_MAX = 60e-12


def solve(hamiltonian: Complex) -> OdeComplex:
    # |0><0|
    density_matrix_init: Complex = np.array([1, 0, 0, 0], dtype=np.complex128)

    return solve_ivp(
        equation(hamiltonian),
        [T_MIN, T_MAX],
        density_matrix_init,
        max_step=T_MAX / 1000,
    )


def plot_density(t: Real, rho_00: Complex, rho_11: Complex):
    # Plotting
    fig = plt.figure()
    ax1 = fig.add_subplot(1, 1, 1)
    ax1.plot(t * 1e12, rho_00.real, label=r"$\rho_{00}$", color="b")
    ax1.plot(t * 1e12, rho_11.real, label=r"$\rho_{11}$", color="r")

    # Legend Placement
    ax1.legend(
        fontsize=14, frameon=False, loc="center left", bbox_to_anchor=(0.75, 0.5)
    )
    ax1.set_xlabel("Time [ps]", fontsize=14)
    ax1.set_ylabel("Density Matrix Diagonal Entries", fontsize=14)
    plt.show()


if __name__ == "__main__":
    # magnetic field -> z
    H_z = hamiltonian(np.array([0, 0, 1]))

    sol = solve(H_z)
    plot_density(sol.t, sol.y[0], sol.y[3])

    # magnetic field -> x
    H_x = hamiltonian(np.array([1, 0, 0]))

    sol = solve(H_x)
    plot_density(sol.t, sol.y[0], sol.y[3])
