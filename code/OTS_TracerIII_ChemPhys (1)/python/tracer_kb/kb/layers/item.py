"""DomainKBItem: versioned wrapper with acquisition metadata and validation.

Exactly one content field per ``item_type``; acquisition tiers 0-3;
validation results attached post-construction.
"""

from __future__ import annotations

import time
from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from .blocks import BuildingBlock
from .equations import Equation
from .procedures import Procedure
from .terms import FinancialType

__all__ = ["AcquisitionMetadata", "DomainKBItem", "ValidationResult"]


class AcquisitionMetadata(BaseModel):
    model_config = ConfigDict(frozen=True)

    tier: Literal[0, 1, 2, 3]
    source: str
    method: str
    timestamp: str = Field(default_factory=lambda: time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))


class ValidationResult(BaseModel):
    model_config = ConfigDict(frozen=True)

    valid: bool
    errors: tuple[str, ...] = ()
    validated_at: str = Field(default_factory=lambda: time.strftime("%Y%m%dT%H%M%SZ", time.gmtime()))


class DomainKBItem(BaseModel):
    """Versioned wrapper around a single KB artifact."""

    model_config = ConfigDict(frozen=True)

    item_id: str
    item_type: Literal["term", "block", "equation", "procedure"]
    version: int = 1

    term: FinancialType | None = None
    block: BuildingBlock | None = None
    equation: Equation | None = None
    procedure: Procedure | None = None

    acquisition: AcquisitionMetadata | None = None
    validation: ValidationResult | None = None
