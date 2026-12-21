import numpy as np
Rc, Rp = 1e-6, 5e-8
Reff = Rc + Rp


def Vclosed(h):
    return np.pi * Reff**2 * (1 - h / (2 * Reff))**2 * (1 + 2 * h / (3 * Reff))


contact = np.pi * Reff**2 * (2 * Rp / 3)
print("closed h=0      :", Vclosed(0.0))
print("contact value   :", contact)
print("ratio c0/contact:", Vclosed(0.0) / contact)
print("closed h=2Rp    :", Vclosed(2 * Rp))
print("closed h=Reff*2 :", Vclosed(2 * Reff))

# The docstring closed form is the sphere-PLATE AO overlap volume valid for 0<h<2Rp.
# Its leading small-Rp behaviour: contact uses (2Rp/3) factor. Let's see whether the
# closed form, when truncated to O(Rp) (Rp<<Reff), reduces to contact.
# Vclosed(0) = pi*Reff^2. contact = pi*Reff^2*(2Rp/3). They differ by factor 3/(2Rp).
# => The docstring bracketed expression is NOT the volume; it's missing an overall
#    length scale. The TRUE AO sphere-plate overlap volume is a spherical cap.
# Spherical cap of the Reff-ball below plane z=Rp, ball center at z=Rc+h:
def Vcap(h):
    a = 2 * Rp - h          # cap height
    if a <= 0:
        return 0.0
    return np.pi * a**2 * (Reff - a / 3.0)


print("\nCap geometry (a=2Rp-h):")
print("Vcap h=0   :", Vcap(0.0), " ratio/contact:", Vcap(0.0) / contact)
print("Vcap h=2Rp :", Vcap(2 * Rp))

# Thin-shell (Derjaguin) overlap volume often quoted: V = pi*Reff*(R_p-h/2)^2*(...)
# Try V = (pi/3)*(2Rp-h)^2*(3Reff-(2Rp-h)) -- standard spherical cap formula variant
def Vcap2(h):
    a = 2 * Rp - h
    if a <= 0:
        return 0.0
    return (np.pi / 3.0) * a**2 * (3 * Reff - a)


print("\nVcap2 h=0  :", Vcap2(0.0), " ratio/contact:", Vcap2(0.0) / contact)
