---
source_url: https://en.wikipedia.org/wiki/Telegrapher%27s_equations
ingested: 2026-12-28
kind: web-capture
title: "Telegrapher's equations"
sha256: 07cb89a935504f285f5d369f722695950cb4e0fb91972851d7b3ef0290cc2326
---
# Telegrapher's equations


The **telegrapher's equations** (or **telegraph equations**) are a set of two coupled, linear [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations) that model [voltage](https://en.wikipedia.org/wiki/Voltage) and [current](https://en.wikipedia.org/wiki/Electric_current) along a linear electrical [transmission line](https://en.wikipedia.org/wiki/Transmission_line). The equations are important because they allow transmission lines to be analyzed using [circuit theory](https://en.wikipedia.org/wiki/Circuit_theory).<sup>[\[1\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Hayt_1989-1)</sup> The equations and their solutions are applicable from 0 Hz (i.e. [direct current](https://en.wikipedia.org/wiki/Direct_current)) to frequencies at which the transmission line structure can support higher order [non-TEM modes](https://en.wikipedia.org/wiki/Transverse_mode).[\[2\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Johnson-Graham-2003-2)<sup>: 282–286</sup>  The equations can be expressed in both the [time domain](https://en.wikipedia.org/wiki/Time_domain) and the [frequency domain](https://en.wikipedia.org/wiki/Frequency_domain). In the time domain the independent variables are distance and time. In the frequency domain the independent variables are distance  and either [frequency](https://en.wikipedia.org/wiki/Frequency), , or [complex frequency](https://en.wikipedia.org/wiki/Complex_frequency), . The frequency domain variables can be taken as the [Laplace transform](https://en.wikipedia.org/wiki/Laplace_transform) or [Fourier transform](https://en.wikipedia.org/wiki/Fourier_transform) of the time domain variables or they can be taken to be [phasors](https://en.wikipedia.org/wiki/Phasors) in which case the frequency domain equations can be reduced to ordinary differential equations of distance. An advantage of the frequency domain approach is that [differential operators](https://en.wikipedia.org/wiki/Differential_operator) in the time domain become algebraic operations in frequency domain.

The equations come from [Oliver Heaviside](https://en.wikipedia.org/wiki/Oliver_Heaviside) who developed the [transmission line model](https://en.wikipedia.org/wiki/Transmission_line_model) starting with an August 1876 paper, *On the Extra Current*.<sup>[\[3\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Hunt-2005-3)</sup> The model demonstrates that the [electromagnetic waves](https://en.wikipedia.org/wiki/Electromagnetic_waves) can be reflected on the wire, and that wave patterns can form along the line. Originally developed to describe [telegraph](https://en.wikipedia.org/wiki/Telegraph) wires, the theory can also be applied to [radio frequency](https://en.wikipedia.org/wiki/Radio_frequency) [conductors](<https://en.wikipedia.org/wiki/Conductor_(material)>), audio frequency (such as [telephone lines](https://en.wikipedia.org/wiki/Telephone_lines)), low frequency (such as power lines), and pulses of direct current.

## Distributed components

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=1)\]

The telegrapher's equations result from [circuit theory](<https://en.wikipedia.org/wiki/Network_analysis_(electrical_circuits)>). In a more practical approach, one assumes that the [conductors](<https://en.wikipedia.org/wiki/Conductor_(electricity)>) are composed of an infinite series of [two-port](https://en.wikipedia.org/wiki/Two-port_network) elementary components, each representing an [infinitesimally](https://en.wikipedia.org/wiki/Infinitesimal) short segment of the transmission line:[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)

