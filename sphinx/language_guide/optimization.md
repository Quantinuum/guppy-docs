---
file_format: mystnb
kernelspec:
  name: python3
---

# Optimization of Guppy programs

```{note}
Introduced in ``v1.0.1``.

Some optimizations shown below make explicit use of the [tket package](https://pypi.org/project/tket/) which can be found on github [here](https://github.com/quantinuum/tket2). This dependency is included when installing the guppylang package.
```

Reducing the number of quantum gates in a program can be an effective way to improve the performance of quantum programs on hardware. Physical gates are noisy and imperfect, so removing redundant gates reduces opportunities for errors to accumulate during the computation.

Guppy provides an interface to call various optimization passes on Guppy programs (see [guppylang.optimizer](../api/optimizer.md)). Some default optimizations done by calling `.compile()`. By using the {py:meth}`~guppyft.optimizer.OptimizerInstance.with_optimization` we can use any compiler pass that implements the [ComposablePass](https://quantinuum.github.io/hugr/generated/hugr.passes.composable.ComposablePass.html#hugr.passes.composable.ComposablePass) protocol. 

An example of a pass bespoke to the new compiler is [PauliGraphResynthesis], which includes $T$ count optimisation methods. In addition, it is also possible to use [optimization passes from pytket][pytket.passes] via [PytketHugrPass]. These optimizations are all performed by the [TKET](https://github.com/Quantinuum/tket2) compiler which ships as the `tket` Python package.


```{warning}
Guppy’s support for function calls, arrays, conditional branches, and loops allows writing programs of far greater complexity than static quantum circuits.
 These constructs can also make it harder for the compiler to analyze and reduce the cost of the quantum program. Optimization passes tend to be most effective on long sequences of quantum operations without intervening control flow. Loops in [comptime functions](comptime.md#comptime-functions) are unrolled at compile time, which can expose longer sequences of gates for the optimizer to work with.
```


## Default optimization

From guppylang 1.0.1 onwards, some light optimization is applied to quantum programs by default. This includes purely classical optimizations that simplify the structure of the compiled program. These passes are collected together in the [Normalize] pass and include dead function elimination, constant folding and resolution of control and dagger modifiers. The purpose of this pass is to clean up the compiled program.

In addition to the [Normalize] pass, a redundancy removal pass is applied ([RemoveRedundancies] from pytket). This pass cancels adjacent self-inverse gates (e.g. two sequential Hadamard gates) as well as removing diagonal gates prior to Z-basis measurements. This pass will preserve the gateset of the input program.

Both the [Normalize] and [RemoveRedundancies] passes are applied by default upon calling `.compile()` on a Guppy program as part of OptimizationLevel.Default.

The [RemoveRedundancies] pass can be disabled by specifying `OptimizationLevel.Classical` which just includes the classical [Normalize] pass or `OptimizationLevel.Minimal` which does only the minimal lowering to obtain an executable program.

```{code-cell} ipython3
from guppylang import OptimizationLevel, guppy
from guppylang.std.builtins import output
from guppylang.std.quantum import h, measure, qubit

@guppy
def main() -> None:
    q = qubit()
    h(q)
    h(q)
    if measure(q):
        output("result", 2 + 2)
    else:
        output("result", 3 + 3)

# Classical optimization will keep the self-inverse Hadamard gates.
package = main.with_opt_level(OptimizationLevel.Classical).compile();
```

Note that if we had used the following:

```{code-cell} ipython3
package = main.compile()
```

The adjacent Hadamard gates would be cancelled by the [RemoveRedundancies] pass as part of `OptimizationLevel.Default`.

## Pauli graph resynthesis

The TKET compiler provides an optimization pass called [PauliGraphResynthesis] which performs a global resynthesis of the input program as a Pauli graph {footcite:p}`cowtan2020genericcompilationstrategyunitary`. The compiler then performs phase folding (combining Pauli rotations that are in the same basis). A greedy optimization heuristic adapted from Paykin et al. {footcite:p}`paykin2023pcoastpaulibasedquantumcircuit` performs a resynthesis of flat regions in the input program from a Pauli graph to reduce the number of two-qubit entangling gates.


```{code-cell} ipython3
from guppylang import guppy
from guppylang.std.array import array
from guppylang.optimizer import OptimizationLevel
from guppylang.std.quantum import cz, toffoli


from tket.passes import PauliGraphResynthesis

resynthesis_pass = PauliGraphResynthesis()


@guppy.comptime
def oracle(q: array[qubit, 4]) -> None:
    toffoli(q[0], q[2], q[1])
    cz(q[1], q[3])
    toffoli(q[0], q[2], q[1])
    h(q[2])
    toffoli(q[0], q[1], q[2])
    h(q[2])


# Optimize the oracle function to reduce the number of entangling gates.
oracle.with_opt_level(OptimizationLevel.Default).with_optimization(
    resynthesis_pass
).compile_function();
```


 ## T gate optimization

So far we have considered only optimizations designed to simplify the physical program. However, in the literature there are also different techniques for optimizing programs at the _logical_ level. Logical level optimizations typically try and reduce the "expensive" gate for implementing a given logical program. This gate is very often the non-Clifford $T$ gate, which cannot be applied transversally in most commonly used quantum error correction codes. Implementing logical $T$ gates often requires costly magic state preparation and injection subroutines. Optimizing the number of $T$ gates can therefore reduce the number of qubits required for the program and reduce the time to solution. 

The method of $T$ gate optimization provided by TKET is based on the TODD (Third Order Duplicate and Destroy) algorithm introduced in {footcite:p}`heyfron2018efficientquantumcompilerreduces`. This algorithm first isolates all non-Clifford gates into a single region replacing Hadamard gates with measurement gadgets by using ancillas before optimizing the non-Clifford region.

The [PauliGraphResynthesis] pass can be configured for $T$ gate optimization by setting `t_optimization=True`.


```{code-cell} ipython3
from guppylang import guppy
from guppylang.std.quantum import h, cx, t, discard, measure

from tket.passes import PauliGraphResynthesis

t_opt_pass = PauliGraphResynthesis(t_optimization=True)

@guppy.comptime
def t_program(q0: qubit, q1: qubit) -> None:
    for _ in range(4):
        cx(q0, q1)
        h(q0)
        t(q0)


t_program.with_opt_level(OptimizationLevel.Default).with_optimization(
    t_opt_pass
).compile_function();
```

Note that in this pass, each Hadamard gate gets replaced by an ancilla qubit and measurement gadget. In a context where qubit count is limited, we may wish to bound the number of ancilla qubits used for gadgetization.


```{code-cell} ipython3
t_opt_pass_with_budget = PauliGraphResynthesis(t_optimization=True, ancilla_budget=7)
```

This means the program will use fewer qubits at the cost of a less thorough optimization.


## Using optimizations from `pytket` 

Beyond the optimizations provided by [PauliGraphResynthesis], it is also possible to use the optimization passes provided by pytket on Guppy programs. This can be done by defining a [PytketHugrPass]. Such a pass can be defined from any member of [pytket.passes] provided it can be serialized.

Let's consider an example where we define a [PytketHugrPass] based on pytket's [KAKDecomposition], a pass which resynthesizes two-qubit subcircuits to reduce the number of gates.


```{code-cell} ipython3
from guppylang.std.quantum import measure
from pytket.passes import KAKDecomposition
from tket.passes import PytketHugrPass

kak_pass = PytketHugrPass(KAKDecomposition())


@guppy
def redundant_cx_gates(q0: qubit, q1: qubit, q2: qubit) -> None:
    cx(q0, q1)
    cx(q1, q0)
    cx(q0, q2)
    cx(q2, q1)
    cx(q1, q2)


@guppy
def main() -> None:
    q0, q1, q2 = qubit(), qubit(), qubit()
    h(q0)
    h(q1)
    h(q2)
    redundant_cx_gates(q0, q1, q2)
    measure(q0)
    measure(q1)
    measure(q2)


main.with_opt_level(OptimizationLevel.Default).with_optimization(kak_pass).compile();
```

 ~~~{footbibliography}
 ~~~


[PauliGraphResynthesis]: https://quantinuum.github.io/tket2/generated/tket.passes.PauliGraphResynthesis.html#tket.passes.PauliGraphResynthesis

[PytketHugrPass]: https://quantinuum.github.io/tket2/generated/tket.passes.PytketHugrPass.html

[Normalize]: https://quantinuum.github.io/tket2/generated/tket.passes.Normalize.html

[pytket.passes]: https://docs.quantinuum.com/tket/api-docs/passes.html

[RemoveRedundancies]: https://docs.quantinuum.com/tket/api-docs/passes.html#pytket.passes.RemoveRedundancies 

[KAKDecomposition]: https://docs.quantinuum.com/tket/api-docs/passes.html#pytket.passes.KAKDecomposition