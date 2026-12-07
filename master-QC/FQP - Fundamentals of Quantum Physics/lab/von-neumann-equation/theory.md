# density matrix

$$\rho(t) = \ket{\psi(t)}\bra{\psi(t)}$$

# von neumann equation

$$\frac{d}{dt} \rho(t) = \frac{1}{i\hbar} [H, \rho(t)]$$

## rabi oscilations
> the hamiltonian of the spin of an electron in a static magnetic field

$$
H = - \frac{g_e \mu_B}{2} \begin{pmatrix}
B_z && B_x - i B_y \\
B_x + i B_y && -B_z 
\end{pmatrix}
$$

where:
- $g_e \approx  2$ - g-factor of electrons
- $\mu_B = 9.274  10^{-24} JT^{-1}$ - magnetic moment of electrons (Bohr magneton)

### examples
- magnetic field in x direction
$$
\vec{B_x} = (1, 0, 0) T \\
\Rightarrow  H_x = - \mu_B \begin{pmatrix}
0 && 1 \\
1 && 0
\end{pmatrix}
$$

- magnetic field in z direction
$$
\vec{B_z} = (0, 0, 1) T \\
\Rightarrow  H_z = - \mu_B \begin{pmatrix}
1 && 0 \\
0 && -1
\end{pmatrix}
$$
