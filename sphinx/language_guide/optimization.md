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

Optimizing the number of quantum gates is often an effective way to improve the performance of quantum programs on hardware. Physical gates are noisy and imperfect, so removing redundant gates reduces opportunities for errors to accululate during the computation.

The [guppylang 1.0.1](https://docs.quantinuum.com/guppy/release_notes.html#a-new-optimisation-interface) release introduced an interface to call various optimizations on their Guppy programs. These include physical program optimization with PauliGraphResynthesis and T gate optimization. In addition, it is also possible to use [optimization passes from pytket][pytket.passes] via [PytketHugrPass]. These optimizations are all performed by the [TKET](https://github.com/Quantinuum/tket2) compiler which ships as the `tket` Python package.

When compared with static quantum circuits, optimizing Guppy programs presents some additional challenges. Guppy programs can contain function calls, branching, loops and other control flow which complicates the analysis required to optimize the program. 


## Default optimization

From guppylang 1.0.1 onwards, some light optimization is applied to quantum programs by default. This includes purely classical optimizations that simplify the structure of the compiled program. These passes are collected together in the [Normalize] pass and include dead function elimination, constant folding and resolution of control and dagger modifiers. The purpose of this pass is to clean up the compiled program and 

In addition to the [Normalize] pass. A redundancy removal pass is applied ([RemoveRedundancies] from pytket). This pass cancels adjacent self inverse gates (e.g. two sequnetial Hadamard gates) as well as removing diagonal gates prior to Z-basis measurements. This pass will preserve the gateset of the input program.

Both the Normalize [Normalize] and [RemoveRedundancies] pass are applied by default upon calling `.compile()` on a Guppy program as part of `OptimizationLevel.Default`.


## Pauli graph resynthesis

The TKET compiler provides an optimization pass called [PauliGraphResynthesis] which performs a global resynthesis of the input program as a Pauli graph.

 The compiler then performs Phase folding (Combines Pauli rotations that are in the same basis) and uses a greedy heuristic to optimize the Pauli graph in such a way as to reduce the number of two qubit entangling gates.


 ## T gate optimization

So far we have considered only optimizations designed to simplify the physical program. However, in the literature there are also different techniques for optimizing programs at the _logical_ level. Logical level optimizations typically try and reduce the "expensive" gate for implementing a given logical program. This gate is very often the non-Clifford $T$ gate which cannot be applied transversally in most commonly used quantum error correction codes. Implementing logical $T$ gates often requires costly magic state preparation and injection subroutines. Optimizing the number of $T$ gates can therefore reduce the number of qubits required for the program and reduce the time to solution. 

The method of $T$ gate optimization provided by TKET is based on the TODD (Third Order Duplicate and Destroy) algorithm introduced in {footcite:p}`heyfron2018efficientquantumcompilerreduces`. This algorithm first isolates all non-Clifford gates into a single region by replacing Hadamards with measurement gadgets by using ancillas and 

The [PauliGraphResynthesis] pass can be configured for $T$ gate optimization as follows


```{code-cell} ipython3
from guppylang import guppy
from guppylang.optimizer import OptimizationLevel

from tket.passes import PauliGraphResynthesis

t_opt_pass = PauliGraphResynthesis(t_optimization=True)

@guppy
def main() -> None:
    ...


main.with_opt_level(OptimizationLevel.Default).with_optimization(t_opt_pass).compile()
```



## Using optimizations from `pytket` 

Beyond the optimizations provided by [PauliGraphResynthesis], it is also possible to use the optimization passes provided by pytket on Guppy programs. This can be done by defining a [PytketHugrPass]. Such a pass can be defined from any member of [pytket.passes] provided it can be serialized.


Let's consider an example 




[PauliGraphResynthesis]: https://quantinuum.github.io/tket2/generated/tket.passes.PauliGraphResynthesis.html#tket.passes.PauliGraphResynthesis

[PytketHugrPass]: https://quantinuum.github.io/tket2/generated/tket.passes.PytketHugrPass.html

[Normalize]: https://quantinuum.github.io/tket2/generated/tket.passes.Normalize.html

[pytket.passes]: https://docs.quantinuum.com/tket/api-docs/passes.html

[RemoveRedundancies]: https://docs.quantinuum.com/tket/api-docs/passes.html#pytket.passes.RemoveRedundancies 