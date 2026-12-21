"""Process-global cap on concurrent model (LLM) calls + a thin client wrapper.

A single :class:`threading.BoundedSemaphore` bounds how many model HTTP calls run
at once across ALL worker threads — the 48-way generation loop pool AND each
``examine`` question's inner trial pool AND the rephrase / ideal-strip ``_call_opus``
calls — independent of how many threads exist. With 48 outer workers each able to
fan out ~5 examine trials, the raw ceiling is ~240 simultaneous calls; this cap
keeps the real number at the configured value.

Default behaviour is UNCAPPED: until :func:`set_max_concurrent` is called the slot
is a no-op, so importing this module never changes behaviour for other callers or
tests. The driver calls ``set_max_concurrent(MAX_CONCURRENT_MODEL_CALLS)`` once at
startup.
"""
from __future__ import annotations

import threading
from contextlib import contextmanager
from typing import Any, Iterator

_LOCK = threading.Lock()
_SEM: threading.BoundedSemaphore | None = None


def set_max_concurrent(n: int | None) -> None:
    """Install (or clear) the global cap. ``n`` falsy/<=0 -> uncapped (no-op slot).

    Call once at startup before the worker pool is launched. Idempotent.
    """
    global _SEM
    with _LOCK:
        _SEM = threading.BoundedSemaphore(n) if (n and n > 0) else None


@contextmanager
def model_call_slot() -> Iterator[None]:
    """Hold one global model-call slot for the duration of the ``with`` block.

    A no-op when no cap is installed. Snapshotting ``_SEM`` makes the cap effectively
    set-once (a mid-run ``set_max_concurrent`` cannot strand an in-flight acquirer).
    """
    sem = _SEM
    if sem is None:
        yield
        return
    sem.acquire()
    try:
        yield
    finally:
        sem.release()


class CappedModelClient:
    """Wrap a completion client so every ``.complete()`` call takes a global slot.

    Delegates everything else (``.cfg``, any other attribute) to the wrapped client,
    so :mod:`alibaba_physics.examine` uses it unchanged.
    """

    def __init__(self, inner: Any) -> None:
        self._inner = inner

    @property
    def cfg(self) -> Any:
        return self._inner.cfg

    def complete(self, *args: Any, **kwargs: Any) -> Any:
        with model_call_slot():
            return self._inner.complete(*args, **kwargs)

    def __getattr__(self, name: str) -> Any:
        # Only reached for attributes not defined on this wrapper. Guard ``_inner`` so a
        # query before __init__ sets it (or after copy/pickle bypasses __init__) raises
        # AttributeError instead of recursing infinitely.
        if name == "_inner":
            raise AttributeError(name)
        return getattr(self._inner, name)
