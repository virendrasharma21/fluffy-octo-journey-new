def stat_mech_heat_capacity_two_level(E_gap, T, N_particles):
    '''
    domain: ['Statistical Mechanics']
    subdomain: ['Ensembles', 'Canonical']
    function: "Two-level: C = N*k_B*(E_gap/(2*k_BT))^2 / cosh^2(E_gap/(2*k_BT)) (Schottky peak)"
    y_as_x: ['partition_function_two_level']
    :param E_gap: "Energy gap in joules"
    :param T: "Temperature in kelvin"
    :param N_particles: "Number of particles"
    :return: "Heat capacity in J/K"
    '''
    import numpy as np
    import sympy as sp

    kB = float(k_B)
    # Canonical spectrum for one two-level system: ground state 0 and excited E_gap.
    levels = [0.0, float(E_gap)]

    # Build Z(beta) = sum_i exp(-beta E_i) symbolically, then do the *thermodynamic
    # derivatives* honestly: U = -d ln Z / d beta, and C = dU/dT with beta = 1/(kB T).
    beta, Tsym = sp.symbols('beta T', positive=True)
    Z = sum(sp.exp(-beta * Ei) for Ei in levels)
    U_beta = -sp.diff(sp.log(Z), beta)            # internal energy per particle, U(beta)
    U_T = U_beta.subs(beta, 1 / (kB * Tsym))      # re-express in temperature
    C_one = sp.diff(U_T, Tsym)                    # C = dU/dT (single system)

    C_val = float(C_one.subs(Tsym, float(T)))
    return float(N_particles) * C_val
    # check: E_gap = k_B*T (x=E_gap/k_BT=1), N=1 -> C/k_B = e/(e+1)^2 = 0.19661;
    #   Schottky closed form N*k_B*x^2/cosh(x/2)^2 with x->E_gap/(2 k_B T) agrees.
    #   Peak at E_gap/(k_B T) ~ 2.40 with C/(N k_B) ~ 0.4392.
