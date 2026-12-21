"""alibaba_physics — convert Tracer RLVR physics cases into Alibaba-format single-question
Q&A items and run the model-stumping examination via OpenRouter.

Public surface (import-stable):

    from alibaba_physics import (
        AlibabaQA, SubQuestion, TrialResult, ModelExam, QuestionExam,
        decompose, author_question, examine_question, run_case,
        is_correct, percent_error, classify_gt, case_success,
        extract_final_answer, validate_latex, validate_alibaba,
        get_client, OpenRouterClient, MockClient, load_config,
    )

The deterministic grading core (``grading``), answer extractor (``extract``),
RLVR->subquestion decomposer (``decompose``), and the model-stumping examiner
(``examine``) are deliberately kept as independent, import-testable modules.
"""

from __future__ import annotations

__version__ = "0.1.0"

from .schema import (
    AlibabaQA,
    SubQuestion,
    TrialResult,
    ModelExam,
    QuestionExam,
)
from .grading import (
    percent_error,
    classify_gt,
    is_correct,
    is_stumped_trial,
    accuracy,
    qwen_stumped_gate,
    case_success,
)
from .extract import Extracted, extract_final_answer
from .latex_rules import Violation, validate_latex, validate_alibaba
from .decompose import decompose
from .author import author_question
from .examine import examine_question
from .openrouter import OpenRouterClient, MockClient, get_client
from .config import AppConfig, load_config
from .pipeline import run_case
from .orchestrator import run_orchestration, split_case

__all__ = [
    "__version__",
    # schema
    "AlibabaQA",
    "SubQuestion",
    "TrialResult",
    "ModelExam",
    "QuestionExam",
    # grading
    "percent_error",
    "classify_gt",
    "is_correct",
    "is_stumped_trial",
    "accuracy",
    "qwen_stumped_gate",
    "case_success",
    # extract
    "Extracted",
    "extract_final_answer",
    # latex rules
    "Violation",
    "validate_latex",
    "validate_alibaba",
    # decompose / author / examine
    "decompose",
    "author_question",
    "examine_question",
    # clients / config / pipeline
    "OpenRouterClient",
    "MockClient",
    "get_client",
    "AppConfig",
    "load_config",
    "run_case",
    # orchestrator (case splitting)
    "split_case",
    "run_orchestration",
]
