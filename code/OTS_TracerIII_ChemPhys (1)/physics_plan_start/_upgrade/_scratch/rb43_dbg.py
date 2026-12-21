import importlib.util, numpy as np
P = r"C:\Users\ISR831\Documents\git\tracer-iii\data\File\physics_functions_01-06-2026.py"
s = importlib.util.spec_from_file_location("m", P)
m = importlib.util.module_from_spec(s)
s.loader.exec_module(m)
src = open(r"C:\Users\ISR831\Documents\git\tracer-iii\physics_plan_start\_upgrade\_scratch\rb43_src.py", encoding="utf-8").read()
exec(compile(src, "<new>", "exec"), m.__dict__)
f = m.debye_model_low_T_heat_capacity
big = f(1.0, 60.0, 1.0) / (9.0 * 1.0 * m.k_B * (1.0 / 60.0)**3)
print("limit integral x_D=60:", big, " target 4pi^4/15:", 4 * np.pi**4 / 15.0)
