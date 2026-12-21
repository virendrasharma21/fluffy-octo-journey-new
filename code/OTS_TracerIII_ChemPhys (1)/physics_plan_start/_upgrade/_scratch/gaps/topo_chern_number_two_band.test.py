# Qi-Wu-Zhang / regularized-Dirac two-band Chern insulator.
# Trivial phases |m|>2 -> C=0.
assert topo_chern_number_two_band(+3.0) == 0
assert topo_chern_number_two_band(-3.0) == 0

# Topological phases |m|<2 -> |C|=1, with opposite signs on the two sides of m=0.
c_neg = topo_chern_number_two_band(-1.0)
c_pos = topo_chern_number_two_band(+1.0)
assert abs(c_neg) == 1, c_neg
assert abs(c_pos) == 1, c_pos
assert c_neg == -c_pos, (c_neg, c_pos)   # band inversion at opposite Dirac points

# Right at/near the trivial boundary it is 0 again.
assert topo_chern_number_two_band(+2.5) == 0

print('Chern: m=-1 ->%d ; m=+1 ->%d ; m=+3 ->%d ; m=-3 ->%d' %
      (c_neg, c_pos, topo_chern_number_two_band(3.0), topo_chern_number_two_band(-3.0)))