- The distributed [resistance](https://en.wikipedia.org/wiki/Electrical_resistance_and_conductance) of the conductors is represented by a series resistor (expressed in [ohms](https://en.wikipedia.org/wiki/Ohm) per unit length). In practical conductors, at higher frequencies,  increases approximately proportional to the square root of frequency due to the [skin effect](https://en.wikipedia.org/wiki/Skin_effect).
- The distributed [inductance](https://en.wikipedia.org/wiki/Inductance) (due to the [magnetic field](https://en.wikipedia.org/wiki/Magnetic_field) around the wires, [self-inductance](https://en.wikipedia.org/wiki/Self-inductance), etc.) is represented by a series [inductor](https://en.wikipedia.org/wiki/Inductor) ([henries](https://en.wikipedia.org/wiki/Henries) per unit length).
- The [capacitance](https://en.wikipedia.org/wiki/Capacitance) between the two conductors is represented by a [shunt](<https://en.wikipedia.org/wiki/Shunt_(electrical)>) [capacitor](https://en.wikipedia.org/wiki/Capacitor) ([farads](https://en.wikipedia.org/wiki/Farad) per unit length).
- The [conductance](https://en.wikipedia.org/wiki/Electrical_resistance_and_conductance) of the dielectric material separating the two conductors is represented by a shunt resistor between the signal wire and the return wire ([siemens](<https://en.wikipedia.org/wiki/Siemens_(unit)>) per unit length). This resistor in the model has a resistance of .  accounts for both bulk [conductivity](https://en.wikipedia.org/wiki/Electrical_resistivity_and_conductivity) of the dielectric and [dielectric loss](https://en.wikipedia.org/wiki/Dielectric_loss). If the dielectric is an ideal vacuum, then .

The model consists of an *infinite series* of the infinitesimal elements shown in the figure, and the values of the components are specified *per unit length*, so the picture of the component can be misleading. An alternative notation is to use , , , and  to emphasize that the values are derivatives with respect to length, and that the units of measure combine correctly. These quantities can also be known as the [primary line constants](https://en.wikipedia.org/wiki/Primary_line_constants) to distinguish from the secondary line constants derived from them, these being the [characteristic impedance](https://en.wikipedia.org/wiki/Characteristic_impedance), the [propagation constant](https://en.wikipedia.org/wiki/Propagation_constant), [attenuation constant](https://en.wikipedia.org/wiki/Attenuation_constant) and [phase constant](https://en.wikipedia.org/wiki/Phase_constant). All these constants are constant with respect to time, voltage and current. They may be non-constant functions of frequency.

### Role of different components

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=2)\]

The role of the different components can be visualized based on the animation at right.

- Inductance L
  The inductance couples current to energy stored in the magnetic field. It makes it look like the current has [inertia](https://en.wikipedia.org/wiki/Inertia) –  i.e. with a large inductance, it is difficult to increase or decrease the current flow at any given point. Large inductance L makes the wave move more slowly, just as waves travel more slowly down a heavy rope than a light string. Large inductance also *increases* the line's [surge impedance](https://en.wikipedia.org/wiki/Surge_impedance) (*more* voltage needed to push the same [AC](https://en.wikipedia.org/wiki/Alternating_current) current through the line).
- Capacitance C
  The capacitance couples voltage to the energy stored in the electric field. It controls how much the bunched-up electrons within each conductor repel, attract, or divert the electrons in the *other* conductor. By deflecting some of these bunched up electrons, the speed of the wave and its strength (voltage) are both reduced. With a larger capacitance, C, there is less repulsion, because the *other* line (which always has the opposite charge) partly cancels out these repulsive forces *within* each conductor. Larger capacitance equals weaker [restoring forces](https://en.wikipedia.org/wiki/Restoring_force), making the wave move slightly slower, and also gives the transmission line a *lower* [surge impedance](https://en.wikipedia.org/wiki/Surge_impedance) (*less* voltage needed to push the same AC current through the line).
- Resistance R
  Resistance corresponds to resistance interior to the two lines, combined. That resistance R couples current to [ohmic losses](https://en.wikipedia.org/wiki/Joule_heating) that [drop](https://en.wikipedia.org/wiki/Voltage_drop) a little of the voltage along the line as heat deposited into the conductor, leaving the current unchanged. Generally, the line resistance is very low, compared to inductive [reactance](https://en.wikipedia.org/wiki/Electrical_reactance) ωL at radio frequencies, and for simplicity is treated as if it were zero, with any voltage dissipation or wire heating accounted for as corrections to the "lossless line" calculation, or just ignored.
- Conductance G
  Conductance between the lines represents how well current can "leak" from one line to the other. Conductance couples voltage to [dielectric loss](https://en.wikipedia.org/wiki/Dielectric_loss) deposited as heat into whatever serves as insulation between the two conductors. G reduces propagating current by [shunting](<https://en.wikipedia.org/wiki/Shunt_(electrical)>) it between the conductors. Generally, wire insulation (including air) is quite good, and the conductance is almost nothing compared to the capacitive [susceptance](https://en.wikipedia.org/wiki/Susceptance) ωC, and for simplicity is treated as if it were zero.

All four parameters L, C, R, and G depend on the material used to build the cable or feedline. All four change with frequency: R and G tend to increase for higher frequencies; L and C tend to drop as the frequency goes up. The figure at right shows a lossless transmission line, where both R and G are zero, which is the simplest and by far most common form of the telegrapher's equations used, but slightly unrealistic (especially regarding R).

### Values of primary parameters for telephone cable

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=3)\]

| Representative parameter data for 24  gauge  telephone polyethylene insulated cable (PIC) at 70 °F (294 K) \[5\] |  |  |  |  |  |  |  |  | 
|---|---|---|---|---|---|---|---|---|
| Frequency ( [Hz](https://en.wikipedia.org/wiki/Hertz)) | R |  | L |  | G |  | C |  | 
|---|---|---|---|---|---|---|---|---|
|  |  [Ω](<https://en.wikipedia.org/wiki/Ohm_(unit)>)/km |  [Ω](<https://en.wikipedia.org/wiki/Ohm_(unit)>)/1000 [ft](<https://en.wikipedia.org/wiki/Foot_(unit)>) |  [μH](<https://en.wikipedia.org/wiki/Henry_(unit)>)/km |  [μH](<https://en.wikipedia.org/wiki/Henry_(unit)>)/1000 ft |  [μS](<https://en.wikipedia.org/wiki/Siemens_(unit)>)/km |  [μS](<https://en.wikipedia.org/wiki/Siemens_(unit)>)/1000 ft |  [nF](https://en.wikipedia.org/wiki/Farad)/km |  [nF](https://en.wikipedia.org/wiki/Farad)/1000 ft | 
| 1 Hz | 172.24 | 52.50 | 612.9 | 186.8 | 0.000 | 0.000 | 51.57 | 15.72 | 
| 1 kHz | 172.28 | 52.51 | 612.5 | 186.7 | 0.072 | 0.022 | 51.57 | 15.72 | 
| 10 kHz | 172.70 | 52.64 | 609.9 | 185.9 | 0.531 | 0.162 | 51.57 | 15.72 | 
| 100 kHz | 191.63 | 58.41 | 580.7 | 177.0 | 3.327 | 1.197 | 51.57 | 15.72 | 
| 1 MHz | 463.59 | 141.30 | 506.2 | 154.3 | 29.111 | 8.873 | 51.57 | 15.72 | 
| 2 MHz | 643.14 | 196.03 | 486.2 | 148.2 | 53.205 | 16.217 | 51.57 | 15.72 | 
| 5 MHz | 999.41 | 304.62 | 467.5 | 142.5 | 118.074 | 35.989 | 51.57 | 15.72 | 

The variation of R and L is mainly due to [skin effect](https://en.wikipedia.org/wiki/Skin_effect) and [proximity effect](<https://en.wikipedia.org/wiki/Proximity_effect_(electromagnetism)>). The constancy of the capacitance is a consequence of intentional design.

The variation of G can be inferred from a statement by [Frederick Terman](https://en.wikipedia.org/wiki/Frederick_Terman):<sup>[\[6\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Terman-1943-6)</sup> "The power factor ... tends to be independent of frequency, since the fraction of energy lost during each cycle ... is substantially independent of the number of cycles per second over wide frequency ranges."

A function of the form
with  close to 1.0 would fit Terman's statement. Walter Chen gives an equation of similar form.<sup>[\[7\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Chen-2004-p26-7)</sup> Where  is conductivity as a function of frequency; and , , and  are all real constants.

Usually the resistive losses () grow proportionately to  and dielectric losses grow proportionately to  with , so at a high enough frequency, dielectric losses will exceed resistive losses. In practice, before that point is reached, a transmission line with a better dielectric is used. In long distance rigid [coaxial cable](https://en.wikipedia.org/wiki/Coaxial_cable), to get very low dielectric losses, the solid dielectric may be replaced by air with plastic spacers at intervals to keep the center conductor on axis.

## The equation

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=4)\]

### Time domain

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=5)\]

The telegrapher's equations in the time domain are:[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)

They can be combined to get two partial differential equations, each with only one dependent variable, either  or :

Except for the dependent variable ( or ) the formulas are identical.

### Frequency domain

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=6)\]

The telegrapher's equations in the frequency domain are developed in similar forms:[\[8\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Kraus_1984-8)[\[1\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Hayt_1989-1)[\[9\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Marshall_1987-9)<sup>: 59–378</sup> [\[10\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Sadiku_1989-10)<sup>: 497–505</sup> [\[11\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Harrington_1961-11)[\[12\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Karakash_1950-12)<sup>[\[13\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Metzger_1969-13)</sup>
Here,  and  are [phasors](https://en.wikipedia.org/wiki/Phasors), with the subscript  indicating the possible frequency-dependence of the parameters.

The first equation means that , the propagating voltage at point , is decreased by the voltage loss produced by , the current at that point passing through the series [impedance](https://en.wikipedia.org/wiki/Electrical_impedance) . The second equation means that , the propagating current at point , is decreased by the current loss produced by , the voltage at that point appearing across the shunt [admittance](https://en.wikipedia.org/wiki/Admittance) .

These equations may be combined to produce two uncoupled second-order [ordinary differential equations](https://en.wikipedia.org/wiki/Ordinary_differential_equations)
with
where  is called the [attenuation constant](https://en.wikipedia.org/wiki/Attenuation_constant) and  is called the [phase constant](https://en.wikipedia.org/wiki/Phase_constant).[\[1\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Hayt_1989-1)<sup>: 385</sup> 

Working in the frequency domain has the benefit of dealing with both [steady state](https://en.wikipedia.org/wiki/Steady_state) and [transient](https://en.wikipedia.org/wiki/Transient_state) problems in a similar fashion.<sup>[\[14\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Miano-14)</sup> In case of the latter the frequency  becomes a [continuous variable](https://en.wikipedia.org/wiki/Continuous_variable); a solution can be obtained by first solving the above ([homogeneous](https://en.wikipedia.org/wiki/Ordinary_differential_equation#homogeneous)) second-order ODEs and then applying the [Fourier inversion theorem](https://en.wikipedia.org/wiki/Fourier_inversion_theorem).[\[15\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-15)

#### Homogeneous solutions

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=7)\]

Each of the preceding differential equations have two [homogeneous solutions](https://en.wikipedia.org/wiki/Homogeneous_differential_equation) in an infinite transmission line.

For the voltage equation

For the current equation

The negative sign in the previous equation indicates that the current in the reverse wave is traveling in the opposite direction.

Note: where the following symbol definitions hold:

| Symbol definitions |  | 
|---|---|
| Symbol | Definition | 
|---|---|
|  | point at which the values of the forward waves are known | 
|  | point at which the values of the reverse waves are known | 
|  | value of the total voltage at point x | 
|  | value of the forward voltage wave at point x | 
|  | value of the reverse voltage wave at point x | 
|  | value of the forward voltage wave at point a displaced from x | 
|  | value of the reverse voltage wave at point b displaced from x | 
|  | value of the total current at point x | 
|  | value of the forward current wave at point x | 
|  | value of the reverse current wave at point x | 
|  | value of the forward current wave at point a displaced from x | 
|  | value of the reverse current wave at point b displaced from x | 
|  | [characteristic impedance](https://en.wikipedia.org/wiki/Characteristic_impedance) | 
|  | [propagation constant](https://en.wikipedia.org/wiki/Propagation_constant) | 

#### Finite length

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=8)\]

Johnson gives the following solution,[\[2\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Johnson-Graham-2003-2)<sup>: 739–741</sup> 
where , and  is the length of the transmission line.

In the special case where all the impedances are equal, , the solution reduces to .

## Lossless transmission

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=9)\]

When  and , wire resistance and insulation conductance can be neglected, and the transmission line is considered as an ideal lossless structure. In this case, the model depends only on the  and  elements. The telegrapher's equations then describe the relationship between the voltage  and the current  along the transmission line, each of which is a function of position  and time :
The equations themselves consist of a pair of coupled, first-order, [partial differential equations](https://en.wikipedia.org/wiki/Partial_differential_equations). The first equation shows that the induced voltage is related to the time rate-of-change of the current through the cable inductance, while the second shows, similarly, that the current drawn by the cable capacitance is related to the time rate-of-change of the voltage.[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)

These equations may be combined to form two [wave equations](https://en.wikipedia.org/wiki/Wave_equation), one for voltage , the other for current :<sup>[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)</sup>
where  is the [propagation speed](https://en.wikipedia.org/wiki/Wave#Wave_velocity) of waves traveling through the transmission line. For transmission lines made of parallel perfect conductors with vacuum between them, this speed is equal to the [speed of light](https://en.wikipedia.org/wiki/Speed_of_light).

### Lossless sinusoidal steady-state

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=10)\]

In the case of [sinusoidal](https://en.wikipedia.org/wiki/Sine_wave) [steady-state](https://en.wikipedia.org/wiki/Steady-state) (i.e., when a pure sinusoidal voltage is applied and [transients](https://en.wikipedia.org/wiki/Transient_state) have ceased) the [angular frequency](https://en.wikipedia.org/wiki/Angular_frequency)  is fixed and the voltage and current take the form of single-tone sine waves:<sup>[\[16\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-r208-16)</sup>
In this case, the telegrapher's equations reduce to[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)

Likewise, the wave equations reduce to one-dimensional [Helmholtz equations](https://en.wikipedia.org/wiki/Helmholtz_equation)<sup>[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)</sup>
where k is the [wave number](https://en.wikipedia.org/wiki/Wave_number):
In the lossless case, it is possible to show that
and
where in this special case,  is a real quantity that may depend on frequency and  is the *[characteristic impedance](https://en.wikipedia.org/wiki/Characteristic_impedance)* of the transmission line, which, for a lossless line is given by[\[4\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-rb-4)<sup>: 48</sup> 
and  and  are arbitrary constants of integration, which are determined by the two [boundary conditions](https://en.wikipedia.org/wiki/Boundary_condition) (one for each end of the transmission line).

This impedance does not change along the length of the line since  and  are constant at any point on the line, provided that the cross-sectional geometry of the line remains constant.

### Loss-free case, general solution

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=11)\]

In the loss-free case , the general solution of the wave equation for the voltage is the sum of a forward traveling wave and a backward traveling wave: where

-  and  can be *any* two [analytic functions](https://en.wikipedia.org/wiki/Analytic_function), and
-  is the waveform's [propagation speed](https://en.wikipedia.org/wiki/Propagation_speed) (also known as *[phase velocity](https://en.wikipedia.org/wiki/Phase_velocity)*).

Here,  represents the amplitude profile of a wave traveling from left to right – in a positive  direction – whilst  represents the amplitude profile of a wave traveling from right to left. It can be seen that the instantaneous voltage at any point  on the line is the sum of the voltages due to both waves.

Using the current  and voltage  relations given by the telegrapher's equations, we can write

## Lossy transmission line

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=12)\]

When the loss elements and are too substantial to ignore, the differential equations describing the elementary segment of line are

By differentiating both equations with respect to , and some algebra, we obtain a pair of [damped](https://en.wikipedia.org/wiki/Damped), [dispersive](https://en.wikipedia.org/wiki/Dispersion_relation) [hyperbolic partial differential equations](https://en.wikipedia.org/wiki/Hyperbolic_partial_differential_equation) each involving only one unknown:[\[17\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-pn-17)

These equations resemble the homogeneous wave equation with extra terms in  and  and their first derivatives. These extra terms cause the signal to decay and spread out with time and distance. If the transmission line is only slightly lossy  and ), signal strength will decay over distance as  where .[\[18\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Miano-Maffucci-2001-18)

## Solutions of the telegrapher's equations as circuit components

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=13)\]

The solutions of the telegrapher's equations can be inserted directly into a circuit as components. The circuit in the figure implements the solutions of the telegrapher's equations.<sup>[\[19\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-McCammon-2010-19)</sup> These are not unique, other equivalent circuits are possible.

The solution of the telegrapher's equations can be expressed as an [ABCD two-port network](https://en.wikipedia.org/wiki/Two-port_network#ABCD-parameters) with the following defining equations[\[12\]](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_note-Karakash_1950-12)<sup>: 5–14, 44</sup> 
where
and
just as in the preceding sections. The line parameters R<sub>ω</sub>, L<sub>ω</sub>, G<sub>ω</sub>, and C<sub>ω</sub> are subscripted by ω to emphasize that they could be functions of frequency.

The ABCD type two-port gives and as functions of and . The voltage and current relations are symmetrical: Both of the equations shown above, when solved for and as functions of and yield exactly the same relations, merely with subscripts "1" and "2" reversed, and the terms' signs made negative ("1"→"2" direction is reversed "1"←"2", hence the sign change).

Every two-wire or balanced transmission line has an implicit (or in some cases explicit) third wire which is called the *shield*, sheath, common, earth, or ground. So every two-wire balanced transmission line has two modes which are nominally called the *differential mode* and *common mode*. The circuit shown in the bottom diagram only can model the differential mode.

In the top circuit, the voltage doublers, the difference amplifiers, and impedances  account for the interaction of the transmission line with the external circuit. This circuit is a useful equivalent for an [unbalanced transmission line](https://en.wikipedia.org/wiki/Unbalanced_line) like a [coaxial cable](https://en.wikipedia.org/wiki/Coaxial_cable).

## See also

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=14)\]

- [Complex power](https://en.wikipedia.org/wiki/Complex_power)
- [Law of squares](https://en.wikipedia.org/wiki/Law_of_squares), [Lord Kelvin's](https://en.wikipedia.org/wiki/William_Thomson,_Lord_Kelvin) preliminary work on this subject
- [LC circuit](https://en.wikipedia.org/wiki/LC_circuit)
- [Reflections of signals on conducting lines](https://en.wikipedia.org/wiki/Reflections_of_signals_on_conducting_lines)
- [RLC circuit](https://en.wikipedia.org/wiki/RLC_circuit)
- [Smith chart](https://en.wikipedia.org/wiki/Smith_chart)

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Telegrapher%27s_equations&action=edit&section=15)\]

1. [1](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Hayt_1989_1-0) [2](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Hayt_1989_1-1) [3](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Hayt_1989_1-2) Hayt, William H. (1989). [*Engineering Electromagnetics*](https://archive.org/details/engineeringelect5thhayt) (5th ed.). McGraw-Hill. pp. 381–392. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0070274061](https://en.wikipedia.org/wiki/Special:BookSources/0070274061) – via [Internet Archive](https://en.wikipedia.org/wiki/Internet_Archive).
2. [1](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Johnson-Graham-2003_2-0) [2](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Johnson-Graham-2003_2-1) Johnson, Howard; Graham, Martin (2003). *High Speed Signal Propagation* (1st ed.). Prentice-Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-084408-X](https://en.wikipedia.org/wiki/Special:BookSources/0-13-084408-X).
3. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Hunt-2005_3-0) Hunt, Bruce J. (2005). *The Maxwellians*. Ithaca, NY, USA: [Cornell University Press](https://en.wikipedia.org/wiki/Cornell_University_Press). pp. 66–67. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-80148234-8](https://en.wikipedia.org/wiki/Special:BookSources/0-80148234-8).
4. [1](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-0) [2](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-1) [3](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-2) [4](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-3) [5](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-4) [6](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-5) [7](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-rb_4-6) Brown, Robert; Sharpe, Robert; Hughes, William; Post, Robert (1973). *Lines, Waves, and Antennas: The Transmission of Electric Energy*. John Wiley & Sons, Inc. pp. 13–14, 30. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [047106677-X](https://en.wikipedia.org/wiki/Special:BookSources/047106677-X).
5. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Reeve-1995_5-0) Reeve, Whitman D. (1995). [*Subscriber Loop Signaling and Transmission Handbook*](https://archive.org/details/subscriberloopsi00reev). [IEEE Press](https://en.wikipedia.org/wiki/IEEE_Press). p. 558. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7803-0440-3](https://en.wikipedia.org/wiki/Special:BookSources/0-7803-0440-3).
6. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Terman-1943_6-0) Terman, Frederick Emmons (1943). *Radio Engineers' Handbook* (1st ed.). [McGraw-Hill](https://en.wikipedia.org/wiki/McGraw-Hill). p. 112.
7. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Chen-2004-p26_7-0) Chen, Walter Y. (2004). *Home Networking Basics*. [Prentice Hall](https://en.wikipedia.org/wiki/Prentice_Hall). p. 26. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-016511-5](https://en.wikipedia.org/wiki/Special:BookSources/0-13-016511-5).
8. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Kraus_1984_8-0) [Kraus, John D.](https://en.wikipedia.org/wiki/John_Kraus) (1984). *Electromagnetics* (3rd ed.). McGraw-Hill. pp. 380–419. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-035423-5](https://en.wikipedia.org/wiki/Special:BookSources/0-07-035423-5).
9. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Marshall_1987_9-0) Marshall, Stanley V.; Skitek, Gabriel G. (1987). *Electromagnetic Concepts and Applications* (2nd ed.). Prentice-Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-249004-8](https://en.wikipedia.org/wiki/Special:BookSources/0-13-249004-8).
10. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Sadiku_1989_10-0) Sadiku, Matthew N. O. (1989). *Elements of Electromagnetics* (1st ed.). Saunders College Publishing. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-03-013484-6](https://en.wikipedia.org/wiki/Special:BookSources/0-03-013484-6).
11. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Harrington_1961_11-0) Harrington, Roger F. (1961). *Time-Harmonic Electromagnetic Fields* (1st ed.). McGraw-Hill. pp. 61–65. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-026745-6](https://en.wikipedia.org/wiki/Special:BookSources/0-07-026745-6). `{{`[cite book](https://en.wikipedia.org/wiki/Template:Cite_book)}}
: ISBN / Date incompatibility ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#invalid_isbn_date))
12. [1](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Karakash_1950_12-0) [2](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Karakash_1950_12-1) Karakash, John J. (1950). *Transmission lines and Filter Networks* (1st ed.). Macmillan. pp. 5–14.
13. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Metzger_1969_13-0) Metzger, Georges; Vabre, Jean-Paul (1969). *Transmission Lines with Pulse Excitation* (1st ed.). Academic Press. pp. 1–10. [LCCN](<https://en.wikipedia.org/wiki/LCCN_(identifier)>) [69-18342](https://lccn.loc.gov/69-18342).
14. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Miano_14-0) Miano, Giovanni; Maffucci, Antonio (2001). *Transmission Lines and Lumped Circuits*. San Diego: Academic Press. pp. 23–26, 132. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-12-189710-9](https://en.wikipedia.org/wiki/Special:BookSources/0-12-189710-9).
15. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-15) Noble, Ben (1958). *Methods Based on the Wiener-Hopf Technique for the Solution of Partial Differential Equations*. New York, N.Y: Taylor & Francis US. pp. 27–28, 97. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-8284-0332-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-8284-0332-0). `{{`[cite book](https://en.wikipedia.org/wiki/Template:Cite_book)}}
: ISBN / Date incompatibility ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#invalid_isbn_date))
16. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-r208_16-0) Mooijweer, H. (1971). *Microwave Techniques*. London: Macmillan Education UK. pp. 74–77. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-1-349-01065-3](https://doi.org/10.1007%2F978-1-349-01065-3). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-349-01067-7](https://en.wikipedia.org/wiki/Special:BookSources/978-1-349-01067-7).
17. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-pn_17-0) Nahin, Paul (2020). *Hot Molecules, Cold Electrons: From the Mathematics of Heat to the Development of the Trans-Atlantic Telegraph Cable*. Princeton University Press. p. 152. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780691191720](https://en.wikipedia.org/wiki/Special:BookSources/9780691191720).
18. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-Miano-Maffucci-2001_18-0) Miano, Giovanni; Maffucci, Antonio (2001). *Transmission Lines and Lumped Circuits*. [Academic Press](https://en.wikipedia.org/wiki/Academic_Press). p. 130. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-12-189710-9](https://en.wikipedia.org/wiki/Special:BookSources/0-12-189710-9). The book uses the symbol  instead of .
19. [↑](https://en.wikipedia.org/wiki/Telegrapher%27s_equations#cite_ref-McCammon-2010_19-0) McCammon, Roy (June 2010). ["SPICE Simulation of Transmission Lines by the Telegrapher's Method"](http://i.cmpnet.com/rfdesignline/2010/06/C0580Pt1edited.pdf) (PDF). *cmpnet.com*. RF Design Line. Retrieved 2010-10-22; also ["Part 1 of 3"](https://www.eetimes.com/spice-simulation-of-transmission-lines-by-the-telegraphers-method-part-1-of-3/). *SPICE simulation of transmission lines by the telegrapher's method*. Microwave & RF design – via [E.E. Times](https://en.wikipedia.org/wiki/E.E._Times).
