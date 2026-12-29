---
source_url: http://en.wikipedia.org/wiki/%CE%9C-law_algorithm
ingested: 2026-12-28
kind: web-capture
title: "mu-law algorithm"
sha256: 2334e2f4956029ed8c77ea784bbcc0706d8ef9cba25f71ec07b9bb9bafe07403
---
# mu-law algorithm

[Μ-law algorithm](http://en.wikipedia.org/w/index.php?title=%CE%9C-law_algorithm&redirect=no))

The **μ-law algorithm** (sometimes written **[mu](<https://en.wikipedia.org/wiki/Mu_(letter)>)-law**, often abbreviated as **u-law**) is a [companding](https://en.wikipedia.org/wiki/Companding) algorithm, primarily used in eight-bit [PCM](https://en.wikipedia.org/wiki/PCM) [digital](https://en.wikipedia.org/wiki/Digital_data) [telecommunications systems](https://en.wikipedia.org/wiki/Telecommunications_system) in [North America](https://en.wikipedia.org/wiki/North_America) and [Japan](https://en.wikipedia.org/wiki/Japan). It is one of the two companding algorithms in the [G.711](https://en.wikipedia.org/wiki/G.711) standard from [ITU-T](https://en.wikipedia.org/wiki/ITU-T), the other being the similar [A-law](https://en.wikipedia.org/wiki/A-law). A-law is used in regions where digital telecommunication signals are carried on E-1 circuits, e.g. Europe.

The terms **PCMU**, G711u or G711MU are used for G711 μ-law.[\[1\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-1)

Companding algorithms reduce the [dynamic range](https://en.wikipedia.org/wiki/Dynamic_range) of an audio [signal](https://en.wikipedia.org/wiki/Signal). In analog systems, this can increase the [signal-to-noise ratio](https://en.wikipedia.org/wiki/Signal-to-noise_ratio) (SNR) achieved during transmission; in the digital domain, it can reduce the quantization error (hence increasing the signal-to-quantization-noise ratio). These SNR increases can be traded instead for reduced [bandwidth](<https://en.wikipedia.org/wiki/Bandwidth_(signal_processing)>) for equivalent SNR.

At the cost of a reduced peak SNR, it can be mathematically shown that μ-law's non-linear quantization effectively increases dynamic range by 33 dB or 5+1⁄2 bits over a linearly-quantized signal, hence 13.5 bits (which rounds up to 14 bits) is the most resolution required for an input digital signal to be compressed for 8-bit μ-law.[\[2\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-2)

## Algorithm types

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=1)\]

The μ-law algorithm may be described in an analog form and in a quantized digital form.

### Continuous

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=2)\]

For a given input x, the equation for μ-law encoding is[\[3\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-mulaw-equation-3)

where *μ* = 255 in the North American and Japanese standards, and sgn(*x*) is the [sign function](https://en.wikipedia.org/wiki/Sign_function). The [range](https://en.wikipedia.org/wiki/Range_of_a_function) of this function is −1 to 1.

μ-law expansion is then given by the inverse equation:[\[3\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-mulaw-equation-3)

### Discrete

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=3)\]

The discrete form is defined in ITU-T Recommendation [G.711](https://en.wikipedia.org/wiki/G.711).[\[4\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-4)

G.711 is unclear about how to code the values at the limit of a range (e.g. whether +31 codes to 0xEF or 0xF0).<sup>[\[5\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-5)</sup>
However, G.191 provides example code in the [C language](https://en.wikipedia.org/wiki/C_language) for a μ-law encoder.<sup>[\[6\]](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_note-6)</sup> The difference between the positive and negative ranges, e.g., the negative range corresponding to +30 to +1 is −31 to −2. This is accounted for by the use of [1's complement](https://en.wikipedia.org/wiki/1's_complement) (simple bit inversion) rather than [2's complement](https://en.wikipedia.org/wiki/2's_complement) to convert a negative value to a positive value during encoding.

| Quantized μ-law algorithm |  | 
|---|---|
| 14-bit binary linear input code | 8-bit compressed code | 
|---|---|
| +8158 to +4063 in 16 intervals of 256 | 0x80 + interval number | 
| +4062 to +2015 in 16 intervals of 128 | 0x90 + interval number | 
| +2014 to +991 in 16 intervals of 64 | 0xA0 + interval number | 
| +990 to +479 in 16 intervals of 32 | 0xB0 + interval number | 
| +478 to +223 in 16 intervals of 16 | 0xC0 + interval number | 
| +222 to +95 in 16 intervals of 8 | 0xD0 + interval number | 
| +94 to +31 in 16 intervals of 4 | 0xE0 + interval number | 
| +30 to +1 in 15 intervals of 2 | 0xF0 + interval number | 
| 0 | 0xFF | 
| −1 | 0x7F | 
| −31 to −2 in 15 intervals of 2 | 0x70 + interval number | 
| −95 to −32 in 16 intervals of 4 | 0x60 + interval number | 
| −223 to −96 in 16 intervals of 8 | 0x50 + interval number | 
| −479 to −224 in 16 intervals of 16 | 0x40 + interval number | 
| −991 to −480 in 16 intervals of 32 | 0x30 + interval number | 
| −2015 to −992 in 16 intervals of 64 | 0x20 + interval number | 
| −4063 to −2016 in 16 intervals of 128 | 0x10 + interval number | 
| −8159 to −4064 in 16 intervals of 256 | 0x00 + interval number | 

## Implementation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=4)\]

The μ-law algorithm may be implemented in several ways:

- Analog
  Use an amplifier with non-linear gain to achieve companding entirely in the analog domain.
- Non-linear ADC
  Use an [analog-to-digital converter](https://en.wikipedia.org/wiki/Analog-to-digital_converter) with quantization levels that are unequally spaced to match the μ-law algorithm.
- Digital
  Use the quantized digital version of the μ-law algorithm to convert data once it is in the digital domain.

- Software/DSP
  Use the continuous version of the μ-law algorithm to calculate the companded values.

## Usage justification

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=5)\]

μ-law encoding is used because [speech](https://en.wikipedia.org/wiki/Speech) has a wide [dynamic range](https://en.wikipedia.org/wiki/Dynamic_range). In analog signal transmission, in the presence of relatively constant background noise, the finer detail is lost. Given that the precision of the detail is compromised anyway, and assuming that the signal is to be perceived as audio by a human, one can take advantage of the fact that the perceived [acoustic intensity level](https://en.wikipedia.org/wiki/Acoustic_intensity_level) or [loudness](https://en.wikipedia.org/wiki/Loudness) is logarithmic by compressing the signal using a logarithmic-response operational amplifier ([Weber–Fechner law](https://en.wikipedia.org/wiki/Weber–Fechner_law)). In telecommunications circuits, most of the noise is injected on the lines, thus after the compressor, the intended signal is perceived as significantly louder than the static, compared to an uncompressed source. This became a common solution, and thus, prior to common digital usage, the μ-law specification was developed to define an interoperable standard.

This pre-existing algorithm had the effect of significantly lowering the amount of bits required to encode a recognizable human voice in digital systems. A sample could be effectively encoded using μ-law in as little as 8 bits, which conveniently matched the symbol size of the majority of common computers.

μ-law encoding effectively reduced the dynamic range of the signal, thereby increasing the [coding](https://en.wikipedia.org/wiki/Channel_coding) efficiency while biasing the signal in a way that results in a signal-to-[distortion](https://en.wikipedia.org/wiki/Distortion) ratio that is greater than that obtained by linear encoding for a given number of bits.

The μ-law algorithm is also used in the [.au format](https://en.wikipedia.org/wiki/Au_file_format), which dates back at least to the [SPARCstation 1](https://en.wikipedia.org/wiki/SPARCstation_1) by Sun Microsystems as the native method used by the /dev/audio interface, widely used as a de facto standard for sound on Unix systems. The au format is also used in various common audio [APIs](https://en.wikipedia.org/wiki/API), such as the classes in the sun.audio [Java package](https://en.wikipedia.org/wiki/Java_package) in [Java](https://en.wikipedia.org/wiki/Java_platform) 1.1 and in some [C#](<https://en.wikipedia.org/wiki/C_Sharp_(programming_language)>) methods.

This plot illustrates how μ-law concentrates sampling in the smaller (softer) values. The horizontal axis represents the byte values 0-255, and the vertical axis is the 16-bit linear decoded value of μ-law encoding.

## Comparison with A-law

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=6)\]

The μ-law algorithm provides a slightly larger dynamic range than the A-law at the cost of worse proportional distortions for small signals. By convention, A-law is used for an international connection if at least one country uses it.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=7)\]

- [Dynamic range compression](https://en.wikipedia.org/wiki/Dynamic_range_compression)
- [Signal compression (disambiguation)](<https://en.wikipedia.org/wiki/Signal_compression_(disambiguation)>)
- [G.711](https://en.wikipedia.org/wiki/G.711), a waveform speech coder using either A-law or μ-law encoding
- [Tapered floating point](https://en.wikipedia.org/wiki/Tapered_floating_point)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=8)\]

1. [↑](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-1) ["Video/Voice/Speech Codecs"](http://www.grandstream.com/support/faq/common-questions/video/voice/speech-codecs). *Grandstream*. Retrieved 19 July 2020.
2. [↑](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-2) Ess, David Van (29 December 2014) \[2007-10-09\]. ["Cypress Semiconductor AN2095: Algorithm - Logarithmic Signal Companding - Not Just a Good Idea - It Is μ-Law"](https://www.infineon.com/dgdl/Infineon-AN2095_Algorithm_Logarithmic_Signal_Companding_Not_Just_a_Good_Idea_It_Is_-Law-ApplicationNotes-v05_00-EN.pdf?fileId=8ac78c8c7cdc391c017d073725525a59) (PDF). *[Infineon Technologies](https://en.wikipedia.org/wiki/Infineon_Technologies)*. [Archived](https://web.archive.org/web/20221006014433/https://www.infineon.com/dgdl/Infineon-AN2095_Algorithm_Logarithmic_Signal_Companding_Not_Just_a_Good_Idea_It_Is_-Law-ApplicationNotes-v05_00-EN.pdf?fileId=8ac78c8c7cdc391c017d073725525a59) (PDF) from the original on 6 October 2022. Retrieved 28 June 2023.
3. [1](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-mulaw-equation_3-0) [2](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-mulaw-equation_3-1) ["Waveform Coding Techniques - Cisco"](https://www.cisco.com/c/en/us/support/docs/voice/h323/8123-waveform-coding.html). 2 February 2006. Retrieved 7 December 2020.
4. [↑](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-4) ["ITU-T Recommendation G.711"](http://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-G.711-198811-I!!PDF-E&type=items).
5. [↑](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-5) Dietrich, Westphal (1 March 2014), ["International Telecommunication Union (ITU)"](https://doi.org/10.1093/law:epil/9780199231690/e514), *Max Planck Encyclopedia of Public International Law*, Oxford University Press, [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-19-923169-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-19-923169-0), retrieved 21 August 2026`{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
:  CS1 maint: work parameter with ISBN ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_work_parameter_with_ISBN))
6. [↑](http://en.wikipedia.org/wiki/%CE%9C-law_algorithm#cite_ref-6) ["G.191 : Software tools for speech and audio coding standardization"](https://www.itu.int/rec/T-REC-G.191/en). *www.itu.int*.

This article incorporates [public domain material](https://en.wikipedia.org/wiki/Copyright_status_of_works_by_the_federal_government_of_the_United_States) from [*Federal Standard 1037C*](https://web.archive.org/web/20220122224547/https://www.its.bldrdoc.gov/fs-1037/fs-1037c.htm). [General Services Administration](https://en.wikipedia.org/wiki/General_Services_Administration). Archived from [the original](https://www.its.bldrdoc.gov/fs-1037/fs-1037c.htm) on 22 January 2022.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Mu-law_algorithm&action=edit&section=9)\]

- [Waveform Coding Techniques](http://www.cisco.com/en/US/tech/tk1077/technologies_tech_note09186a00801149b3.shtml) – details of implementation
- [A-Law and mu-Law Companding Implementations Using the TMS320C54x](http://focus.ti.com/lit/an/spra163a/spra163a.pdf) ([PDF](https://en.wikipedia.org/wiki/PDF))
- [TMS320C6000 μ-Law and A-Law Companding with Software or the McBSP](http://focus.ti.com/lit/an/spra634/spra634.pdf) ([PDF](https://en.wikipedia.org/wiki/PDF))
- [A-law and μ-law realisation (in C)](https://web.archive.org/web/20110719132013/http://hazelware.luggle.com/tutorials/mulawcompression.html)
- [u-law implementation in C-language with example code](https://github.com/deftio/companders)
