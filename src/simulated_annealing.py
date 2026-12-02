"""Simulated annealing with a geometric schedule and best-found return."""

from math import ceil, exp, log

from .search import BUDGET, NO_NEIGHBORS, SearchState, move_tolerance
from .tsp import MOVE_TOL

COOLED = "Minimum temperature reached"


def cooling_for_budget(temperature: float, minimum_temperature: float, budget: int) -> float:
    """Geometric factor that cools from T0 to Tmin over exactly `budget` evaluations."""
    if budget < 1 or not 0 < minimum_temperature < temperature:
        raise ValueError("Use a positive budget and 0 < Tmin < T0.")
    return (minimum_temperature / temperature) ** (1 / budget)


def evaluations_until_cool(temperature: float, minimum_temperature: float, cooling: float) -> int:
    """Evaluations annealing performs before T drops to Tmin, ignoring the budget."""
    if minimum_temperature >= temperature:
        return 0
    return ceil(log(minimum_temperature / temperature) / log(cooling))


def acceptance_probability(delta: float, temperature: float, tolerance: float = MOVE_TOL) -> float:
    """Shorter and numerically equal-cost moves are always accepted."""
    if temperature <= 0:
        raise ValueError("Temperature must be positive.")
    return 1.0 if delta <= tolerance else exp(-delta / temperature)


def anneal(state: SearchState) -> str:
    if not state.moves:
        return NO_NEIGHBORS
    matrix, depot, evaluate = state.matrix, state.depot, state.evaluate
    settings = state.settings
    temperature = settings.temperature
    while state.evaluations < settings.budget and temperature > settings.minimum_temperature:
        move = state.rng.choice(state.moves)
        delta = evaluate(matrix, depot, state.current, move)
        tolerance = move_tolerance(state.distance)
        probability = acceptance_probability(delta, temperature, tolerance)
        draw = state.rng.random() if delta > tolerance else None
        state.evaluations += 1
        state.iteration += 1
        before = None
        if draw is None or draw < probability:
            before = state.accept(move)
            if delta > tolerance:
                state.worse += 1
                event, reason = "Accepted longer", "The random draw was below the acceptance probability."
            elif delta < -tolerance:
                event, reason = "Accepted shorter", "Shorter routes are always accepted."
            else:
                event, reason = "Accepted equal", "Equal-cost moves are always accepted."
        else:
            event, reason = "Rejected", "The random draw was at or above the acceptance probability."
        if state.sampled():
            state.record(
                event, reason, move=move, delta=delta, temperature=temperature,
                probability=probability, draw=draw, before=before,
            )
        temperature *= settings.cooling
    return BUDGET if state.evaluations == settings.budget else COOLED
