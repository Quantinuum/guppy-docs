# Release notes

This page highlights changes in stable [guppylang](https://pypi.org/project/guppylang/) releases. It groups changes from pre-releases with the stable release that includes them. For the full release history, including pre-releases, see the [upstream guppylang changelog](https://github.com/Quantinuum/guppylang/blob/main/guppylang/CHANGELOG.md). The separate [guppylang-internals changelog](https://github.com/Quantinuum/guppylang/blob/main/guppylang-internals/CHANGELOG.md) covers compiler changes.

(guppy-release-1-2-5)=
## 1.2.5 — 4 December 2026

This release fixes an overload resolution bug affecting struct methods called in `comptime` functions.

See the [full changelog for 1.2.5](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.5).

### Fixes

- Fixed an infinite loop when copying structs with `@guppy.overload`-decorated methods inside `comptime` functions: the default `deepcopy` behaviour triggered the struct's custom `__getitem__` on a not-yet-initialized copy, which recursed back into `deepcopy`. Overload variant tracers are now copied directly, without going through the struct's `__getitem__`.

(guppy-release-1-2-4)=
## 1.2.4 — 30 November 2026

This release fixes several `comptime` function bugs — coercion of values returned from explicit `comptime` expressions, loss of user-provided link names, and non-qualified names in compiled output — and prohibits mixing `require` with structs and `declare` with protocols.

See the [full changelog for 1.2.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.4).

### Fixes

- Applied the same implicit coercion used for regular variable assignment to values produced by explicit `comptime(...)` expressions, so for example `comptime(1)` can now be used where a `float` is expected.
- Fixed `@guppy.comptime` functions decorated with `link_name` to use the user-provided name instead of silently falling back to the default, auto-generated link name.
- Compiled and lowered `@guppy.comptime` functions using fully qualified, monomorphized names consistent with ordinary Guppy functions, replacing generated names such as `__hugr__.panicking_func.7` with names like `stack_traces.comptime.panicking_func` in panic traces.
- Rejected `require` members inside structs and `declare` members inside protocols, since these combinations are not meaningful and were previously accepted without effect.

(guppy-release-1-2-3)=
## 1.2.3 — 26 November 2026

This release fixes a struct field assignment limitation and restores order-edge tracking for array panic effects dropped by a previous optimisation change.

See the [full changelog for 1.2.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.3).

### Fixes

- Allowed assigning a value of a different but coercible type (for example a `nat` or `int`) to a struct field, applying the same implicit coercion used for regular variable assignment, including through unpacking assignments and nested fields.
- Recorded panic effects for all array accesses (`__getitem__`, `__setitem__`, `take`, `put`) so order edges are correctly added around them, preventing the optimiser from reordering panicking array operations unsafely; also raised the minimum `tket`/`tket-py` version to 0.15.16.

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

- Rejected whole-value uses of mixed quantum/classical structs and tuples under dagger, avoiding a compiler error due to potentially non-invertible computation.
- Fixed linearity checking of struct and tuple fields with `control` blocks: before, when a struct field was used as a controller, the whole struct was wrongly considered "borrowed”, preventing the user from using other struct fields in the modifier block.
- Fixed detection of qubits nested in struct and enum fields when checking control constraints: calls taking structs and enums with quantum fields were considered classical, skipping the control constraint check.
- Added support for docstrings at the start of `@guppy.unitary`-decorated classes; they are now ignored instead of causing a compilation error.
- Raised the minimum `tket`/`tket-py` version to 0.15.15.

### Internal

- Decoupled the `selene` dependencies from the core compiler, so `guppylang` can be used in environments where the `selene` toolchain has been removed or stubbed out, for example via `uv sync --no-install-package selene_sim`.

(guppy-release-1-2-0)=
## 1.2.0 — 26 October 2026

Besides various quality of life and internal compiler improvements, Guppy 1.1.2 adds support for type-level arithmetic, custom modifiers improvements, and a new standard math library.

See the [full changelog for 1.2.0](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.2.0).


### Language and libraries

- Added type-level arithmetic: If you have a generic variable representing a natural number `N: nat`, you can now perform arithmetic on it using "comptime" expressions, for example `comptime(N+1)`. Note that you need to import `from __future__ import annotations` or place the expression in quotes for this to work.
- Added a `guppylang.std.math`module exposing functions such as `sin`, `cos`, `tan`, `log`, `exp`, and `pow`.
- Extended round to accept an `ndigits` argument for `nat`, `int`, and `float`. 
- Added `empty_array` to `guppylang.std.array` to create an array with all elements pre-borrowed, useful for combining arrays without resorting to option arrays. 
- Added `GuppyLibrary.register_member`, so members can be added to a library after construction instead of only via `GuppyLibrary.from_members`.
- Custom modifiers can now be used as struct and enum methods.
- Added support for barriers in a "comptime" context.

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
* Fixed resolution of custom modifier implementations for functions that are loaded as values (such as being passed as arguments or stored in a container) instead of called directly, so indirect calls to those functions are now correctly recorded in the modifier call graph. ([#2392](https://github.com/Quantinuum/guppylang/pull/2392))

See the [full changelog for 1.1.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.4).

(guppy-release-1-1-3)=
## 1.1.3 — 7 October 2026

### Fixes
* Fixed inference of type variables in higher-order generic modifier arguments, such as passing a generic `@guppy.unitary` function to a parameter typed `Daggerable[[array[qubit, n]], None]`. ([#2402](https://github.com/Quantinuum/guppylang/pull/2402))
* Fixed instance method resolution so methods provided by protocol bounds on generic type variables, such as `__bool__` from a `Booleable` bound, are found correctly. ([#2401](https://github.com/Quantinuum/guppylang/pull/2401))
* Fixed resolution of enclosing-scope names inside `@guppy.unitary` methods, where the method's `__call__` definition was missing the enclosing class frame. ([#2389](https://github.com/Quantinuum/guppylang/pull/2389))

See the [full changelog for 1.1.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.3).

(guppy-release-1-1-2)=
## 1.1.2 — 30 September 2026

### Fixes
* Fixed local variables being incorrectly shadowed by global definitions of the same name. ([#2375](https://github.com/Quantinuum/guppylang/issues/2375)).
* Fixed compilation of generic functions called inside a `with control` block, where copyable generic captures could retain a stale `Inout` flag and cause the block signature to disagree with its CFG outputs. ([#2248](https://github.com/Quantinuum/guppylang/issues/2248)).
* Corrected the diagnostic span for a missing return statement when a `while` loop uses a walrus (`:=`) condition, so the error now highlights the whole loop and includes the "Consider adding a return statement" note. ([#1792](https://github.com/Quantinuum/guppylang/issues/1792))

See the [full changelog for 1.1.2](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.2).

(guppy-release-1-1-1)=
## 1.1.1 — 14 September 2026

Guppy 1.1 adds ways to structure programs, control compilation and emulation, and diagnose failures.

See the [full changelog for 1.1.1](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.1.1).

### Language and libraries

Added static methods and an `@inline` decorator to give libraries more ways to structure Guppy code. Extended modifier support so libraries can define their own implementations, which Guppy checks and compiles. Added reverse iteration for ranges and in-place reversal for arrays; ranges with a zero step now raise an error.

### Compilation and emulation

Added target platform configuration for optimization and emulation, and enabled the default optimization level without `pytket`. Expanded debugging with an optional `debug_mode` for `compile` and `emulator`, traces and metrics in `EmulatorResult`, and panic stack traces. The emulator builder also accepts bytes.

Raised the minimum `selene-hugr-qis-compiler` version to 0.5.0. This changes the default seeding behavior and may produce different emulator results. Pass `mode=legacy` when building the emulator to restore the previous behavior.

### Fixes and diagnostics

Fixed compilation of classical `array.take` calls and improved `@guppy.unitary` errors by rejecting unsupported statements in classes and hiding internal tracebacks from decorator errors.

(guppy-release-1-0-4)=
## 1.0.4 — 8 September 2026

Changed floating-point rounding to break exact ties toward the even number rather than away from zero. Updated to HUGR 0.18.6, TKET 0.15.8, and the QIS compiler 0.4.3 to improve compilation performance.

See the [full changelog for 1.0.4](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.4).

(guppy-release-1-0-3)=
## 1.0.3 — 1 September 2026

Adjusted dependency support by lowering the minimum NumPy version to 2.2.6 and raising the minimum TKET version to 0.15.7. Updated emulator documentation to show how to format arguments and warn about using `barrier` with `state_output`.

See the [full changelog for 1.0.3](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.3).

(guppy-release-1-0-2)=
## 1.0.2 — 27 August 2026

Expanded daggerable operations to include true division and improved errors for nested functions without a return annotation. Marked `power` as experimental in the docs.

See the [full changelog for 1.0.2](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.2).

(guppy-release-1-0-1)=
## 1.0.1 — 3 August 2026

Guppy v1 is the first stable release of the Guppy quantum programming language. It introduces several major new features alongside a number of breaking changes and new behaviours.

While new features will still be added in subsequent minor versions and there may be changes to the standard library, the core language is now considered stable, meaning there won't be any changes to the syntax and semantics of core language constructs.

These release notes provide an overview of major new features for Guppy v1. See the [language guide](language_guide/language_guide_index.md) for detailed feature documentation.

See the [full changelog for 1.0.1](https://github.com/Quantinuum/guppylang/releases/tag/guppylang-v1.0.1).

> To see just the breaking changes and instructions on how to update existing code, please see the [migration guide](v1_migration.md).

---

### New quantum constructs

#### A new `Measurement` type

Guppy has a new dedicated [`Measurement`](https://docs.quantinuum.com/guppy/api/generated/guppylang.std.quantum.measure.html) type. Values returned from measurement functions now have this type instead of returning a `bool` directly. See the [language guide section on measurements](https://docs.quantinuum.com/guppy/language_guide/measurement.html) for the design rationale behind this and the {ref}`Guppy v1 migration instructions <guppy-v1-measurement-migration>` for updating existing code.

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

See the [modifier guide](https://docs.quantinuum.com/guppy/language_guide/modifiers/modifiers_index.html) for usage details and examples.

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

Guppy v1 also introduces some special built-in protocols, namely `Callable` (see the [migration guide](https://docs.quantinuum.com/guppy/v1_migration.html#new-function-type-in-guppy-replacing-callable-in-annotations) for what this means for previous use of `Callable`).

Read more about protocols in the [language guide](https://docs.quantinuum.com/guppy/language_guide/protocols.html).


#### Structs are now mutable

Structs are now mutable by default, also making them affine by default, see the relevant migration guide section [here](https://docs.quantinuum.com/guppy/v1_migration.html#guppy-structs-are-now-mutable-by-default).

#### Type aliases

Guppy now provides the ability to give an existing type another name using the `guppy.type_alias` function. Read more about type aliases in the [language guide](https://docs.quantinuum.com/guppy/language_guide/data_types/aliases.html).


### Comptime improvements

#### More support for generics

Generic variables can now be used in the type signature of comptime functions. However, explicitly specifying type arguments for both functions and structs is not supported yet.

Read more about [comptime](https://docs.quantinuum.com/guppy/language_guide/comptime.html) and [generics](https://docs.quantinuum.com/guppy/language_guide/static.html) in their respective language guide sections.

#### Python variables are now captured implicitly

The use of `comptime` (or `py`) is no longer required to pull in variables from Python code into Guppy code, these will be captured implicitly. Anything requiring any form of computation still requires the `comptime` keyword.

### Performance

#### A new optimisation interface

It is now possible to specify the level of optimization to be run on Guppy programs by calling `with_opt_level` on the entrypoint function. Read more about the different available optimization levels and defaults [here](https://docs.quantinuum.com/guppy/api/optimizer.html).

#### Runtime argument support in the emulator

When using the emulator, it is now possible to compile a program once and re-run it for different parameters by using runtime arguments. Find out more about this [here](https://docs.quantinuum.com/guppy/api/emulator.html).

### Changes to the Standard Library

Besides the additions and changes mentioned below, there are some deprecations and renames which are listed in the [migration guide](v1_migration.md).

#### `std.qsystem` is now split into `helios` and `sol`

Guppy v1 splits previous `std.qsystem` functionality into `std.qsystem.helios` and `std.qsystem.sol` modules, as well as adding compilation target platform configuration support. Read about the differences between the modules and how platform configuration affects emulator and compilation workflows in the [relevant documentation](https://docs.quantinuum.com/guppy/api/emulator.html).


#### A new `std.random` module

Alongside the platform random number generator (found in `std.qsystem.random`), Guppy now also offers a native implementation that stores state locally rather than globally. Read more about both forms of RNG in the [language guide](https://docs.quantinuum.com/guppy/language_guide/random.html).
