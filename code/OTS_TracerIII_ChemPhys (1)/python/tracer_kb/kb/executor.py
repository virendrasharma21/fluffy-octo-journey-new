"""ProcedureExecutor: GTEngine implementation with block-level dispatch.

Falls back to DKGExecutor for standard algebraic equations while
supporting richer execution strategies from the procedure layer.
"""

from __future__ import annotations

from typing import Any, Callable

from tracer_kb.rlvr._safety import build_sandbox_namespace, rewrite_ellipsis_signature
from tracer_kb.rlvr.executor import DKGExecutor

from .layers.blocks import BuildingBlock, ExecutionStrategy
from .populate import PopulatedKB

__all__ = ["ProcedureExecutor"]


class ProcedureExecutor:
    """GTEngine that dispatches by execution strategy.

    For ALGEBRAIC blocks, delegates to the standard DKGExecutor.
    For other strategies, uses strategy-specific execution paths.
    """

    def __init__(self, kb: PopulatedKB | None = None) -> None:
        self._kb = kb
        self._dkg_executor = DKGExecutor()
        self._block_cache: dict[str, Callable[..., Any]] = {}
        self._namespace = build_sandbox_namespace()

    def compile_equation(self, eq_data: dict[str, Any]) -> Callable[..., Any]:
        """Compile via the procedure layer when a block exists, else fall back to DKG."""
        eq_id = eq_data.get("node_id", "")
        block_id = f"blk:{eq_id.split(':')[-1]}"

        if self._kb and block_id in self._kb.blocks:
            block = self._kb.blocks[block_id]
            return self._compile_block(block)

        return self._dkg_executor.compile_equation(eq_data)

    def execute(self, fn: Callable[..., Any], inputs: dict[str, float]) -> float:
        return self._dkg_executor.execute(fn, inputs)

    def _compile_block(self, block: BuildingBlock) -> Callable[..., Any]:
        if block.block_id in self._block_cache:
            return self._block_cache[block.block_id]

        if block.strategy == ExecutionStrategy.ALGEBRAIC:
            fn = self._compile_algebraic(block)
        elif block.strategy == ExecutionStrategy.ROOT_FINDER:
            fn = self._compile_root_finder(block)
        elif block.strategy == ExecutionStrategy.STATIC_LOOKUP:
            fn = self._compile_static_lookup(block)
        elif block.strategy == ExecutionStrategy.DECISION_TREE:
            fn = self._compile_decision_tree(block)
        else:
            fn = self._compile_algebraic(block)

        self._block_cache[block.block_id] = fn
        return fn

    def _compile_algebraic(self, block: BuildingBlock) -> Callable[..., Any]:
        from .layers.blocks import AlgebraicPayload
        payload = block.payload
        if not isinstance(payload, AlgebraicPayload) or not payload.code:
            raise ValueError(f"block {block.block_id} has no algebraic code")

        code = payload.code
        param_keys = [inp.param_key for inp in block.inputs]

        if "..." in code:
            code = rewrite_ellipsis_signature(code, param_keys)

        ns = dict(self._namespace)
        exec(compile(code, f"<{block.block_id}>", "exec"), ns)

        func_name = block.name.lower().replace(" ", "_").replace("-", "_")
        fn = ns.get(func_name)
        if fn is None:
            for k, v in ns.items():
                if callable(v) and k not in self._namespace:
                    fn = v
                    break
        if fn is None:
            raise ValueError(f"block {block.block_id} code did not define a callable")

        return fn

    def _compile_root_finder(self, block: BuildingBlock) -> Callable[..., Any]:
        def root_finder_stub(**kwargs: float) -> float:
            raise NotImplementedError(f"ROOT_FINDER execution for {block.block_id}")
        return root_finder_stub

    def _compile_static_lookup(self, block: BuildingBlock) -> Callable[..., Any]:
        from .layers.blocks import StaticLookupPayload
        payload = block.payload
        if not isinstance(payload, StaticLookupPayload):
            raise ValueError(f"block {block.block_id} is not a static lookup")
        table = payload.table

        def lookup_fn(**kwargs: float) -> float:
            key = str(next(iter(kwargs.values()))) if kwargs else ""
            return table.get(key, 0.0)
        return lookup_fn

    def _compile_decision_tree(self, block: BuildingBlock) -> Callable[..., Any]:
        def decision_tree_stub(**kwargs: float) -> float:
            raise NotImplementedError(f"DECISION_TREE execution for {block.block_id}")
        return decision_tree_stub
