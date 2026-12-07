from typing import TYPE_CHECKING, Callable, Literal

import matplotlib.pyplot as plt
import numpy as np
import numpy.typing as npt
import quimb as qu
import scipy.constants as consts
from scipy.integrate import solve_ivp

if TYPE_CHECKING:
    from scipy.integrate._ivp.ivp import OdeResult

type Complex = npt.NDArray[np.complex128]
type Real = npt.NDArray[np.float64]
type Matrix = npt.NDArray[np.number]
type OdeComplex = OdeResult[np.complex128]
type Vec3 = np.ndarray[tuple[Literal[3]], np.dtype[np.float64]]
type Dissipator = Callable[[float, Complex], Complex]


def hamiltonian(mag_field: Vec3) -> Complex:
    mu_B = consts.value("Bohr magneton")
    g_e = consts.value("electron g factor")

    B_x, B_y, B_z = mag_field
    return g_e * mu_B / 2 * np.array([[B_z, B_x - 1j * B_y], [B_x + 1j * B_y, -B_z]])


def density_op(a: Complex) -> Complex:
    return a @ dagger(a)


def dagger(a: Matrix) -> Matrix:
    return np.transpose(np.conj(a))


def commutator(a: Matrix, b: Matrix) -> Matrix:
    return a @ b - b @ a


def anticommutator(a: Matrix, b: Matrix) -> Matrix:
    return a @ b + b @ a


def dissipator_decay(gamma: float, rho: Complex) -> Complex:
    L_decay = qu.up() @ qu.down().H

    return gamma * (
        L_decay @ rho @ L_decay.H - 1 / 2 * anticommutator(L_decay.H @ L_decay, rho)
    )


def dissipator_dephase(gamma: float, rho: Complex) -> Complex:
    L_dephase = qu.pauli("Z")

    return gamma * (
        2 * L_dephase @ rho @ L_dephase.H - anticommutator(L_dephase.H @ L_dephase, rho)
    )


def equation(hamiltonian: Complex, dissipator: Dissipator, gamma: float):
    def _equation(_time: float, rho_vec: Complex):
        rho: Complex = rho_vec.reshape(2, 2)
        eq = (-1j / consts.hbar) * commutator(hamiltonian, rho) + dissipator(gamma, rho)

        return eq.ravel()

    return _equation


# time
T_MIN = 0
T_MAX = 600e-9


def solve(
    rho: Complex, hamiltonian: Complex, dissipator: Dissipator, gamma: float
) -> OdeComplex:
    rho = np.asarray(rho, dtype=np.complex128).ravel()
    print(rho)

    return solve_ivp(
        equation(hamiltonian, dissipator, gamma),
        [T_MIN, T_MAX],
        rho,
        t_eval=np.linspace(T_MIN, T_MAX, 2000),
        rtol=1e-8,
        atol=1e-10,
    )


def plot_density(t: Real, rho: Complex):
    rho_00, rho_01, rho_10, rho_11 = rho

    # Plotting
    fig = plt.figure(figsize=(12, 5))
    gs = fig.add_gridspec(2, 6)

    ## states and purity
    ax1 = fig.add_subplot(gs[:, :3])
    ax1.plot(t * 1e9, rho_00.real, label=r"$\rho_{00}$", color="b")
    ax1.plot(t * 1e9, rho_11.real, label=r"$\rho_{11}$", color="r")

    # Tr(rho^2) = sum of |rho_ij|^2 for Hermitian rho
    purity = sum(np.abs(element) ** 2 for element in rho)
    ax1.plot(t * 1e9, purity, label=r"Purity $Tr(\rho^2)$", color="k", linestyle="--")

    ax1.legend(fontsize=14, frameon=False, loc="center right")
    ax1.set_xlabel("Time [ns]", fontsize=14)
    ax1.set_ylabel("Density Matrix Diagonal and Purity", fontsize=14)

    ## real phase
    ax2 = fig.add_subplot(gs[0, 4:])
    ax2.plot(t * 1e9, rho_01.real, label=r"$Re(\rho_{01})$", color="green")
    ax2.plot(t * 1e9, rho_10.real, label=r"$Re(\rho_{10})$", color="olive")

    ax2.legend(fontsize=10, frameon=False, loc="upper right")
    ax2.set_ylabel("Off-Diagonal (Real)", fontsize=10)

    ## imaginary phase
    ax3 = fig.add_subplot(gs[1, 4:])
    ax3.plot(t * 1e9, rho_01.imag, label=r"$Im(\rho_{01})$", color="green")
    ax3.plot(t * 1e9, rho_10.imag, label=r"$Im(\rho_{10})$", color="olive")

    ax3.legend(fontsize=10, frameon=False, loc="upper right")
    ax3.set_xlabel("Time [ns]", fontsize=10)
    ax3.set_ylabel("Off-Diagonal (Imaginary)", fontsize=10)

    plt.show()


if __name__ == "__main__":
    plt.switch_backend("QtAgg")

    H = hamiltonian(np.array([0, 0, 4e-4]))
    print(H)

    rho = density_op(qu.down())
    sol = solve(rho, H, dissipator_decay, 1 / 111e-9)
    plot_density(sol.t, sol.y)

    rho = np.array([[0.75, 0.25], [0.25, 0.25]], dtype=np.complex128)
    sol = solve(rho, H, dissipator_dephase, 1 / 333e-9)
    plot_density(sol.t, sol.y)
