---
source_url: https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method
ingested: 2026-12-28
kind: web-capture
title: "Crank–Nicolson method"
sha256: 8874c352e7d34d63ad6635864d49c97375769ab82c4f92d13f139ff9b4b46924
---
# Crank–Nicolson method

| [Differential equations](https://en.wikipedia.org/wiki/Differential_equation) | 
|---|
| Scope | 
| Classification | 
| Solution | 
| People | 
| [Named equations](https://en.wikipedia.org/wiki/List_of_named_differential_equations) | 

In [numerical analysis](https://en.wikipedia.org/wiki/Numerical_analysis), the **Crank–Nicolson method** is a [finite difference method](https://en.wikipedia.org/wiki/Finite_difference_method) used for numerically solving the [heat equation](https://en.wikipedia.org/wiki/Heat_equation) and similar [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations).<sup>[\[1\]](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_note-1)</sup> It is a [second-order](https://en.wikipedia.org/wiki/Big_O_notation) method in time. It is [implicit](https://en.wikipedia.org/wiki/Explicit_and_implicit_methods) in time, can be written as an [implicit Runge–Kutta method](https://en.wikipedia.org/wiki/Implicit_Runge–Kutta_method), and it is [numerically stable](https://en.wikipedia.org/wiki/Numerical_stability). The method was developed by [John Crank](https://en.wikipedia.org/wiki/John_Crank) and [Phyllis Nicolson](https://en.wikipedia.org/wiki/Phyllis_Nicolson) in the 1940s.[\[2\]](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_note-2)

For [diffusion equations](https://en.wikipedia.org/wiki/Diffusion_equation) (and many other equations), it can be shown the Crank–Nicolson method is unconditionally [stable](https://en.wikipedia.org/wiki/Numerical_stability).<sup>[\[3\]](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_note-3)</sup> However, the approximate solutions can still contain (decaying) spurious oscillations if the ratio of time step  times the [thermal diffusivity](https://en.wikipedia.org/wiki/Thermal_diffusivity) to the square of space step, , is large (typically, larger than 1/2 per [Von Neumann stability analysis](https://en.wikipedia.org/wiki/Von_Neumann_stability_analysis)). For this reason, whenever large time steps or high spatial resolution is necessary, the less accurate [backward Euler method](https://en.wikipedia.org/wiki/Backward_Euler_method) is often used, which is both stable and immune to oscillations.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Principle

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=1)\]

The Crank–Nicolson method is based on the [trapezoidal rule](<https://en.wikipedia.org/wiki/Trapezoidal_rule_(differential_equations)>), giving second-order convergence in time. For linear equations, the trapezoidal rule is equivalent to the [implicit midpoint method](https://en.wikipedia.org/wiki/Midpoint_method)<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>—the simplest example of a [Gauss–Legendre](https://en.wikipedia.org/wiki/Gauss–Legendre_method) implicit Runge–Kutta method—which also has the property of being a [geometric integrator](https://en.wikipedia.org/wiki/Geometric_integrator). For example, in one dimension, suppose the [partial differential equation](https://en.wikipedia.org/wiki/Partial_differential_equation) is

Letting  and  evaluated for  and , the equation for Crank–Nicolson method is a combination of the [forward Euler method](https://en.wikipedia.org/wiki/Forward_Euler_method) at  and the [backward Euler method](https://en.wikipedia.org/wiki/Backward_Euler_method) at  (note, however, that the method itself is *not* simply the average of those two methods, as the backward Euler equation has an implicit dependence on the solution):

|  | forward Euler | 
|  | backward Euler | 
|  | Crank–Nicolson | 

Note that this is an *implicit method*: to get the "next" value of  in time, a system of algebraic equations must be solved. If the partial differential equation is nonlinear, the [discretization](https://en.wikipedia.org/wiki/Temporal_discretization) will also be nonlinear, so that advancing in time will involve the solution of a system of nonlinear algebraic equations, though linearizations are possible. In many problems, especially linear diffusion, the algebraic problem is [tridiagonal](https://en.wikipedia.org/wiki/Tridiagonal) and may be efficiently solved with the [tridiagonal matrix algorithm](https://en.wikipedia.org/wiki/Tridiagonal_matrix_algorithm), which gives a fast  direct solution, as opposed to the usual  for a full matrix, in which  indicates the matrix size.

## Example: 1D diffusion

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=2)\]

The Crank–Nicolson method is often applied to [diffusion problems](https://en.wikipedia.org/wiki/Diffusion_equation). As an example, for linear diffusion,

applying a [finite difference](https://en.wikipedia.org/wiki/Finite_difference) spatial discretization for the right-hand side, the Crank–Nicolson discretization is then

or, letting ,

Given that the terms on the right-hand side of the equation are known, this is a [tridiagonal](https://en.wikipedia.org/wiki/Tridiagonal) problem, so that  may be efficiently solved by using the [tridiagonal matrix algorithm](https://en.wikipedia.org/wiki/Tridiagonal_matrix_algorithm) in favor over the much more costly [matrix inversion](https://en.wikipedia.org/wiki/Matrix_inversion).

A quasilinear equation, such as (this is a minimalistic example and not general)

would lead to a nonlinear system of algebraic equations, which could not be easily solved as above; however, it is possible in some cases to linearize the problem by using the old value for , that is, instead of . Other times, it may be possible to estimate using an explicit method and maintain stability.

## Example: 1D diffusion with advection for steady flow, with multiple channel connections

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=3)\]

This is a solution usually employed for many purposes when there is a contamination problem in streams or rivers under steady flow conditions, but information is given in one dimension only. Often the problem can be simplified into a 1-dimensional problem and still yield useful information.

Here we model the concentration of a solute contaminant in water. This problem is composed of three parts: the known diffusion equation ( chosen as constant), an [advective](https://en.wikipedia.org/wiki/Advection) component (which means that the system is evolving in space due to a velocity field), which we choose to be a constant , and a lateral interaction between longitudinal channels ():

where  is the concentration of the contaminant, and subscripts  and  correspond to *previous* and *next* channel.

The Crank–Nicolson method (where represents position and time) transforms each component of the PDE into the following:

Now we create the following constants to simplify the algebra:

and substitute (**[2](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_2)**), (**[3](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_3)**), (**[4](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_4)**), (**[5](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_5)**), (**[6](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_6)**), (**[7](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_7)**), ,  and  into (**[1](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#math_1)**). We then put the *new time* terms on the left () and the *present time* terms on the right () to get

To model the *first* channel, we realize that it can only be in contact with the following channel (), so the expression is simplified to

In the same way, to model the *last* channel, we realize that it can only be in contact with the previous channel (), so the expression is simplified to

To solve this linear system of equations, we must now see that boundary conditions must be given first to the beginning of the channels:

  : boundary condition for the channel at present time step,
  : boundary condition for the channel at next time step,
  : boundary condition for the previous channel to the one analyzed at present time step,
  : boundary condition for the next channel to the one analyzed at present time step.

For the last cell of the channels (), the most convenient condition becomes an adiabatic one, so

This condition is satisfied if and only if (regardless of a null value)

Let us solve this problem (in a matrix form) for the case of 3 channels and 5 nodes (including the initial boundary condition). We express this as a linear system problem

for the vectors

is the 12×12 block matrix (remember that only three channels are considered for this example, but it covers the main part discussed above)

where the blocks are the 4×4 submatrices

and is the 4×4 matrix with all 0 entries. The matrix implements the boundary conditions: in this example it is the 12×12 matrix

using [the diag operator](https://en.wikipedia.org/wiki/Diagonal_matrix#Vector-to-matrix_diag_operator). To find the concentration at any time, one must iterate the equation

where

## Example: 2D diffusion

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=4)\]

When extending into two dimensions on a uniform [Cartesian grid](https://en.wikipedia.org/wiki/Cartesian_grid), the derivation is similar and the results may lead to a system of [band-diagonal](https://en.wikipedia.org/wiki/Banded_matrix) equations rather than [tridiagonal](https://en.wikipedia.org/wiki/Tridiagonal_matrix) ones. The two-dimensional heat equation

can be solved with the Crank–Nicolson discretization of

assuming that a square grid is used, so that . This equation can be simplified somewhat by rearranging terms and using the [CFL number](https://en.wikipedia.org/wiki/Courant_number)

For the Crank–Nicolson numerical scheme, a low CFL number is not required for stability, however, it is required for numerical accuracy. We can now write the scheme as

Solving such a linear system is costly. Hence an [alternating-direction implicit method](https://en.wikipedia.org/wiki/Alternating-direction_implicit_method) can be implemented to solve the numerical PDE, whereby one dimension is treated implicitly, and other dimension explicitly for half of the assigned time step and conversely for the remainder half of the time step. The benefit of this strategy is that the implicit solver only requires a [tridiagonal matrix algorithm](https://en.wikipedia.org/wiki/Tridiagonal_matrix_algorithm) to be solved. The difference between the true Crank–Nicolson solution and ADI approximated solution has an order of accuracy of  and hence can be ignored with a sufficiently small time step.[\[4\]](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_note-4)

## Crank–Nicolson method for nonlinear problems

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=5)\]

Because the Crank–Nicolson method is [implicit](https://en.wikipedia.org/wiki/Implicit_function), it is generally impossible to solve exactly. Instead, an iterative  technique should be used to converge to the solution. One option is to use [Newton's method](https://en.wikipedia.org/wiki/Newton's_method) to converge on the prediction, but this requires the computation of the [Jacobian](https://en.wikipedia.org/wiki/Jacobian_matrix_and_determinant). For a high-dimensional system like those in [computational fluid dynamics](https://en.wikipedia.org/wiki/Computational_fluid_dynamics) or [numerical relativity](https://en.wikipedia.org/wiki/Numerical_relativity), it may be infeasible to compute this Jacobian.

A Jacobian-free alternative is [fixed-point iteration](https://en.wikipedia.org/wiki/Fixed-point_iteration). If  is the velocity of the system, then the Crank–Nicolson prediction will be a fixed point of the map  If the map iteration  does not converge, the parameterized map , with , may be better behaved. In expanded form, the update formula is

where is the solution at the current time step, is the current guess for the solution at the next time step, and is the next guess for the solution at the next time step.

Even for high-dimensional systems, iteration of this map can converge surprisingly quickly.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## Application in financial mathematics

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=6)\]

Because a number of other phenomena can be [modeled](https://en.wikipedia.org/wiki/Mathematical_model) with the [heat equation](https://en.wikipedia.org/wiki/Heat_equation) (often called the diffusion equation in [financial mathematics](https://en.wikipedia.org/wiki/Financial_mathematics)), the Crank–Nicolson method has been applied to those areas as well.<sup>[\[5\]](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_note-5)</sup> Particularly, the [Black–Scholes](https://en.wikipedia.org/wiki/Black–Scholes) option pricing model's [differential equation](https://en.wikipedia.org/wiki/Differential_equation) can be transformed into the heat equation, and thus  [numerical solutions](https://en.wikipedia.org/wiki/Numerical_methods) for [option pricing](https://en.wikipedia.org/wiki/Valuation_of_options) can be obtained with the Crank–Nicolson method.

The importance of this for finance is that option pricing problems, when extended beyond the standard assumptions (e.g. incorporating changing dividends), cannot be solved in closed form, but can be solved using this method.  Note however, that for non-smooth final conditions (which happen for most financial instruments), the Crank–Nicolson method is not satisfactory as numerical oscillations are not damped.  For [vanilla options](https://en.wikipedia.org/wiki/Vanilla_option), this results in oscillation in the [gamma value](<https://en.wikipedia.org/wiki/Greeks_(finance)#Gamma>) around the [strike price](https://en.wikipedia.org/wiki/Strike_price).  Therefore, special damping initialization steps are necessary (e.g., fully implicit finite difference method).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=7)\]

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=8)\]

1. [↑](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_ref-1) Tuncer Cebeci (2002). [*Convective Heat Transfer*](https://books.google.com/books?id=xfkgT9Fd4t4C&dq=%22Crank-Nicolson+method%22&pg=PA257). Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-9668461-4-1](https://en.wikipedia.org/wiki/Special:BookSources/0-9668461-4-1).
2. [↑](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_ref-2) [Crank, J.](https://en.wikipedia.org/wiki/John_Crank); [Nicolson, P.](https://en.wikipedia.org/wiki/Phyllis_Nicolson) (1947). "A practical method for numerical evaluation of solutions of partial differential equations of the heat conduction type". *[Mathematical Proceedings of the Cambridge Philosophical Society](https://en.wikipedia.org/wiki/Mathematical_Proceedings_of_the_Cambridge_Philosophical_Society)*. **43** (1): 50–67. [Bibcode](<https://en.wikipedia.org/wiki/Bibcode_(identifier)>):[1947PCPS...43...50C](https://scixplorer.org/abs/1947PCPS...43...50C). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1017/S0305004100023197](https://doi.org/10.1017%2FS0305004100023197). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [16676040](https://api.semanticscholar.org/CorpusID:16676040).
3. [↑](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_ref-3) Thomas, J. W. (1995). *Numerical Partial Differential Equations: Finite Difference Methods*. Texts in Applied Mathematics. Vol. 22. Berlin, New York: [Springer-Verlag](https://en.wikipedia.org/wiki/Springer-Verlag). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-387-97999-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-387-97999-1).. Example 3.3.2 shows that Crank–Nicolson is unconditionally stable when applied to .
4. [↑](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_ref-4) ["Multi-Dimensional Parabolic Problems"](http://www.cs.rpi.edu/~flaherje/pdf/pde5.pdf) (PDF). *Computer Science Department*. RPI. Retrieved 29 May 2016.
5. [↑](https://en.wikipedia.org/wiki/Crank%E2%80%93Nicolson_method#cite_ref-5) Wilmott, P.; Howison, S.; Dewynne, J. (1995). [*The Mathematics of Financial Derivatives: A Student Introduction*](https://archive.org/details/mathematicsoffin00wilm). Cambridge Univ. Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-521-49789-2](https://en.wikipedia.org/wiki/Special:BookSources/0-521-49789-2). The Mathematics of Financial Derivatives Wilmott.

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Crank%E2%80%93Nicolson_method&action=edit&section=9)\]

- [Numerical PDE Techniques for Scientists and Engineers](http://www3.nd.edu/~dbalsara/Numerical-PDE-Course/), open access Lectures and Codes for Numerical PDEs
- [An example of how to apply and implement the Crank–Nicolson method for the Advection equation](http://scicomp.stackexchange.com/questions/7399/how-to-discretize-the-advection-equation-using-the-crank-nicolson-methods)
