---
file_format: mystnb
kernelspec:
  name: python3
language_info:
  name: python
---

# Power
```{note}
Introduced in ``v1.3.0``.
```

Use `with power(n):` to repeat a group of operations `n` times. For example, you can apply the same sequence of gates several times without writing it out again. You can give the number of repetitions directly, as in `power(3)`, or use a Guppy expression of type `nat` whose value is computed when the program runs. When `n` is zero, the block is skipped. In mathematical terms, if the operations implement $U$, repeating them `n` times implements $U^n$.

```{code-cell} ipython3
from guppylang import guppy
from guppylang.std.builtins import nat, power
from guppylang.std.quantum import h, qubit, s

@guppy
def repeat_hs(q: qubit, n: nat) -> None:
    with power(n):
        h(q)
        s(q)

repeat_hs.check()
```

For `n = 2`, the gates run in the order $H, S, H, S$. Each repetition starts with the qubit in the state left by the previous one.

## Classical variables in a power block

As with [control](control.md#classical-assignments-in-control-blocks) and [dagger](dagger.md) blocks, classical variables defined inside a `power` block are local to that block.
Each repetition can read values from the enclosing scope and define its own local variables, but it cannot reassign variables from the enclosing scope.
Local variables are unavailable after the block, and their values do not carry over between repetitions.
For instance, Guppy rejects the following block because `quarters += 1` reassigns the enclosing variable `quarters`. Use a `for` loop when a classical value needs to carry over to the next iteration.

```{code-cell} ipython3
---
tags: [raises-exception]
---

@guppy
def increasing_rotation(q: qubit, quarters: int) -> None:
    with power(2):
        quarters += 1
        rz(q, angle(quarters / 4))
```

## Combining power with other modifiers

We can also combine `power` with other modifiers. Modifiers commute, and when `power` is combined with other modifiers, it repeats the modified version of the block.
For instance, consider the following program.

```{code-cell} ipython3
from guppylang.std.builtins import control, dagger

@guppy
def controlled_inverse_hs(c: qubit, q: qubit, n: nat) -> None:
    with control(c), power(n), dagger:
        h(q)
        s(q)

controlled_inverse_hs.check()
```

This program repeats the controlled inverse of `h` and `s` `n` times.

On its own, `power` allows classical control flow and calls to ordinary Guppy functions, but when you combine it with [control](control.md) or [dagger](dagger.md), the restrictions of those modifiers apply.


Powers can be nested. A `power(n)` block around a `power(m)` block repeats the inner body $n * m$ times. When different powers are applied in the same `with` statement, such as `with power(2), power(3)`, the exponents multiply.

```{warning}
Combining powers introduces a 64-bit multiplication, so their product can overflow even when each exponent is valid. For example, `2**32 * 2**32` wraps to zero, incorrectly skipping the body.
```
