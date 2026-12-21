import sys
from tracer_kb.kb.layers.terms import TermRegistry
from tracer_kb.kb.layers.equations import EquationDefinition
from tracer_kb.validation.bounds_resolver import BoundsResolver
from tracer_kb.pipeline.builder import ConstraintGraphBuilder

builder = ConstraintGraphBuilder()
builder.register_term("principal", {"bounds": [0, 1000]})
builder.register_term("rate", {"bounds": [0, 0.1]})
builder.register_term("interest", {"bounds": [0, 100]})

eq = EquationDefinition("eq_interest", "principal * rate", ["principal", "rate"], "interest")
builder.add_equation(eq)

resolver = BoundsResolver()
bounds = resolver.resolve_bounds(eq.formula_str, {"principal": (0, 1000), "rate": (0, 0.1)})
print("Calculated bounds:", bounds)

print("Builder representation:", builder.compile())
