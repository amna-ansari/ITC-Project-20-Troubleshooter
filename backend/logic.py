"""Boolean decisions used by the application (Section 4.4 of the requirements).

Python's `and`, `or`, `not` are the software versions of AND, OR and NOT gates.
"""
from itertools import product


def can_login(user_exists, password_correct, account_active):
    """Decision 1:  Y = A AND B AND C   (access granted only if all are true)."""
    return bool(user_exists and password_correct and account_active)


def should_escalate(high_severity, data_at_risk, resolved):
    """Decision 2:  Y = (A OR B) AND (NOT C)
    A = severity is High, B = user's data is at risk, C = ticket already resolved.
    A ticket is escalated to a human technician if it is serious OR data is
    at risk, AND it is not yet resolved."""
    return bool((high_severity or data_at_risk) and not resolved)


def print_truth_tables():
    print("Decision 1: Y = A AND B AND C")
    print("A B C | Y")
    for a, b, c in product((0, 1), repeat=3):
        print(f"{a} {b} {c} | {int(can_login(a, b, c))}")
    print("\nDecision 2: Y = (A OR B) AND (NOT C)")
    print("A B C | Y")
    for a, b, c in product((0, 1), repeat=3):
        print(f"{a} {b} {c} | {int(should_escalate(a, b, c))}")


if __name__ == "__main__":
    print_truth_tables()
