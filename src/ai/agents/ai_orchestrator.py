"""
AI Orchestrator with automatic blueprint validation,
analytical coverage evaluation and AI correction.
"""

from __future__ import annotations

from src.ai.agents.dashboard_planning_agent import (
    DashboardPlanningAgent,
)

from src.dashboard.dashboard_blueprint import (
    DashboardBlueprint,
)

from src.dashboard.blueprint_validator import (
    validate_blueprint,
    recover_valid_blueprint,
)

from src.dashboard.coverage_validator import (
    validate_analytical_coverage,
)


class AIOrchestrator:

    def __init__(self) -> None:

        self.dashboard_planner = DashboardPlanningAgent()

        self.max_attempts = 3

    def run(
        self,
        dataset_profile: dict,
    ) -> DashboardBlueprint:

        if not dataset_profile:

            raise ValueError(
                "Dataset profile cannot be empty."
            )

        feedback = []

        last_blueprint = None

        best_blueprint = None

        best_score = float("inf")

        for attempt in range(
            1, self.max_attempts + 1
        ):

            print(
                f"\n[AI] Dashboard planning attempt "
                f"{attempt}/{self.max_attempts}"
            )

            planning_context = {
                **dataset_profile,
                "_validation_feedback": feedback,
            }

            # Generate AI blueprint

            try:

                blueprint = self.dashboard_planner.analyse(
                    planning_context,
                )

            except ValueError as error:

                feedback = [
                    f"Structured output error: {error}"
                ]

                print(feedback[0])

                continue

            last_blueprint = blueprint

            # Technical validation

            errors = validate_blueprint(
                blueprint=blueprint,
                dataset_profile=dataset_profile,
            )

            # Analytical coverage validation

            coverage_feedback = validate_analytical_coverage(
                blueprint=blueprint,
                dataset_profile=dataset_profile,
            )

            if not errors:

                print(
                    "[AI] Technical validation: PASSED"
                )

                score = len(coverage_feedback)

                # Preserve the best technically valid blueprint

                if score < best_score:

                    best_score = score

                    best_blueprint = blueprint

                if not coverage_feedback:

                    print(
                        "[AI] Analytical coverage: PASSED"
                    )

                    print(
                        f"[AI] Domain: {blueprint.domain}"
                    )

                    print(
                        f"[AI] KPIs: "
                        f"{len(blueprint.kpi_cards)}"
                    )

                    print(
                        f"[AI] Charts: "
                        f"{len(blueprint.charts)}"
                    )

                    return blueprint

            else:

                print(
                    "[AI] Technical validation: FAILED"
                )

                for error in errors:

                    print(f" - {error}")

            if coverage_feedback:

                print(
                    "[AI] Analytical coverage: "
                    "IMPROVEMENT REQUIRED"
                )

                for message in coverage_feedback:

                    print(f" - {message}")

            # Request AI correction

            feedback = [
                "Correct or remove invalid analytical instructions.",
                "Improve analytical coverage using available columns.",
                "Do not repeat previously rejected instructions.",
                "Preserve meaningful and technically valid analyses.",
                "Never invent columns or unsupported calculations.",
                *errors,
                *coverage_feedback,
            ]

            if attempt < self.max_attempts:

                print(
                    "[AI] Requesting automatic correction..."
                )

        # Attempt recovery

        if last_blueprint is not None:

            print(
                "[AI] Attempting blueprint recovery..."
            )

            recovered = recover_valid_blueprint(
                blueprint=last_blueprint,
                dataset_profile=dataset_profile,
            )

            recovery_errors = validate_blueprint(
                recovered,
                dataset_profile,
            )

            if not recovery_errors:

                recovery_feedback = (
                    validate_analytical_coverage(
                        recovered,
                        dataset_profile,
                    )
                )

                recovery_score = len(recovery_feedback)

                if recovery_score < best_score:

                    best_blueprint = recovered

                    best_score = recovery_score

        # Return the best technically valid dashboard

        if best_blueprint is not None:

            print(
                "[AI] Returning best valid dashboard."
            )

            print(
                f"[AI] Remaining coverage suggestions: "
                f"{best_score}"
            )

            print(
                f"[AI] Retained KPIs: "
                f"{len(best_blueprint.kpi_cards)}"
            )

            print(
                f"[AI] Retained charts: "
                f"{len(best_blueprint.charts)}"
            )

            return best_blueprint

        raise ValueError(
            "AI could not generate a valid dashboard "
            f"after {self.max_attempts} attempts.\n"
            + "\n".join(feedback)
        )
