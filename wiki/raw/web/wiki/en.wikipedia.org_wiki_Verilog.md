---
source_url: https://en.wikipedia.org/wiki/Verilog
ingested: 2026-12-28
kind: web-capture
title: "Verilog"
sha256: 070b7c2977705fd487dec7a747862e1f20b375ca4e2b4638a03bcd7806e98db8
---
# Verilog


| Verilog |  | 
|---|---|
| [Paradigm](https://en.wikipedia.org/wiki/Programming_paradigm) | [Structured](https://en.wikipedia.org/wiki/Structured_programming) | 
| [Designed by](https://en.wikipedia.org/wiki/Software_design) | [Prabhu Goel](https://en.wikipedia.org/wiki/Prabhu_Goel), [Phil Moorby](https://en.wikipedia.org/wiki/Phil_Moorby) and Chi-Lai Huang | 
| [Developer](https://en.wikipedia.org/wiki/Software_developer) | [IEEE](https://en.wikipedia.org/wiki/IEEE) | 
| First appeared | 1984 | 
| [Stable release](https://en.wikipedia.org/wiki/Software_release_life_cycle) | IEEE 1800-2023    / 6 December 2023 | 
| [Typing discipline](https://en.wikipedia.org/wiki/Type_system) | [Static](https://en.wikipedia.org/wiki/Type_system), [weak](https://en.wikipedia.org/wiki/Weak_typing) | 
| [Filename extensions](https://en.wikipedia.org/wiki/Filename_extension) | .v, [.vh](https://en.wikipedia.org/wiki/Header_file) | 
| Website | [https://ieeexplore.ieee.org/document/10458102](https://ieeexplore.ieee.org/document/10458102) | 
| [Dialects](https://en.wikipedia.org/wiki/Programming_language#Dialects,_flavors_and_implementations) |  | 
| [Verilog-AMS](https://en.wikipedia.org/wiki/Verilog-AMS) |  | 
| Influenced by |  | 
| [Pascal](<https://en.wikipedia.org/wiki/Pascal_(programming_language)>), [Ada](<https://en.wikipedia.org/wiki/Ada_(programming_language)>), [C](<https://en.wikipedia.org/wiki/C_(programming_language)>), [Fortran](https://en.wikipedia.org/wiki/Fortran) |  | 
| Influenced |  | 
| [SystemVerilog](https://en.wikipedia.org/wiki/SystemVerilog) |  | 
|  |  | 

**Verilog**, [standardized](https://en.wikipedia.org/wiki/Standardized) as **IEEE 1364**, is a [hardware description language](https://en.wikipedia.org/wiki/Hardware_description_language) (HDL) used to model [electronic systems](https://en.wikipedia.org/wiki/Electronic_system). It is most commonly used in the design and verification of digital circuits, with the highest level of abstraction being at the [register-transfer level](https://en.wikipedia.org/wiki/Register-transfer_level). It is also used in the verification of [analog circuits](https://en.wikipedia.org/wiki/Analogue_electronics) and [mixed-signal circuits](https://en.wikipedia.org/wiki/Mixed-signal_integrated_circuit), as well as in the design of [genetic circuits](https://en.wikipedia.org/wiki/Synthetic_biological_circuit).[\[1\]](https://en.wikipedia.org/wiki/Verilog#cite_note-1)

In 2009, the Verilog standard (IEEE 1364-2005) was merged into the [SystemVerilog](https://en.wikipedia.org/wiki/SystemVerilog) standard, creating IEEE Standard 1800-2009. Since then, Verilog has been officially part of the SystemVerilog language. The current version is IEEE standard 1800-2023.[\[2\]](https://en.wikipedia.org/wiki/Verilog#cite_note-IEEE2023-2)

## Overview

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=1)\]

Hardware description languages such as Verilog use software-like syntax, but unlike software programming languages they model physical hardware, including concurrent operation, signal timing, and electrical behavior. There are two types of [assignment operators](https://en.wikipedia.org/wiki/Assignment_operator); a blocking assignment (=), and a non-blocking (\<=) assignment. The non-blocking assignment allows designers to describe a state-machine update without needing to declare and use [temporary storage variables](https://en.wikipedia.org/wiki/Temporary_storage_variable). Since these concepts are part of Verilog's language semantics, designers could quickly write descriptions of large circuits in a relatively compact and concise form. At the time of Verilog's introduction (1984), Verilog represented a tremendous productivity improvement for circuit designers who were already using graphical [schematic capture](https://en.wikipedia.org/wiki/Schematic_capture) software and specially written software programs to document and [simulate electronic circuits](https://en.wikipedia.org/wiki/Electronic_circuit_simulation).

The designers of Verilog wanted a language with syntax similar to the [C programming language](<https://en.wikipedia.org/wiki/C_(programming_language)>),<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup> which was already widely used in engineering [software development](https://en.wikipedia.org/wiki/Software_development). Like C, Verilog is [case-sensitive](https://en.wikipedia.org/wiki/Case-sensitive) and has a basic [preprocessor](https://en.wikipedia.org/wiki/Preprocessor) (though less sophisticated than that of ANSI C/C++). Its [control flow](https://en.wikipedia.org/wiki/Control_flow) [keywords](<https://en.wikipedia.org/wiki/Keyword_(computer_programming)>) (if/else, for, while, case, etc.) are equivalent, and its [operator precedence](https://en.wikipedia.org/wiki/Operator_precedence) is compatible with C. Syntactic differences include: required bit-widths for variable declarations, demarcation of procedural blocks (Verilog uses begin/end instead of curly braces {}), and many other minor differences. Verilog requires that variables be given a definite size. In C these sizes are inferred from the 'type' of the variable (for instance an integer type may be 32 bits).

A Verilog design consists of a [hierarchy of modules](https://en.wikipedia.org/wiki/Hierarchy_of_modules). Modules encapsulate *design hierarchy*, and communicate with other modules through a set of declared input, output, and [bidirectional ports](https://en.wikipedia.org/wiki/Bidirectional_port). Internally, a module can contain any combination of the following: net/variable declarations (wire, reg, integer, etc.), [concurrent](<https://en.wikipedia.org/wiki/Concurrency_(computer_science)>) and sequential [statement blocks](https://en.wikipedia.org/wiki/Statement_block), and instances of other modules (sub-hierarchies). Sequential statements are placed inside a begin/end block and executed in sequential order within the block. However, the blocks themselves are executed concurrently, making Verilog a [dataflow language](https://en.wikipedia.org/wiki/Dataflow_language).

Verilog's concept of 'wire' consists of both signal values (4-state: "1, 0, floating, undefined") and signal strengths (strong, weak, etc.). This system allows abstract modeling of shared signal lines, where multiple sources drive a common net. When a wire has multiple drivers, the wire's (readable) value is resolved by a function of the source drivers and their strengths.

A subset of statements in the Verilog language are [synthesizable](https://en.wikipedia.org/wiki/Logic_synthesis). Verilog modules that conform to a synthesizable coding style, known as RTL ([register-transfer level](https://en.wikipedia.org/wiki/Register-transfer_level)), can be physically realized by synthesis software. Synthesis software algorithmically transforms the (abstract) Verilog source into a [netlist](https://en.wikipedia.org/wiki/Netlist), a logically equivalent description consisting only of elementary logic primitives (AND, OR, NOT, flip-flops, etc.) that are available in a specific [FPGA](https://en.wikipedia.org/wiki/FPGA) or [VLSI](https://en.wikipedia.org/wiki/VLSI) technology. Further manipulations to the netlist ultimately lead to a circuit fabrication blueprint (such as a [photo mask set](https://en.wikipedia.org/wiki/Mask_set) for an [ASIC](https://en.wikipedia.org/wiki/Application-specific_integrated_circuit) or a [bitstream](https://en.wikipedia.org/wiki/Bitstream) file for an [FPGA](https://en.wikipedia.org/wiki/FPGA)).

## History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=2)\]

### Beginning

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=3)\]

Verilog was created by [Prabhu Goel](https://en.wikipedia.org/wiki/Prabhu_Goel), [Phil Moorby](https://en.wikipedia.org/wiki/Phil_Moorby) and Chi-Lai Huang between late 1983 and early 1984.<sup>[\[3\]](https://en.wikipedia.org/wiki/Verilog#cite_note-3)</sup> Chi-Lai Huang had earlier worked on a hardware description LALSD, a language developed by Professor [S.Y.H. Su](https://en.wikipedia.org/wiki/S.Y.H._Su), for his PhD work.<sup>[\[4\]](https://en.wikipedia.org/wiki/Verilog#cite_note-4)</sup> The rights holder for this process, at the time proprietary, was "Automated Integrated Design Systems" (later renamed to [Gateway Design Automation](https://en.wikipedia.org/wiki/Gateway_Design_Automation) in 1985). Gateway Design Automation was purchased by [Cadence Design Systems](https://en.wikipedia.org/wiki/Cadence_Design_Systems) in 1990. Cadence now has full proprietary rights to Gateway's Verilog and the Verilog-XL, the HDL-simulator that would become the de facto standard (of Verilog [logic simulators](https://en.wikipedia.org/wiki/Logic_simulator)) for the next decade. Originally, Verilog was only intended to describe and allow simulation; the automated synthesis of subsets of the language to physically realizable structures (gates etc.) was developed after the language had achieved widespread usage.

Verilog is a portmanteau of the words "verification" and "logic".[\[5\]](https://en.wikipedia.org/wiki/Verilog#cite_note-5)

### Verilog-95

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=4)\]

With the increasing success of [VHDL](https://en.wikipedia.org/wiki/VHDL) at the time, Cadence decided to make the language available for open [standardization](https://en.wikipedia.org/wiki/Standardization). Cadence transferred Verilog into the public domain under the [Open Verilog International](https://www.ovi.org/) (OVI) (now known as [Accellera](https://en.wikipedia.org/wiki/Accellera)) organization. Verilog was later submitted to [IEEE](https://en.wikipedia.org/wiki/IEEE) and became IEEE Standard 1364-1995, commonly referred to as Verilog-95.

In the same time frame Cadence initiated the creation of [Verilog-A](https://en.wikipedia.org/wiki/Verilog-A) to put standards support behind its analog simulator [Spectre](https://en.wikipedia.org/wiki/Spectre_Circuit_Simulator). Verilog-A was never intended to be a standalone language and is a subset of [Verilog-AMS](https://en.wikipedia.org/wiki/Verilog-AMS) which encompassed Verilog-95.

### Verilog 2001

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=5)\]

Extensions to Verilog-95 were submitted back to IEEE to cover the deficiencies that users had found in the original Verilog standard. These extensions became [IEEE](https://en.wikipedia.org/wiki/IEEE) Standard 1364-2001 known as Verilog-2001.

Verilog-2001 is a significant upgrade from Verilog-95. First, it adds explicit support for (2's complement) signed nets and variables. Previously, code authors had to perform signed operations using awkward bit-level manipulations (for example, the carry-out bit of a simple 8-bit addition required an explicit description of the Boolean algebra to determine its correct value). The same function under Verilog-2001 can be more succinctly described by one of the built-in operators: +, -, /, \*, >>>. A generate–endgenerate construct (similar to VHDL's generate–endgenerate) allows Verilog-2001 to control instance and statement instantiation through normal decision operators (case–if–else). Using generate–endgenerate, Verilog-2001 can instantiate an array of instances, with control over the connectivity of the individual instances. File I/O has been improved by several new system tasks. And finally, a few syntax additions were introduced to improve code readability (e.g. always @\*, named parameter override, C-style function/task/module header declaration).

Verilog-2001 is the version of Verilog supported by the majority of commercial [EDA](https://en.wikipedia.org/wiki/Electronic_design_automation) software packages.

### Verilog 2005

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=6)\]

Not to be confused with [SystemVerilog](https://en.wikipedia.org/wiki/SystemVerilog), *Verilog 2005* ([IEEE](https://en.wikipedia.org/wiki/IEEE) Standard 1364-2005) consists of minor corrections, spec clarifications, and a few new language features (such as the uwire keyword).

A separate part of the Verilog standard, [Verilog-AMS](https://en.wikipedia.org/wiki/Verilog-AMS), attempts to integrate analog and mixed signal modeling with traditional Verilog.

### SystemVerilog

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=7)\]

The advent of [hardware verification languages](https://en.wikipedia.org/wiki/Hardware_verification_language) such as OpenVera, and Verisity's [e language](<https://en.wikipedia.org/wiki/E_(verification_language)>) encouraged the development of [Superlog](https://en.wikipedia.org/wiki/Superlog_HDL) by Co-Design Automation Inc (acquired by [Synopsys](https://en.wikipedia.org/wiki/Synopsys)). The foundations of Superlog and Vera were donated to [Accellera](https://en.wikipedia.org/wiki/Accellera), which later became the IEEE standard P1800-2005: SystemVerilog.

SystemVerilog is a [superset](https://en.wikipedia.org/wiki/Superset) of Verilog-2005, with many new features and capabilities to aid design verification and design modeling. As of 2009, the SystemVerilog and Verilog language standards were merged into SystemVerilog 2009 (IEEE Standard 1800-2009).

### Updates since 2009

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=8)\]

The SystemVerilog standard was subsequently updated in 2012,<sup>[\[6\]](https://en.wikipedia.org/wiki/Verilog#cite_note-6)</sup> 2017,<sup>[\[7\]](https://en.wikipedia.org/wiki/Verilog#cite_note-7)</sup> and most recently in December 2023.[\[2\]](https://en.wikipedia.org/wiki/Verilog#cite_note-IEEE2023-2)

## Example

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=9)\]

A simple example of two [flip-flops](<https://en.wikipedia.org/wiki/Flip-flop_(electronics)>) follows:

```
module toplevel(clock,reset);
  input clock;
  input reset;
  reg flop1;
  reg flop2;
  always @ (posedge reset or posedge clock)
    if (reset)
      begin
        flop1 <= 0;
        flop2 <= 1;
      end
    else
      begin
        flop1 <= flop2;
        flop2 <= flop1;
      end
endmodule
```
The `<=` operator in Verilog is another aspect of its being a hardware description language as opposed to a normal procedural language. This is known as a "non-blocking" assignment. Its action does not register until after the always block has executed. This means that the order of the assignments is irrelevant and will produce the same result: flop1 and flop2 will swap values every clock.

The other assignment operator `=` is referred to as a blocking assignment. When `=` assignment is used, for the purposes of logic, the target variable is updated immediately. In the above example, had the statements used the `=` blocking operator instead of `<=`, flop1 and flop2 would not have been swapped. Instead, as in traditional programming, the compiler would understand to simply set flop1 equal to flop2 (and subsequently ignore the redundant logic to set flop2 equal to flop1).

An example [counter](<https://en.wikipedia.org/wiki/Counter_(digital)>) circuit follows:

```
module Div20x (rst, clk, cet, cep, count, tc);
// TITLE 'Divide-by-20 Counter with enables'
// enable CEP is a clock enable only
// enable CET is a clock enable and
// enables the TC output
// a counter using the Verilog language
parameter size = 5;
parameter length = 20;
input rst; // These inputs/outputs represent
input clk; // connections to the module.
input cet;
input cep;
output [size-1:0] count;
output tc;
reg [size-1:0] count; // Signals assigned
                      // within an always
                      // (or initial)block
                      // must be of type reg
wire tc; // Other signals are of type wire
// The always statement below is a parallel
// execution statement that
// executes any time the signals
// rst or clk transition from low to high
always @ (posedge clk or posedge rst)
  if (rst) // This causes reset of the cntr
    count <= {size{1'b0}};
  else
  if (cet && cep) // Enables both  true
    begin
      if (count == length-1)
        count <= {size{1'b0}};
      else
        count <= count + 1'b1;
    end
// the value of tc is continuously assigned
// the value of the expression
assign tc = (cet && (count == length-1));
endmodule
```
An example of delays:

```
...
reg a, b, c, d;
wire e;
...
always @(b or e)
  begin
    a = b & e;
    b = a | b;
    #5 c = b;
    d = #6 c ^ e;
  end
```
The **always** clause above illustrates the other type of method of use, i.e. it executes whenever any of the entities in the list (the **b** or **e**) changes. When one of these changes, **a** is immediately assigned a new value, and due to the blocking assignment, *b* is assigned a new value afterward (taking into account the new value of **a**). After a delay of 5 time units, **c** is assigned the value of **b** and the value of **c ^ e** is tucked away in an invisible store. Then after 6 more time units, **d** is assigned the value that was tucked away.

Signals that are driven from within a process (an initial or always block) must be of type **reg**. Signals that are driven from outside a process must be of type **wire**. The keyword **reg** does not necessarily imply a hardware register.

## Definition of constants

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=10)\]

The definition of constants in Verilog supports the addition of a width parameter. The basic syntax is:

\<*size*>'\<*base*>\<*value*>

Where:

- size: The bit-width of the constant (optional, but strongly recommended)
- base: The radix specifier - `b` (binary), `o` (octal), `d` (decimal), `h` (hexadecimal)
- value: The numeric value in the specified base

Examples:

- 16'h1A23 or 16'h1a23 – Hexadecimal 1A23 lower and upper case are allowed (using 16 bits)
- 20'd44 – Decimal 44 (using 20 bits – 0 extension is automatic)
- 4'b1010 – Binary 1010 (using 4 bits)
- 6'o77 – Octal 77 (using 6 bits)

## Synthesizable constructs

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=11)\]

There are several statements in Verilog that have no analog in real hardware, such as the $display command. However, the examples presented here are the classic (and limited) subset of the language that has a direct mapping to real gates.

```
// Mux examples — Three ways to do the same thing.
// The first example uses continuous assignment
wire out;
assign out = sel ? a : b;
// the second example uses a procedure
// to accomplish the same thing.
reg out;
always @(a or b or sel)
  begin
    case(sel)
      1'b0: out = b;
      1'b1: out = a;
    endcase
  end
// Finally — you can use if/else in a
// procedural structure.
reg out;
always @(a or b or sel)
  if (sel)
    out = a;
  else
    out = b;
```
The next interesting structure is a [transparent latch](https://en.wikipedia.org/wiki/Transparent_latch); it will pass the input to the output when the gate signal is set for "pass-through", and captures the input and stores it upon transition of the gate signal to "hold". The output will remain stable regardless of the input signal while the gate is set to "hold". In the example below the "pass-through" level of the gate would be when the value of the if clause is true, i.e. gate = 1. This is read "if gate is true, the din is fed to latch\_out continuously." Once the if clause is false, the last value at latch\_out will remain and is independent of the value of din.

```
// Transparent latch example
reg latch_out;
always @(gate or din)
  if(gate)
    latch_out = din; // Pass through state
    // Note that the else isn't required here. The variable
    // latch_out will follow the value of din while gate is
    // high. When gate goes low, latch_out will remain constant.
```
The [flip-flop](<https://en.wikipedia.org/wiki/Flip-flop_(electronics)>) is the next significant template; in Verilog, the D-flop is the simplest, and it can be modeled as:

```
reg q;
always @(posedge clk)
  q <= d;
```
The significant thing to notice in the example is the use of the non-blocking assignment. A basic [rule of thumb](https://en.wikipedia.org/wiki/Rule_of_thumb) is to use **\<=** when there is a **posedge** or **negedge** statement within the always clause.

A variant of the D-flop is one with an asynchronous reset; there is a convention that the reset state will be the first if clause within the statement.

```
reg q;
always @(posedge clk or posedge reset)
  if(reset)
    q <= 0;
  else
    q <= d;
```
The next variant is including both an asynchronous reset and asynchronous set condition; again the convention comes into play, i.e. the reset term is followed by the set term.

```
reg q;
always @(posedge clk or posedge reset or posedge set)
  if(reset)
    q <= 0;
  else
  if(set)
    q <= 1;
  else
    q <= d;
```
Note: If this model is used to model a Set/Reset [flip flop](<https://en.wikipedia.org/wiki/Flip-flop_(electronics)>), then simulation errors can result. Consider the following test sequence of events:

1. **reset** goes high
2. **clk** goes high
3. **set** goes high
4. **clk** goes high again
5. **reset** goes low, followed by
6. **set** going low.

Assume no setup and hold violations.

In this example, the **always @** statement would first execute when the rising edge of reset occurs which would place **q** to a value of 0. The next time the **always** block executes would be the rising edge of clk which again would keep **q** at a value of 0. The **always** block then executes when set goes high which because reset is high forces **q** to remain at 0. This condition may or may not be correct depending on the actual [flip flop](<https://en.wikipedia.org/wiki/Flip-flop_(electronics)>). However, this is not the main problem with this model. Notice that when reset goes low, that set is still high. In a real [flip flop](<https://en.wikipedia.org/wiki/Flip-flop_(electronics)>) this will cause the output to go to a 1. However, in this model it will not occur because the always block is triggered by rising edges of set and reset – not levels. A different approach may be necessary for set/reset flip flops.

The final basic variant is one that implements a D-flop with a mux feeding its input. The mux has a d-input and feedback from the flop itself. This allows a gated load function.

```
// Basic structure with an EXPLICIT feedback path
always @(posedge clk)
  if(gate)
    q <= d;
  else
    q <= q; // explicit feedback path
// The more common structure ASSUMES the feedback is present
// This is a safe assumption since this is how the
// hardware compiler will interpret it. This structure
// looks much like a latch. The differences are the
// '''@(posedge clk)''' and the non-blocking '''<='''
//
always @(posedge clk)
  if(gate)
    q <= d; // the "else" mux is "implied"
```
Note that there are no "initial" blocks mentioned in this description. There is a split between FPGA and ASIC synthesis tools on this structure. FPGA tools allow initial blocks where reg values are established instead of using a "reset" signal. ASIC synthesis tools don't support such a statement. The reason is that an FPGA's initial state is something that is downloaded into the memory tables of the FPGA. An ASIC is an actual hardware implementation.

## Initial and always

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=12)\]

There are two separate ways of declaring a Verilog process. These are the **always** and the **initial** keywords. The **always** keyword indicates a free-running process. The **initial** keyword indicates a process executes exactly once. Both constructs begin execution at simulator time 0, and both execute until the end of the block. Once an **always** block has reached its end, it is rescheduled (again). It is a common misconception to believe that an initial block will execute before an **always** -block. In fact, it is better to think of the **initial**-block as a special-case of the **always**-block, one which terminates after it completes for the first time.

```
//Examples:
initial
  begin
    a = 1; // Assign a value to reg a at time 0
    #1; // Wait 1 time unit
    b = a; // Assign the value of reg a to reg b
  end
always @(a or b) // Any time a or b CHANGE, run the process
begin
  if (a)
    c = b;
  else
    d = ~b;
end // Done with this block, now return to the top (i.e. the @ event-control)
always @(posedge a)// Run whenever reg a has a low to high change
  a <= b;
```
These are the classic uses for these two keywords, but there are two significant additional uses. The most common of these is an **always** keyword without the **@(...)** sensitivity list. It is possible to use always as shown below:

```
always
  begin // Always begins executing at time 0 and NEVER stops
    clk = 0; // Set clk to 0
    #1; // Wait for 1 time unit
    clk = 1; // Set clk to 1
    #1; // Wait 1 time unit
  end // Keeps executing — so continue back at the top of the begin
```
The **always** keyword acts similar to the C language construct **while(1) {..}** in the sense that it will execute forever.

The other interesting exception is the use of the **initial** keyword with the addition of the **forever** keyword.

The example below is functionally identical to the **always** example above.

```
initial forever // Start at time 0 and repeat the begin/end forever
  begin
    clk = 0; // Set clk to 0
    #1; // Wait for 1 time unit
    clk = 1; // Set clk to 1
    #1; // Wait 1 time unit
  end
```
## Fork/join

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=13)\]

The **fork/join** pair are used by Verilog to create parallel processes. All statements (or blocks) between a fork/join pair begin execution simultaneously upon execution flow hitting the **fork**. Execution continues after the **join** upon completion of the longest running statement or block between the **fork** and **join**.

```
initial
  fork
    $write("A"); // Print char A
    $write("B"); // Print char B
    begin
      #1; // Wait 1 time unit
      $write("C"); // Print char C
    end
  join
```
The way the above is written, it is possible to have either the sequences "ABC" or "BAC" print out. The order of simulation between the first $write and the second $write depends on the simulator implementation, and may purposefully be randomized by the simulator. This allows the simulation to contain both accidental race conditions as well as intentional non-deterministic behavior.

Notice that VHDL cannot dynamically spawn multiple processes like Verilog.[\[8\]](https://en.wikipedia.org/wiki/Verilog#cite_note-8)

## Race conditions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=14)\]

The order of execution is not always guaranteed within Verilog. This can best be illustrated by a classic example. Consider the code snippet below:

```
initial
  a = 0;
initial
  b = a;
initial
  begin
    #1;
    $display("Value a=%d Value of b=%d",a,b);
  end
```
Depending on the order of execution of the initial blocks, it could be zero and zero, or alternately zero and some other arbitrary uninitialized value.  The `$display` statement will always execute after both assignment blocks have completed, due to the #1 delay.

## Operators

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=15)\]

Note: These operators are *not* shown in order of precedence.

| Operator type | Operator symbols | Operation performed | 
|---|---|---|
| Bitwise | \~ | Bitwise NOT (1's complement) | 
|  | & | Bitwise AND | 
|  | \| | Bitwise OR | 
|  | ^ | Bitwise XOR | 
|  | \~^ or ^\~ | Bitwise XNOR | 
| Logical | ! | NOT | 
|  | && | AND | 
|  | \|\| | OR | 
| Reduction | & | Reduction AND | 
|  | \~& | Reduction NAND | 
|  | \| | Reduction OR | 
|  | \~\| | Reduction NOR | 
|  | ^ | Reduction XOR | 
|  | \~^ or ^\~ | Reduction XNOR | 
| Arithmetic | + | Addition | 
|  | - | Subtraction | 
|  | - | 2's complement | 
|  | \* | Multiplication | 
|  | / | Division | 
|  | \*\* | Exponentiation (\*Verilog-2001) | 
| Relational | > | Greater than | 
|  | \< | Less than | 
|  | >= | Greater than or equal to | 
|  | \<= | Less than or equal to | 
|  | == | Logical equality (bit-value 1'bX is removed from comparison) | 
|  | != | Logical inequality (bit-value 1'bX is removed from comparison) | 
|  | === | 4-state logical equality (bit-value 1'bX is taken as literal) | 
|  | !== | 4-state logical inequality (bit-value 1'bX is taken as literal) | 
| Shift | >> | [Logical right shift](https://en.wikipedia.org/wiki/Logical_shift) | 
|  | \<\< | [Logical left shift](https://en.wikipedia.org/wiki/Logical_shift) | 
|  | >>> | [Arithmetic right shift](https://en.wikipedia.org/wiki/Arithmetic_shift) (\*Verilog-2001) | 
|  | \<\<\< | [Arithmetic left shift](https://en.wikipedia.org/wiki/Arithmetic_shift) (\*Verilog-2001) | 
| Concatenation | {, } | Concatenation | 
| Replication | {n{m}} | Replicate value m for n times | 
| Conditional | ? : | Conditional | 

## Four-valued logic

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=16)\]

The IEEE 1364 standard defines a [four-valued logic](https://en.wikipedia.org/wiki/Four-valued_logic) with four states: 0, 1, Z ([high impedance](https://en.wikipedia.org/wiki/High_impedance)), and X (unknown logic value). For the competing VHDL, a dedicated standard for multi-valued logic exists as [IEEE 1164](https://en.wikipedia.org/wiki/IEEE_1164) with nine levels.[\[9\]](https://en.wikipedia.org/wiki/Verilog#cite_note-9)

## System tasks

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=17)\]

System tasks are available to handle simple I/O and various design measurement functions during simulation. All system tasks are prefixed with **$** to distinguish them from user tasks and functions. This section presents a short list of the most frequently used tasks. It is by no means a comprehensive list.

- $display – Print to screen a line followed by an automatic newline.
- $write – Print to screen a line without the newline.
- $swrite – Print to variable a line without the newline.
- $sscanf – Read from variable a format-specified string. (\*Verilog-2001)
- $fopen – Open a handle to a file (read or write)
- $fdisplay – Print a line from a file followed by an automatic newline.
- $fwrite – Print to file a line without the newline.
- $fscanf – Read from file a format-specified string. (\*Verilog-2001)
- $fclose – Close and release an open file handle.
- $readmemh – Read hex file content into a memory array.
- $readmemb – Read binary file content into a memory array.
- $monitor – Print out all the listed variables when any change value.
- $time – Value of current simulation time.
- $dumpfile – Declare the VCD ([Value Change Dump](https://en.wikipedia.org/wiki/Value_change_dump)) format output file name.
- $dumpvars – Turn on and dump the variables.
- $dumpports – Turn on and dump the variables in Extended-VCD format.
- $random – Return a random value.

## Program Language Interface (PLI)

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=18)\]

The PLI provides a programmer with a mechanism to transfer control from Verilog to a program function written in C language. It is officially [deprecated](https://en.wikipedia.org/wiki/Deprecated) by IEEE Std 1364-2005 in favor of the newer [Verilog Procedural Interface](https://en.wikipedia.org/wiki/Verilog_Procedural_Interface), which completely replaces the PLI.

The PLI (now VPI) enables Verilog to cooperate with other programs written in the C language such as [test harnesses](https://en.wikipedia.org/wiki/Test_harness), [instruction set simulators](https://en.wikipedia.org/wiki/Instruction_set_simulator) of a [microcontroller](https://en.wikipedia.org/wiki/Microcontroller), [debuggers](https://en.wikipedia.org/wiki/Debugger), and so on. For example, it provides the C functions `tf_putlongp()`<sup>[\[10\]](https://en.wikipedia.org/wiki/Verilog#cite_note-10)</sup> and `tf_getlongp()`<sup>[\[11\]](https://en.wikipedia.org/wiki/Verilog#cite_note-11)</sup> which are used to write and read the 64-bit integer argument of the current Verilog task or function, respectively. For 32-bit integers, `tf_putp()`<sup>[\[12\]](https://en.wikipedia.org/wiki/Verilog#cite_note-12)</sup> and `tf_getp()`<sup>[\[13\]](https://en.wikipedia.org/wiki/Verilog#cite_note-13)</sup> are used.

## Simulation software

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=19)\]

For information on Verilog simulators, see the [list of Verilog simulators](https://en.wikipedia.org/wiki/List_of_Verilog_simulators).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=20)\]

### Additional material

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=21)\]

- [List of HDL simulators](https://en.wikipedia.org/wiki/List_of_HDL_simulators)
- [Rosetta-lang](https://en.wikipedia.org/wiki/Rosetta-lang) – System-level specification language
- [SystemVerilog Direct Programming Interface (DPI)](https://en.wikipedia.org/wiki/SystemVerilog_DPI) – Hardware description language API
- [Verilog Procedural Interface](https://en.wikipedia.org/wiki/Verilog_Procedural_Interface) – Software interface between C and Verilog (VPI)
- [Waveform viewer](https://en.wikipedia.org/wiki/Waveform_viewer)

### Similar languages

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=22)\]

- [VHDL](https://en.wikipedia.org/wiki/VHDL) – Hardware description language, the main competitor to Verilog and SystemVerilog.
- [Verilog-A](https://en.wikipedia.org/wiki/Verilog-A) – Modeling language for analog circuits and
- [Verilog-AMS](https://en.wikipedia.org/wiki/Verilog-AMS) – Hardware description language building on Verilog for mixed-signal integrated circuit
- [SystemVerilog](https://en.wikipedia.org/wiki/SystemVerilog) – Hardware description and hardware verification language
- [SystemC](https://en.wikipedia.org/wiki/SystemC) – C++ extensions for simulating embedded systems providing [HDL](https://en.wikipedia.org/wiki/Hardware_description_language) event-driven semantics
- [e (verification language)](<https://en.wikipedia.org/wiki/E_(verification_language)>) – Hardware verification language
- [Property Specification Language](https://en.wikipedia.org/wiki/Property_Specification_Language) – Temporal logic
- [Chisel](<https://en.wikipedia.org/wiki/Chisel_(programming_language)>) – Open-source hardware description language (HDL) built on top of Scala

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=23)\]

1. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-1) Nielsen AA, Der BS, Shin J, Vaidyanathan P, Paralanov V, Strychalski EA, Ross D, Densmore D, Voigt CA (2016). ["Genetic circuit design automation"](https://doi.org/10.1126%2Fscience.aac7341). *Science*. **352** (6281) aac7341. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1126/science.aac7341](https://doi.org/10.1126%2Fscience.aac7341). [PMID](<https://en.wikipedia.org/wiki/PMID_(identifier)>) [27034378](https://pubmed.ncbi.nlm.nih.gov/27034378).
2. [1](https://en.wikipedia.org/wiki/Verilog#cite_ref-IEEE2023_2-0) [2](https://en.wikipedia.org/wiki/Verilog#cite_ref-IEEE2023_2-1) [IEEE 1800-2023, IEEE Approved Draft Standard for SystemVerilog--Unified Hardware Design, Specification, and Verification Language](https://standards.ieee.org/ieee/1800/7743/), [IEEE](https://en.wikipedia.org/wiki/IEEE), 2023
3. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-3) ["Verilog's inventor nabs EDA's Kaufman award"](http://www.eetimes.com/document.asp?doc_id=1157349). *EE Times*. 7 November 2005.
4. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-4) Huang, Chi-Lai; Su, S.Y.H. "Approaches for Computer-Aided Logic System Design Using Hardware Description Language". *Proceedings of International Computer Symposium 1980, Taipei, Taiwan, December 1980*. pp. 772–79O. [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [696254754](https://search.worldcat.org/oclc/696254754).
5. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-5) Golson, Steve (22 April 2013). ["Oral History of Philip Raymond "Phil" Moorby"](https://archive.computerhistory.org/resources/access/text/2013/11/102746653-05-01-acc.pdf) (PDF). Computer History Museum. pp. 23–25. Retrieved 12 March 2015.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: url-status ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_url-status))
6. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-6) [IEEE 1800-2012](https://standards.ieee.org/ieee/1800/4934/), [IEEE](https://en.wikipedia.org/wiki/IEEE), 2012
7. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-7) [IEEE 1800-2017](https://standards.ieee.org/ieee/1800/6700/), [IEEE](https://en.wikipedia.org/wiki/IEEE), 2017
8. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-8) Cummings, Clifford E. (2003). ["SystemVerilog – Is This The Merging of Verilog & VHDL?"](https://www.sunburst-design.com/papers/CummingsSNUG2003Boston_SystemVerilog_VHDL.pdf) (PDF). SNUG Boston 2003.
9. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-9) Miller, D. Michael; Thornton, Mitchell A. (2008). *Multiple valued logic: concepts and representations*. Synthesis Lectures on Digital Circuits and Systems. Vol. 12. Morgan & Claypool. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-59829-190-2](https://en.wikipedia.org/wiki/Special:BookSources/978-1-59829-190-2).
10. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-10) ["IEEE Standard Verilog® Hardware Description Language"](https://perso.telecom-paristech.fr/guilley/ENS/20171205/TP/tp_syn/doc/IEEE_verilogHDL_1364-2001.pdf#page=652) (PDF). p. 652(25.38). Retrieved 12 November 2023.
11. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-11) ["IEEE Standard Verilog® Hardware Description Language"](https://perso.telecom-paristech.fr/guilley/ENS/20171205/TP/tp_syn/doc/IEEE_verilogHDL_1364-2001.pdf#page=628) (PDF). p. 628(25.28). Retrieved 12 November 2023.
12. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-12) ["IEEE Standard Verilog® Hardware Description Language"](https://perso.telecom-paristech.fr/guilley/ENS/20171205/TP/tp_syn/doc/IEEE_verilogHDL_1364-2001.pdf#page=653) (PDF). p. 653(25.39). Retrieved 25 November 2023.
13. [↑](https://en.wikipedia.org/wiki/Verilog#cite_ref-13) ["IEEE Standard Verilog® Hardware Description Language"](https://perso.telecom-paristech.fr/guilley/ENS/20171205/TP/tp_syn/doc/IEEE_verilogHDL_1364-2001.pdf#page=631) (PDF). p. 631(25.21). Retrieved 25 November 2023.

- Notes

- *IEEE Standard for Verilog Hardware Description Language*. 2006. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/IEEESTD.2006.99495](https://doi.org/10.1109%2FIEEESTD.2006.99495). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7381-4850-4](https://en.wikipedia.org/wiki/Special:BookSources/0-7381-4850-4).
- *IEEE Standard Verilog Hardware Description Language*. 2001. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/IEEESTD.2001.93352](https://doi.org/10.1109%2FIEEESTD.2001.93352). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7381-2826-0](https://en.wikipedia.org/wiki/Special:BookSources/0-7381-2826-0).
- *IEC 61691-4 Ed.1 (IEEE STD 1364(TM)-2001): Behavioural Languages - Part 4: Verilog(C) Hardware Description Language*. 2004. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/IEEESTD.2004.95753](https://doi.org/10.1109%2FIEEESTD.2004.95753). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [2-8318-7675-3](https://en.wikipedia.org/wiki/Special:BookSources/2-8318-7675-3).
- *IEEE Standard Hardware Description Language Based on the Verilog(R) Hardware Description Language*. 1996. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/IEEESTD.1996.81542](https://doi.org/10.1109%2FIEEESTD.1996.81542). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7381-3065-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7381-3065-1).
- Thomas, Donald E.; Moorby, Phillip R. (2013). [*The Verilog® Hardware Description Language*](https://books.google.com/books?id=kGDaBwAAQBAJ&pg=PR2) (3rd ed.). Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1475724646](https://en.wikipedia.org/wiki/Special:BookSources/978-1475724646).
- [Cornell ECE576 Course illustrating synthesis constructs](https://web.archive.org/web/20060908233109/http://instruct1.cit.cornell.edu/courses/ece576/Verilog/coding_and_synthesis_with_verilog.pdf)
- Bergeron, Janick (2012). [*Writing Testbenches: Functional Verification of HDL Models*](https://books.google.com/books?id=Zi_jBwAAQBAJ&pg=PR1) (2nd ed.). Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4615-0302-6](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4615-0302-6). (The HDL Testbench Bible)

## External links

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=24)\]

***[Programmable Logic/Verilog](https://en.wikibooks.org/wiki/Programmable%20Logic/Verilog)***

### Standards development

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=25)\]

- "IEEE Standard for Verilog Hardware Description Language". *IEEE STD 1364-2005 (Revision of IEEE STD 1364-2001)*: 1–590. April 2006. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/IEEESTD.2006.99495](https://doi.org/10.1109%2FIEEESTD.2006.99495). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7381-4851-9](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7381-4851-9).`{{`[cite journal](https://en.wikipedia.org/wiki/Template:Cite_journal)}}
:  CS1 maint: periodical has ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_periodical_has_ISBN)) – The official standard for Verilog 2005 (not free).
- [IEEE P1364](https://www.verilog.com/IEEEVerilog.html) – working group for Verilog (inactive)
- [IEEE P1800](http://www.eda.org/sv-ieee1800/). [Archived](https://web.archive.org/web/20160312071731/http://www.eda.org/sv-ieee1800/) 12 March 2016 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) – Working group for SystemVerilog (replaces above).
- [Verilog syntax](https://www.verilog.com/VerilogBNF.html) – A 1995 description of the syntax in [Backus-Naur form](https://en.wikipedia.org/wiki/Backus-Naur_form). This predates the IEEE-1364 standard.

### Language extensions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Verilog&action=edit&section=26)\]

- [Verilog AUTOs](https://www.veripool.org/verilog-mode) — an open-source meta-comment used by industry IP to simplify maintaining Verilog code
