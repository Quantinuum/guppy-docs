# Release notes

This page highlights changes in stable [guppylang](https://pypi.org/project/guppylang/) releases. It groups changes from pre-releases with the stable release that includes them. For the full release history, including pre-releases, see the [upstream guppylang changelog](https://github.com/Quantinuum/guppylang/blob/main/guppylang/CHANGELOG.md). The separate [guppylang-internals changelog](https://github.com/Quantinuum/guppylang/blob/main/guppylang-internals/CHANGELOG.md) covers compiler changes.

(guppy-release-1-3-0)=
## 1.3.0 — 7 December 2026

This release enables the `power` modifier, adds a `global_phase` function, and substantially expands the `array` standard library with construction, mutation, reduction, sorting, searching, and boolean-array utilities. It also fixes several compile-time safety gaps, including one that is a breaking change for existing code.

See the [full changelog for 1.3.0](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.3.0).

```{note}
Assigning a linear value to an array element via subscript (`a[0] = qubit()`) is now rejected at compile time instead of compiling and then panicking at runtime. This is a bug fix that causes `.compile()` to error where previously no error was given.

Use {py:meth}`array.put(elem, idx) <guppylang.std.builtins.array.put>` (or {py:meth}`try_put <guppylang.std.builtins.array.try_put>`) to reassign array elements that are not `Copy`/`Drop`.
```

### Language and libraries

- Enabled the {py:func}`~guppylang.std.builtins.power` modifier (`with power(n):`), removing its experimental status. Using `power` now imposes additional constraints on variable usage to ensure the modifier is implemented correctly; see the updated [power modifier documentation](language_guide/modifiers/power.md) for details.
- Added a `global_phase(angle)` function to {py:func}`~guppylang.std.global_phase.global_phase` that applies a global phase to a Guppy function. It has no observable effect on its own but becomes observable when the enclosing operation is controlled using the [control](language_guide/modifiers/control.md) modifier. A global phase can only be added inside a `control` block or in a function with quantum inputs or outputs.
- Extended `Callable` [protocol checking](language_guide/protocols.md) so types implementing `__call__` are now treated as satisfying `Callable`, fixing cases where this was previously accepted incorrectly or rejected.
- Added `random_advance(delta)` to the native Guppy RNG ({py:class}`guppylang.std.random.PCG32 <guppylang.std.random.PCG32>` and {py:class}`guppylang.std.qsystem.random.RNG <guppylang.std.qsystem.random.RNG>`), advancing the generator state by `delta` steps in `O(log delta)` time without generating intermediate values.
- Added optimization support to {py:class}`guppylang.library.GuppyLibrary` compilation: {py:meth}`~guppylang.std.library.GuppyLibrary.with_opt_level()` and {py:meth}`~guppylang.std.library.GuppyLibrary.with_minimal_opt()` configure the {doc}`default optimization pipeline <api/optimizer>`, and `.with_optimization()` allows chaining custom passes, matching the behaviour already available for functions.
- Improved diagnostics for recursive type definitions (structs, enums, and type aliases): errors now report the actual cycle in order (for example `Alias2 -> Alias3 -> Alias2` rather than including definitions that only lead into the cycle) and include definition-site notes for each cycle member, including across source files.
- Error messages for {py:class}`Copy <guppylang.std.lang.Copy>`/{py:class}`Drop <guppylang.std.lang.Drop>` bound failures on generic type parameters now name the specific parameter and the type it was instantiated to, for example noting that `T := qubit` could not be instantiated in `forall T. T -> T` since `qubit` is not implicitly copyable.

#### Array standard library

This release brings many new utility methods for working with the {py:class}`~guppylang.std.builtins.array` type. These include:


- Construction and reshaping: {py:meth}`~guppylang.std.builtins.array.concat`, {py:meth}`~guppylang.std.builtins.array.appended`, {py:meth}`~guppylang.std.builtins.array.split_at`, {py:meth}`~guppylang.std.builtins.array.subarray`, {py:meth}`~guppylang.std.builtins.array.zip`, {py:meth}`~guppylang.std.builtins.array.unzip`, {py:meth}`~guppylang.std.builtins.array.flatten`, and {py:meth}`~guppylang.std.builtins.array.chunks`.
- Mutation: {py:meth}`~guppylang.std.builtins.array.swap`, {py:meth}`~guppylang.std.builtins.array.fill`, {py:meth}`~guppylang.std.builtins.array.rotate_left_in_place`, and {py:meth}`~guppylang.std.builtins.array.rotate_right_in_place`.
- Safe access and search: {py:meth}`~guppylang.std.builtins.array.get`, {py:meth}`~guppylang.std.builtins.array.get_static`, {py:meth}`~guppylang.std.builtins.array.first`, {py:meth}`~guppylang.std.builtins.array.last`, {py:meth}`~guppylang.std.builtins.array.is_empty`, {py:meth}`~guppylang.std.builtins.array.__eq__`/{py:meth}`~guppylang.std.builtins.array.__ne__`, {py:meth}`~guppylang.std.builtins.array.contains`, and {py:meth}`~guppylang.std.builtins.array.count`.
- Reductions, extrema, and sorting (for `Copy` element types satisfying the relevant bounds): {py:meth}`~guppylang.std.builtins.array.sum_numeric`, {py:meth}`~guppylang.std.builtins.array.product_numeric`, {py:meth}`~guppylang.std.builtins.array.min`, {py:meth}`~guppylang.std.builtins.array.max`, {py:meth}`~guppylang.std.builtins.array.is_sorted`, in-place {py:meth}`~guppylang.std.builtins.array.sort_unstable`, and {py:meth}`~guppylang.std.builtins.array.binary_search`.
- Boolean array utilities: {py:meth}`~guppylang.std.builtins.array.any`, {py:meth}`~guppylang.std.builtins.array.all`, {py:meth}`~guppylang.std.builtins.array.count_true`, {py:meth}`~guppylang.std.builtins.array.parity`, elementwise {py:meth}`~guppylang.std.builtins.array.bitwise_and`/{py:meth}`~guppylang.std.builtins.array.bitwise_or`/{py:meth}`~guppylang.std.builtins.array.bitwise_xor`/{py:meth}`~guppylang.std.builtins.array.bitwise_not` (with corresponding `__and__`/`__or__`/`__xor__`/`__invert__` operators), GF(2) scalar product {py:meth}`~guppylang.std.builtins.array.dot` (with `__matmul__`), and conversions to/from `nat` via `to_nat`/`to_nat_le` and {py:func}`~guppylang.std.array.array.array_from_nat`/{py:func}`~guppylang.std.array.array.array_from_nat_le` (returning `Option`, since values wider than the array may not fit).

### Fixes

- **Breaking**: Rejected array subscript assignment of linear (non-`Copy`/`Drop`) values at compile time; this previously compiled but panicked at runtime. Use {py:meth}`array.put <guppylang.std.builtins.array.put>`/{py:meth}`try_put <guppylang.std.builtins.array.try_put>` instead.
- Weakly ordered panics between integer divisions with side effects, so the optimiser no longer reorders them unsafely.
- Fixed subscript access to structs in `comptime` functions.
- Fixed signed integer `//`, `%`, and `divmod` to correctly handle signed divisors, including the `MIN_INT // -1` boundary case, by lowering through unsigned magnitudes with wrapping two's-complement arithmetic.
- Restricted {py:func}`empty_array <guppylang.std.array.empty_array>` to non-copyable element types, since it previously allowed constructing improperly-typed arrays of copyable elements.
- Fixed [`@guppy.overload`](language_guide/functions.md#function-overloading--static-dispatch) for struct dunder methods, which previously used a placeholder `() -> None` signature instead of the real overload signature.
- Fixed combined `Copy`/`Drop` callable modifier bounds so higher-order functions returned (rather than directly called) are checked correctly.
- Improved the error for calling a callable struct with the wrong number of arguments: it now reports a normal "too many/few arguments" diagnostic instead of crashing with an `IndexError`.

### Documentation

- Fixed docstring formatting in the {py:mod}`guppylang.std.qsystem <guppylang.std.qsystem>` module that was producing Sphinx warnings and rendering indentation incorrectly.
- Clarified that {py:func}`state_output <guppylang.std.debug.state_output>` records a partial state of the specified qubits, with unspecified qubits treated as traced out, and documented {py:meth}`EmulatorResult.partial_states() <guppylang.emulator.EmulatorResult.partial_states>`/{py:meth}`partial_state_dicts() <guppylang.emulator.EmulatorResult.partial_state_dicts>` and {py:meth}`PartialVector.state_distribution() <guppylang.emulator.PartialState.state_distribution>` for processing the result.


(guppy-release-1-2-5)=
## 1.2.5 — 4 December 2026

This release fixes an overload resolution bug affecting struct methods called in `comptime` functions.

See the [full changelog for 1.2.5](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.5).

### Fixes

- Fixed an infinite loop when copying structs with [`@guppy.overload`](language_guide/functions.md)-decorated methods inside [`comptime` functions](language_guide/comptime.md): the default `deepcopy` behaviour triggered the struct's custom `__getitem__` on a not-yet-initialized copy, which recursed back into `deepcopy`. Overload variant tracers are now copied directly, without going through the struct's `__getitem__`.

(guppy-release-1-2-4)=
## 1.2.4 — 30 November 2026

This release fixes several `comptime` function bugs — coercion of values returned from explicit `comptime` expressions, loss of user-provided link names, and non-qualified names in compiled output — and prohibits mixing `require` with structs and `declare` with protocols.

See the [full changelog for 1.2.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.4).

### Fixes

- Applied the same implicit coercion used for regular variable assignment to values produced by explicit [`comptime(...)` expressions](language_guide/comptime.md), so for example `comptime(1)` can now be used where a `float` is expected.
- Fixed `@guppy.comptime` functions decorated with `link_name` to use the user-provided name instead of silently falling back to the default, auto-generated link name.
- Compiled and lowered `@guppy.comptime` functions using fully qualified, monomorphized names consistent with ordinary Guppy functions, replacing generated names such as `__hugr__.panicking_func.7` with names like `stack_traces.comptime.panicking_func` in panic traces.
- Rejected `require` members inside structs and `declare` members inside {doc}`protocols <language_guide/protocols>`, since these combinations are not meaningful and were previously accepted without effect.

(guppy-release-1-2-3)=
## 1.2.3 — 26 November 2026

This release fixes a struct field assignment limitation and restores order-edge tracking for array panic effects dropped by a previous optimisation change.

See the [full changelog for 1.2.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.3).

### Fixes

- Allowed assigning a value of a different but coercible type (for example a `nat` or `int`) to a {doc}`struct field <language_guide/data_types/structs>`, applying the same implicit coercion used for regular variable assignment, including through unpacking assignments and nested fields.
- Recorded panic effects for all {doc}`array accesses <language_guide/data_types/arrays>` (`__getitem__`, `__setitem__`, `take`, `put`) so order edges are correctly added around them, preventing the optimiser from reordering panicking array operations unsafely; also raised the minimum `tket`/`tket-py` version to 0.15.16.

(guppy-release-1-2-2)=
## 1.2.2 — 19 November 2026

This release fixes a compiler optimisation bug that could drop extensions required by a program's HUGR after optimisation passes ran.

See the [full changelog for 1.2.2](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.2).

### Fixes

- Fixed the optimiser dropping extensions that were only introduced by optimisation passes themselves.

(guppy-release-1-2-1)=
## 1.2.1 — 11 November 2026

This release fixes several linearity-checking gaps around structs, enums, and `with control` blocks, adds support for docstrings in `@guppy.unitary` classes, and raises the minimum `tket`/`tket-py` version.

See the [full changelog for 1.2.1](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.1).

### Fixes

- Rejected whole-value uses of mixed quantum/classical structs and tuples under {doc}`dagger <language_guide/modifiers/dagger>`, avoiding a compiler error due to potentially non-invertible computation.
- Fixed linearity checking of struct and tuple fields with {doc}`control <language_guide/modifiers/control>` blocks: before, when a struct field was used as a controller, the whole struct was wrongly considered "borrowed”, preventing the user from using other struct fields in the modifier block.
- Fixed detection of qubits nested in struct and enum fields when checking control constraints: calls taking structs and enums with quantum fields were considered classical, skipping the control constraint check.
- Added support for docstrings at the start of [`@guppy.unitary`-decorated classes](language_guide/modifiers/custom.md); they are now ignored instead of causing a compilation error.
- Raised the minimum `tket`/`tket-py` version to 0.15.15.

### Internal

- Decoupled the `selene` dependencies from the core compiler, so `guppylang` can be used in environments where the `selene` toolchain has been removed or stubbed out, for example via `uv sync --no-install-package selene_sim`.

(guppy-release-1-2-0)=
## 1.2.0 — 26 October 2026

Besides various quality of life and internal compiler improvements, Guppy 1.1.2 adds support for type-level arithmetic, custom modifiers improvements, and a new standard math library.

See the [full changelog for 1.2.0](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.0).


### Language and libraries

- Added {doc}`type-level arithmetic <language_guide/static>`: If you have a generic variable representing a natural number `N: nat`, you can now perform arithmetic on it using "comptime" expressions, for example `comptime(N+1)`. Note that you need to import `from __future__ import annotations` or place the expression in quotes for this to work.
- Added a {py:mod}`guppylang.std.math <guppylang.std.math>` module exposing functions such as `sin`, `cos`, `tan`, `log`, `exp`, and `pow`.
- Extended {py:func}`round <guppylang.std.num.round>` to accept an `ndigits` argument for `nat`, `int`, and `float`. 
- Added {py:func}`empty_array <guppylang.std.array.empty_array>` to `guppylang.std.array` to create an array with all elements pre-borrowed, useful for combining arrays without resorting to option arrays. 
- Added `GuppyLibrary.register_member`, so members can be added to a library after construction instead of only via {py:meth}`GuppyLibrary.from_members <guppylang.library.GuppyLibrary.from_members>`.
- {doc}`Custom modifiers <language_guide/modifiers/custom>` can now be used as struct and enum methods.
- Added support for barriers in a {doc}`comptime <language_guide/comptime>` context.

```{note}
This release technically contains a breaking change to the `guppylang.std.array` library: The top-level generic parameters `T`, `n`, and `L` have been removed (in favour of Python 3.12 generics syntax). Code that imported these directly must declare its own generic parameters instead; code that only uses the module's structs and functions is unaffected.
```

### Fixes

- Fixed `mypy` inference for Guppy decorator factories, so patterns such as `@guppy(daggerable=True)` applied to a function are no longer rejected with a spurious `Never` argument-type error.
- Fixed a memory leak where the compiler retained entire Python call stacks while storing frames during compilation; only a lightweight frame snapshot is kept now, preventing generated modules from being kept alive unnecessarily.
- Bumping the `tket`/`tket-py` dependency to 0.15.12 fixed a `pytket` optimization pass bug that could alter the semantics of boolean logic.

(guppy-release-1-1-4)=
## 1.1.4 — 22 October 2026

### Fixes
* Fixed resolution of {doc}`custom modifier implementations <language_guide/modifiers/custom>` for functions that are loaded as values (such as being passed as arguments or stored in a container) instead of called directly, so indirect calls to those functions are now correctly recorded in the modifier call graph. ([#2392](https://github.com/Quantinuum/guppylang/pull/2392))

See the [full changelog for 1.1.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.4).

(guppy-release-1-1-3)=
## 1.1.3 — 7 October 2026

### Fixes
* Fixed inference of type variables in higher-order generic modifier arguments, such as passing a generic `@guppy.unitary` function to a parameter typed `Daggerable[[array[qubit, n]], None]`. ([#2402](https://github.com/Quantinuum/guppylang/pull/2402))
* Fixed instance method resolution so methods provided by {doc}`protocol bounds <language_guide/protocols>` on generic type variables, such as `__bool__` from a `Booleable` bound, are found correctly. ([#2401](https://github.com/Quantinuum/guppylang/pull/2401))
* Fixed resolution of enclosing-scope names inside `@guppy.unitary` methods, where the method's `__call__` definition was missing the enclosing class frame. ([#2389](https://github.com/Quantinuum/guppylang/pull/2389))

See the [full changelog for 1.1.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.3).

(guppy-release-1-1-2)=
## 1.1.2 — 30 September 2026

### Fixes
* Fixed local variables being incorrectly shadowed by global definitions of the same name. ([#2375](https://github.com/Quantinuum/guppylang/issues/2375)).
* Fixed compilation of generic functions called inside a [`with control` block](language_guide/modifiers/control.md), where copyable generic captures could retain a stale `Inout` flag and cause the block signature to disagree with its CFG outputs. ([#2248](https://github.com/Quantinuum/guppylang/issues/2248)).
* Corrected the diagnostic span for a missing return statement when a `while` loop uses a walrus (`:=`) condition, so the error now highlights the whole loop and includes the "Consider adding a return statement" note. ([#1792](https://github.com/Quantinuum/guppylang/issues/1792))

See the [full changelog for 1.1.2](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.2).

(guppy-release-1-1-1)=
## 1.1.1 — 14 September 2026

Guppy 1.1 adds ways to structure programs, control compilation and emulation, and diagnose failures.

See the [full changelog for 1.1.1](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.1).

### Language and libraries

Added static methods and an `@inline` decorator to give libraries more ways to structure Guppy code. Extended modifier support so libraries can define their own implementations, which Guppy checks and compiles. Added reverse iteration for ranges and in-place reversal for arrays; ranges with a zero step now raise an error.

### Compilation and emulation

Added {doc}`target platform configuration <api/emulator>` for optimization and emulation, and enabled the default optimization level without `pytket`. Expanded debugging with an optional `debug_mode` for `compile` and `emulator`, traces and metrics in {py:class}`EmulatorResult <guppylang.emulator.EmulatorResult>`, and panic stack traces. The emulator builder also accepts bytes.

Raised the minimum `selene-hugr-qis-compiler` version to 0.5.0. This changes the default seeding behavior and may produce different emulator results. Pass `mode=legacy` when building the emulator to restore the previous behavior.

### Fixes and diagnostics

Fixed compilation of classical {py:meth}`array.take <guppylang.std.builtins.array.take>` calls and improved `@guppy.unitary` errors by rejecting unsupported statements in classes and hiding internal tracebacks from decorator errors.

(guppy-release-1-0-4)=
## 1.0.4 — 8 September 2026

Changed floating-point rounding to break exact ties toward the even number rather than away from zero. Updated to HUGR 0.18.6, TKET 0.15.8, and the QIS compiler 0.4.3 to improve compilation performance.

See the [full changelog for 1.0.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.4).

(guppy-release-1-0-3)=
## 1.0.3 — 1 September 2026

Adjusted dependency support by lowering the minimum NumPy version to 2.2.6 and raising the minimum TKET version to 0.15.7. Updated the {doc}`emulator documentation <api/emulator>` to show how to format arguments and warn about using `barrier` with {py:func}`state_output <guppylang.std.debug.state_output>`.

See the [full changelog for 1.0.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.3).

(guppy-release-1-0-2)=
## 1.0.2 — 27 August 2026

Expanded {doc}`daggerable operations <language_guide/modifiers/dagger>` to include true division and improved errors for nested functions without a return annotation. Marked {py:func}`power <guppylang.std.lang.power>` as experimental in the docs.

See the [full changelog for 1.0.2](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.2).

(guppy-release-1-0-1)=
## 1.0.1 — 3 August 2026

Guppy v1 is the first stable release of the Guppy quantum programming language. It introduces several major new features alongside a number of breaking changes and new behaviours.

While new features will still be added in subsequent minor versions and there may be changes to the standard library, the core language is now considered stable, meaning there won't be any changes to the syntax and semantics of core language constructs.

These release notes provide an overview of major new features for Guppy v1. See the {doc}`language guide <language_guide/language_guide_index>` for detailed feature documentation.

See the [full changelog for 1.0.1](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.1).

> To see just the breaking changes and instructions on how to update existing code, please see the {doc}`migration guide <v1_migration>`.

---

### New quantum constructs

#### A new `Measurement` type

Guppy has a new dedicated {py:class}`Measurement <guppylang.std.quantum.Measurement>` type. Values returned from measurement functions now have this type instead of returning a `bool` directly. See the {doc}`language guide section on measurements <language_guide/measurement>` for the design rationale behind this and the {ref}`Guppy v1 migration instructions <guppy-v1-measurement-migration>` for updating existing code.

#### Control and dagger modifiers

Gates, blocks of quantum operations, and functions can now be transformed automatically using modifiers. Control makes each operation controlled with an additional control qubit input. Dagger reverses gate order and replaces each gate with its inverse.

```python
from guppylang.decorator import guppy
from guppylang.std.quantum import s, qubit
from guppylang.std.builtins import control, dagger


@guppy
def controlled_inverse(c: qubit, q: qubit) -> None:
    with control(c), dagger:
        s(q)
```

See the {doc}`modifier guide <language_guide/modifiers/modifiers_index>` for usage details and examples.

### Extensions to the type system

#### Protocols

Protocols are a powerful way of constraining polymorphism: they let you define a set of required methods, and any type that implements all of them automatically satisfies the protocol.

```python
from typing import Self
from guppylang.std.quantum import Measurement


@guppy.protocol
class Measurable:
    @guppy.require
    def measure(self: Self) -> Measurement: ...
```

Guppy v1 also introduces some special built-in protocols, namely `Callable` (see the [migration guide](v1_migration.md#new-function-type-in-guppy-replacing-callable-in-annotations) for what this means for previous use of `Callable`).

Read more about protocols in the {doc}`language guide <language_guide/protocols>`.


#### Structs are now mutable

Structs are now mutable by default, also making them affine by default, see the [migration guide section on mutable structs](v1_migration.md#guppy-structs-are-now-mutable-by-default).

#### Type aliases

Guppy now provides the ability to give an existing type another name using the `guppy.type_alias` function. Read more about type aliases in the {doc}`language guide <language_guide/data_types/aliases>`.


### Comptime improvements

#### More support for generics

Generic variables can now be used in the type signature of comptime functions. However, explicitly specifying type arguments for both functions and structs is not supported yet.

Read more about {doc}`comptime <language_guide/comptime>` and {doc}`generics <language_guide/static>` in their respective language guide sections.

#### Python variables are now captured implicitly

The use of `comptime` (or `py`) is no longer required to pull in variables from Python code into Guppy code, these will be captured implicitly. Anything requiring any form of computation still requires the `comptime` keyword.

### Performance

#### A new optimisation interface

It is now possible to specify the level of optimization to be run on Guppy programs by calling `with_opt_level` on the entrypoint function. Read more about the available {doc}`optimization levels and defaults <api/optimizer>`.

#### Runtime argument support in the emulator

When using the emulator, it is now possible to compile a program once and re-run it for different parameters by using runtime arguments. See the {doc}`emulator documentation <api/emulator>` for details.

### Changes to the Standard Library

Besides the additions and changes mentioned below, there are some deprecations and renames which are listed in the {doc}`migration guide <v1_migration>`.

#### `std.qsystem` is now split into `helios` and `sol`

Guppy v1 splits previous `std.qsystem` functionality into `std.qsystem.helios` and `std.qsystem.sol` modules, as well as adding compilation target platform configuration support. Read about the differences between the modules and how platform configuration affects emulator and compilation workflows in the {doc}`relevant documentation <api/emulator>`.


#### A new `std.random` module

Alongside the platform random number generator (found in `std.qsystem.random`), Guppy now also offers a native implementation that stores state locally rather than globally. Read more about both forms of RNG in the {doc}`language guide <language_guide/random>`.

