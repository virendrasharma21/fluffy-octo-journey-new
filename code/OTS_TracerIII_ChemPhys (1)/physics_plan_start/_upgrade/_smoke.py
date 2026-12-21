"""Smoke-test the integrator: build a tiny spec (one calculus-first addition that
numerically integrates a Gaussian via scipy.quad) and run apply_upgrades in DRY RUN."""
import importlib.util, json, os
ROOT = r"C:\Users\ISR831\Documents\git\tracer-iii"
UP = os.path.join(ROOT, "physics_plan_start", "_upgrade")

source = '''def smoke_gaussian_integral(a):
    """
    domain: ['Other Physics']
    subdomain: ['Smoke Test']
    function: "Numerically integrates exp(-a*x^2) over the real line via scipy.quad; equals sqrt(pi/a)."
    y_as_x: []
    :param a: "Positive coefficient a in exp(-a*x^2)"
    :return: "Value of the integral, sqrt(pi/a)"
    """
    val, _err = integrate.quad(lambda x: np.exp(-a * x**2), -np.inf, np.inf)
    return val
    # check: a=1 -> sqrt(pi)=1.7724539; a=4 -> sqrt(pi)/2=0.8862269
'''

spec = {
    "upgrades": [],
    "additions": [{
        "name": "smoke_gaussian_integral",
        "source": source,
        "test": ("assert abs(m.smoke_gaussian_integral(1.0) - np.sqrt(np.pi)) < 1e-6\n"
                 "assert abs(m.smoke_gaussian_integral(4.0) - np.sqrt(np.pi) / 2) < 1e-6"),
    }],
}

path = os.path.join(UP, "_smoke_spec.json")
json.dump(spec, open(path, "w", encoding="utf-8"), indent=1)

s = importlib.util.spec_from_file_location("au", os.path.join(UP, "apply_upgrades.py"))
au = importlib.util.module_from_spec(s)
s.loader.exec_module(au)
au.main(path, apply=False)