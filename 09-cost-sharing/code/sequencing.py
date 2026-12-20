"""
Shapley value of sequencing (queue) games  -  Curiel, Pederzoli, Tijs (1989).

n people stand in a queue in the fixed order 0, 1, ..., n-1.
Person i has a job of length t[i] and pays alpha[i] per minute until the job ends.
A coalition may reorder itself, but two people may swap only if everyone
standing between them is also in the coalition.

Efficient formula (O(n^2)):
    g[j][i] = max(alpha[i]*t[j] - alpha[j]*t[i], 0)          for j < i
    phi[k]  = sum over j <= k <= i, j < i of  g[j][i] / (i - j + 1)

The brute-force version (O(n! * n)) is included to check the formula.
"""
from fractions import Fraction
from itertools import permutations
import random


def gain(t, alpha, j, i):
    """Saving when j (earlier in the queue) and i (later) swap places."""
    return max(alpha[i] * t[j] - alpha[j] * t[i], 0)


def shapley_fast(t, alpha):
    n = len(t)
    phi = [Fraction(0)] * n
    for j in range(n):
        for i in range(j + 1, n):
            g = gain(t, alpha, j, i)
            if g:
                share = Fraction(g, i - j + 1)   # split equally over the interval [j, i]
                for k in range(j, i + 1):
                    phi[k] += share
    return phi


# ---------- brute force, straight from the definition ----------

def queue_cost(order, t, alpha):
    total, clock = 0, 0
    for p in order:
        clock += t[p]
        total += alpha[p] * clock
    return total


def worth(S, t, alpha):
    """Saving of coalition S = sum of optimal savings of its contiguous blocks."""
    S = sorted(S)
    blocks, cur = [], []
    for p in S:
        if cur and p != cur[-1] + 1:
            blocks.append(cur)
            cur = []
        cur.append(p)
    if cur:
        blocks.append(cur)
    saving = 0
    for b in blocks:
        best = min(queue_cost(perm, t, alpha) for perm in permutations(b))
        saving += queue_cost(b, t, alpha) - best
    return saving


def shapley_brute(t, alpha):
    n = len(t)
    phi = [Fraction(0)] * n
    orders = list(permutations(range(n)))
    for order in orders:
        S = set()
        for p in order:
            phi[p] += worth(S | {p}, t, alpha) - worth(S, t, alpha)
            S.add(p)
    return [x / len(orders) for x in phi]


if __name__ == "__main__":
    # The example from the slides: t = (3, 2, 1), alpha = (1, 1, 1)
    t, alpha = [3, 2, 1], [1, 1, 1]
    print("slides example:", [str(x) for x in shapley_fast(t, alpha)])   # 7/6, 5/3, 7/6

    random.seed(1)
    for _ in range(50):
        n = random.randint(2, 6)
        t = [random.randint(1, 9) for _ in range(n)]
        alpha = [random.randint(1, 9) for _ in range(n)]
        assert shapley_fast(t, alpha) == shapley_brute(t, alpha), (t, alpha)
    print("formula matches brute force on 50 random queues")
