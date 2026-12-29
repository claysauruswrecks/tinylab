---
source_url: http://en.wikipedia.org/wiki/Companding
ingested: 2026-12-28
kind: web-capture
title: "Companding"
sha256: 8dabb893f53b5864dc607d5b9ed153dbaa380704d6782655ecb63c601988dc55
---
# Companding


In [telecommunications](https://en.wikipedia.org/wiki/Telecommunications) and [signal processing](https://en.wikipedia.org/wiki/Signal_processing), **companding** (occasionally called **compansion**) is a method of mitigating the detrimental effects of a channel with limited [dynamic range](https://en.wikipedia.org/wiki/Dynamic_range). The name is a [portmanteau](https://en.wikipedia.org/wiki/Portmanteau) of the words [compressing](https://en.wikipedia.org/wiki/Dynamic_range_compression) and expanding, which are the functions of a **compander** at the transmitting and receiving ends, respectively. The use of companding allows signals with a large dynamic range to be transmitted over facilities that have a smaller dynamic range capability. Companding is employed in [telephony](https://en.wikipedia.org/wiki/Telephony) and other audio applications such as professional [wireless microphones](https://en.wikipedia.org/wiki/Wireless_microphone) and [analog recording](https://en.wikipedia.org/wiki/Analog_recording).

## How it works

\[
[edit](http://en.wikipedia.org/w/index.php?title=Companding&action=edit&section=1)\]

The dynamic range of a signal is compressed before [transmission](<https://en.wikipedia.org/wiki/Transmission_(telecommunications)>) and is expanded to the original value at the receiver. The electronic circuit that does this is called a compander and works by compressing or expanding the [dynamic range](https://en.wikipedia.org/wiki/Dynamic_range) of an analog electronic signal such as sound recorded by a microphone. One variety is a triplet of amplifiers: a [logarithmic amplifier](https://en.wikipedia.org/wiki/Logarithmic_amplifier), followed by a variable-gain linear amplifier, and ending with an exponential amplifier. Such a triplet has the property that its output voltage is proportional to the input voltage raised to an adjustable [power](https://en.wikipedia.org/wiki/Exponentiation).

Companded quantization is the combination of three functional building blocks – namely, a (continuous-domain) signal dynamic range *compressor*, a limited-range uniform quantizer, and a (continuous-domain) signal dynamic range *expander* that inverts the compressor function. This type of quantization is frequently used in telephony systems.[\[1\]](http://en.wikipedia.org/wiki/Companding#cite_note-Bennett-1)[\[2\]](http://en.wikipedia.org/wiki/Companding#cite_note-GrayNeuhoff-2)

In practice, companders are designed to operate according to relatively simple dynamic range compressor functions that are suitable for implementation as simple analog electronic circuits. The two most popular compander functions used for telecommunications are the [A-law](https://en.wikipedia.org/wiki/A-law) and [μ-law](https://en.wikipedia.org/wiki/Μ-law) functions.

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=Companding&action=edit&section=2)\]

Companding is used in digital telephony systems, compressing before input to an [analog-to-digital converter](https://en.wikipedia.org/wiki/Analog-to-digital_converter), and then expanding after a [digital-to-analog converter](https://en.wikipedia.org/wiki/Digital-to-analog_converter).  This is equivalent to using a non-linear ADC as in a [T-carrier](https://en.wikipedia.org/wiki/T-carrier) telephone system that implements [A-law](https://en.wikipedia.org/wiki/A-law) or [μ-law](https://en.wikipedia.org/wiki/Μ-law) companding.  This method is also used in digital file formats for better [signal-to-noise ratio](https://en.wikipedia.org/wiki/Signal-to-noise_ratio) (SNR) at lower bit depths.  For example, a linearly encoded 16-bit [PCM](https://en.wikipedia.org/wiki/PCM) signal can be converted to an 8-bit [WAV](https://en.wikipedia.org/wiki/WAV) or [AU](https://en.wikipedia.org/wiki/Au_file_format) file while maintaining a decent SNR by compressing before the transition to 8-bit and expanding after conversion back to 16-bit.  This is effectively a form of lossy [audio data compression](https://en.wikipedia.org/wiki/Audio_data_compression).

Professional [wireless microphones](https://en.wikipedia.org/wiki/Wireless_microphone) do this since the dynamic range of the microphone audio signal itself is larger than the dynamic range provided by radio transmission. Companding also reduces the noise and crosstalk levels at the receiver.[\[3\]](http://en.wikipedia.org/wiki/Companding#cite_note-3)

Companders are used in concert audio systems and in some [noise reduction schemes](https://en.wikipedia.org/wiki/Noise_reduction_scheme).

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Companding&action=edit&section=3)\]

The use of companding in an analog picture transmission system was patented by A. B. Clark of [AT&T](https://en.wikipedia.org/wiki/American_Telephone_&_Telegraph) in 1928 (filed in 1925):[\[4\]](http://en.wikipedia.org/wiki/Companding#cite_note-4)

> In the transmission of pictures by electric currents, the method which consists in sending currents varied in a non-linear relation to the light values of the successive elements of the picture to be transmitted, and at the receiving end exposing corresponding elements of a sensitive surface to light varied in inverse non-linear relation to the received current.

— A. B. Clark patent

In 1942, Clark and his team completed the [SIGSALY](https://en.wikipedia.org/wiki/SIGSALY) secure voice transmission system that included the first use of companding in a PCM (digital) system.[\[5\]](http://en.wikipedia.org/wiki/Companding#cite_note-5)

In 1953, B. Smith showed that a nonlinear DAC could be complemented by the inverse nonlinearity in a [successive-approximation ADC](https://en.wikipedia.org/wiki/Successive-approximation_ADC) configuration, simplifying the design of digital companding systems.[\[6\]](http://en.wikipedia.org/wiki/Companding#cite_note-6)

In 1970, H. Kaneko developed the uniform description of segment (piecewise linear) companding laws that had by then been adopted in digital telephony.[\[7\]](http://en.wikipedia.org/wiki/Companding#cite_note-7)

In the 1980s and 1990s, many of the music equipment manufacturers ([Roland](https://en.wikipedia.org/wiki/Roland_Corporation), [Yamaha](https://en.wikipedia.org/wiki/Yamaha_Corporation), [Korg](https://en.wikipedia.org/wiki/Korg)) used companding when compressing the library waveform data in their [digital synthesizers](https://en.wikipedia.org/wiki/Digital_synthesizer). However, exact algorithms are unknown, neither if any of the manufacturers ever used the Companding scheme which is described in this article. The only known thing is that manufacturers did use data compression<sup>[\[8\]](http://en.wikipedia.org/wiki/Companding#cite_note-8)</sup> in the mentioned time period and that some people refer to it as *companding* while in reality it might mean something else, for example data compression and expansion.<sup>[\[9\]](http://en.wikipedia.org/wiki/Companding#cite_note-9)</sup> This dates back to the late '80s when memory chips were often one of the most costly components in the instrument. Manufacturers usually quoted the amount of memory in its compressed form: i.e. 24 MB of physical waveform ROM in a [Korg Trinity](https://en.wikipedia.org/wiki/Korg_Trinity) is actually 48 MB when uncompressed. Similarly, Roland SR-JV expansion boards were usually advertised as 8 MB boards with '16 MB-equivalent content'. Careless copying of this technical information, omitting the *equivalence* reference, can often cause confusion.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Companding&action=edit&section=4)\]

1. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-Bennett_1-0) W. R. Bennett, "[Spectra of Quantized Signals](http://www.alcatel-lucent.com/bstj/vol27-1948/articles/bstj27-3-446.pdf)", *[Bell System Technical Journal](https://en.wikipedia.org/wiki/Bell_System_Technical_Journal)*, Vol. 27, pp. 446–472, July 1948.
2. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-GrayNeuhoff_2-0) [Robert M. Gray](https://en.wikipedia.org/wiki/Robert_M._Gray) and David L. Neuhoff, "Quantization", *[IEEE Transactions on Information Theory](https://en.wikipedia.org/wiki/IEEE_Transactions_on_Information_Theory)*, Vol. IT-44, No. 6, pp. 2325–2383, Oct. 1998. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/18.720541](https://doi.org/10.1109%2F18.720541)
3. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-3) [A description of companding in wireless microphones](http://www.audio-technica.com/cms/site/490e7be64dfcaa53/index.html)
4. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-4) [US patent](https://worldwide.espacenet.com/textdoc?DB=EPODOC&IDX=US), A. B. Clark, "[Electrical picture-transmitting system](https://patents.google.com/patent/US1691147)", issued 13 November 1928,  assigned to AT&T
5. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-5) Randall K. Nichols and Panos C. Lekkas (2002). [*Wireless Security: Models, Threats, and Solutions*](https://archive.org/details/wirelesssecurity00nich). McGraw-Hill Professional. p. [256](https://archive.org/details/wirelesssecurity00nich/page/256). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-07-138038-8](https://en.wikipedia.org/wiki/Special:BookSources/0-07-138038-8). companding a-b-clark pcm.
6. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-6) B. Smith, "Instantaneous Companding of Quantized Signals," *Bell System Technical Journal*, Vol. 36, May 1957, pp. 653–709.
7. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-7) H. Kaneko, "A Unified Formulation of Segment Companding Laws and Synthesis of Codecs and Digital Compandors," *Bell System Technical Journal*, Vol. 49, September 1970, pp. 1555–1558.
8. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-8) ["Gearspace - View Single Post - Why is My Hardware Sampler Sounding Better Than My Software Sampler!? Same Samples!."](https://gearspace.com/board/showpost.php?p=5446278&postcount=130) *gearspace.com*. Retrieved 25 October 2024.
9. [↑](http://en.wikipedia.org/wiki/Companding#cite_ref-9) ["Gearspace - View Single Post - Roland JV-1080 vst plugin"](https://gearspace.com/board/showpost.php?p=13068220&postcount=146). *gearspace.com*. Retrieved 25 October 2024.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Companding&action=edit&section=5)\]

***[companding](https://en.wiktionary.org/wiki/companding)***in Wiktionary, the free dictionary.
