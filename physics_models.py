"""Small models for docs/PHYSICS.md. Finite and exact except where a seed is given.

Each one shows that a step from information to physics needs a stated assumption, by giving
a case in which the assumption fails. Nothing here is data about a person.
"""
import random
from collections import Counter
from math import exp, log, sqrt

K_B = 1.380649e-23  # J/K, exact by definition of the SI


# --- units -----------------------------------------------------------------
def erase_bound(entropy_nats, kelvin):
    """Least mean heat (J) to reset a memory holding `entropy_nats`, equal-entropy states."""
    return K_B * kelvin * entropy_nats


def feedback_bound(mutual_nats, kelvin, delta_f=0.0):
    """Most mean work (J) with feedback: one bath, equilibrium at start and end."""
    return K_B * kelvin * mutual_nats - delta_f


# --- information -----------------------------------------------------------
def entropy(p):
    return -sum(x * log(x) for x in p.values() if x > 0)


def marginal(joint, positions):
    out = Counter()
    for key, p in joint.items():
        out[tuple(key[i] for i in positions)] += p
    return out


def mutual(joint, a, b):
    """I(A;B) in nats; `a` and `b` are positions in the keys of `joint`."""
    return entropy(marginal(joint, a)) + entropy(marginal(joint, b)) - entropy(marginal(joint, a + b))


def flip(bit, chance):
    return {bit: 1 - chance, 1 - bit: chance}


def chain(body_noise, sensor_noise):
    """Stimulus -> body -> reading. The sensor sees the body only."""
    return {(s, y, z): 0.5 * py * pz for s in (0, 1) for y, py in flip(s, body_noise).items()
            for z, pz in flip(y, sensor_noise).items()}


def leak():
    """The stimulus reaches the sensor directly, for example as an electrical artefact.
    The body does not react at all."""
    return {(s, y, s): 0.25 for s in (0, 1) for y in (0, 1)}


def plug_in_bias(samples, levels, seed):
    """Estimated information between two variables that are independent by construction."""
    rng = random.Random(seed)
    n = Counter((rng.randrange(levels), rng.randrange(levels)) for _ in range(samples))
    return mutual({k: v / samples for k, v in n.items()}, (0,), (1,))


def shared_drift():
    """Two readings follow one drifting amplifier, and neither follows the body.
    Keys: body, reading 1, reading 2."""
    return {(y, d, d): 0.25 for y in (0, 1) for d in (0, 1)}


# --- metrics ---------------------------------------------------------------
def fisher(p):
    """Fisher information of a two-state system in its natural parameter: the variance."""
    return p * (1 - p)


def friction(p, relaxation_s, kelvin):
    """Friction in linear response, one control parameter lambda = theta * kT (units J)
    and one relaxation time. Units: s/J, so friction * (dlambda/dt)^2 is a power in W."""
    return relaxation_s * fisher(p) / (K_B * kelvin)


def excess_work(path, duration_s, relaxation_s, kelvin):
    """Mean excess work (J) of a slow path of natural parameters, driven at constant speed."""
    dt = duration_s / (len(path) - 1)
    total = 0.0
    for a, b in zip(path, path[1:]):
        p = 1 / (1 + exp(-(a + b) / 2))
        rate = (b - a) * K_B * kelvin / dt
        total += friction(p, relaxation_s, kelvin) * rate ** 2 * dt
    return total


def fisher_length(path):
    total = 0.0
    for a, b in zip(path, path[1:]):
        p = 1 / (1 + exp(-(a + b) / 2))
        total += sqrt(fisher(p)) * abs(b - a)
    return total
