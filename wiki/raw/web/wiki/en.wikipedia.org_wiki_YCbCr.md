---
source_url: http://en.wikipedia.org/wiki/YCbCr
ingested: 2026-12-28
kind: web-capture
title: "YCbCr"
sha256: 0560d9b9d4181fc2f90562f9db905344f198f1e418749624ee13039664e75b6e
---
# YCbCr

**YCbCr**, **Y′CbCr**, also written as **YC<sub>B</sub>C<sub>R</sub>** or **Y′C<sub>B</sub>C<sub>R</sub>**, is a family of [color spaces](https://en.wikipedia.org/wiki/Color_space) used as a part of the [color image pipeline](https://en.wikipedia.org/wiki/Color_image_pipeline) in [digital video](https://en.wikipedia.org/wiki/Digital_video) and [photography](https://en.wikipedia.org/wiki/Digital_photography) systems. Like [YP<sub>B</sub>P<sub>R</sub>](https://en.wikipedia.org/wiki/YPbPr), it is based on [RGB](https://en.wikipedia.org/wiki/RGB) primaries; the two are generally equivalent, but YC<sub>B</sub>C<sub>R</sub> is intended for digital video, while YP<sub>B</sub>P<sub>R</sub> is designed for use in [analog systems](https://en.wikipedia.org/wiki/Analogue_electronics).[\[1\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-1)

Y′ is the [luma](<https://en.wikipedia.org/wiki/Luma_(video)>) component, and C<sub>B</sub> and C<sub>R</sub> are the [blue-difference](https://en.wikipedia.org/wiki/B-Y) and [red-difference](https://en.wikipedia.org/wiki/R-Y) [chroma](https://en.wikipedia.org/wiki/Chrominance) components. Luma Y′ (with [prime](<https://en.wikipedia.org/wiki/Prime_(symbol)>)) is distinguished from [luminance](https://en.wikipedia.org/wiki/Relative_luminance) Y, meaning that light intensity is nonlinearly encoded based on [gamma corrected](https://en.wikipedia.org/wiki/Gamma_corrected) RGB primaries.

Y′CbCr color spaces are defined by a mathematical [coordinate transformation](https://en.wikipedia.org/wiki/Coordinate_transformation) from an associated RGB primaries and [white point](https://en.wikipedia.org/wiki/White_point). If the underlying [RGB color space](https://en.wikipedia.org/wiki/RGB_color_spaces) is absolute, the Y′CbCr color space is an [absolute color space](https://en.wikipedia.org/wiki/Absolute_color_space) as well; conversely, if the RGB space is ill-defined, so is Y′CbCr. The transformation is defined in equations 32, 33 in [ITU-T](https://en.wikipedia.org/wiki/ITU-T) H.273.[\[2\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-2)

## Rationale

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=1)\]

Black and white television was in wide use before color television. Due to the number of existing TV sets and cameras, some form of [backward compatibility](https://en.wikipedia.org/wiki/Backward_compatibility) was desired for the new color broadcasts. French engineer [Georges Valensi](https://en.wikipedia.org/wiki/Georges_Valensi) developed and patented a system for transmitting RGB color as luma and chroma signals in 1938. This would allow existing black and white televisions to process only the luma information and ignore the chroma, essentially packaging a black and white video within the color video. Because of this backward compatibility, the system based on Valensi's idea was called [compatible color](https://en.wikipedia.org/wiki/Compatible_color). In the same way, a black and white broadcast could be received by a color television without any additional processing circuitry. To preserve existing broadcast frequency allocations, the new chroma information was given lower bandwidth than the luma information. This is possible because humans are more sensitive to the black-and-white information (see image example to the right). This is called [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling).

YCbCr and Y′CbCr are a practical approximation to color processing and perceptual uniformity, where the [primary colors](https://en.wikipedia.org/wiki/Primary_color) corresponding roughly to red, green, and blue are processed into perceptually meaningful information. By doing this, subsequent image/video processing, transmission and storage can do operations and introduce errors in perceptually meaningful ways. Y′CbCr is used to separate out a luma signal (Y′) that can be stored with high resolution or transmitted at high bandwidth and two chroma components (C<sub>B</sub> and C<sub>R</sub>) that can be bandwidth-reduced, subsampled, compressed, or otherwise treated separately for improved system efficiency.

## Conversions

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=2)\]

YCbCr is sometimes abbreviated to **YCC**. 
Typically the terms Y′CbCr, YCbCr, [YPbPr](https://en.wikipedia.org/wiki/YPbPr), and [Y′UV](https://en.wikipedia.org/wiki/Y′UV) are used interchangeably, leading to some confusion. The main difference is that YPbPr is used with [analog](https://en.wikipedia.org/wiki/Analog_video) images and YCbCr with digital images, leading to different scaling values for U<sub>max</sub> and V<sub>max</sub> (in YCbCr both are ) when converting to/from YUV. Y′CbCr and YCbCr differ due to the values being gamma corrected or not.

The equations below give a better picture of the common principles and general differences between these formats.

### RGB conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=3)\]

#### R'G'B' to Y′PbPr

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=4)\]

Y′CbCr signals (prior to scaling and offsets to place the signals into digital form) are called [YPbPr](https://en.wikipedia.org/wiki/YPbPr) and are created from the corresponding gamma-adjusted [RGB](https://en.wikipedia.org/wiki/RGB) (red, green, and blue) source using three defined constants K<sub>R</sub>, K<sub>G</sub>, and K<sub>B</sub> as follows:

where K<sub>R</sub>, K<sub>G</sub>, and K<sub>B</sub> are ordinarily derived from the definition of the corresponding RGB space and required to satisfy .

The equivalent [matrix](<https://en.wikipedia.org/wiki/Matrix_(mathematics)>) manipulation is often referred to as the "color matrix":

Here, the prime (′) symbols mean [gamma correction](https://en.wikipedia.org/wiki/Gamma_correction) is being used; thus R′, G′, and B′ nominally range from 0 to 1, with 0 representing the minimum intensity (e.g., for display of the color [black](https://en.wikipedia.org/wiki/Black)) and 1 the maximum (e.g., for display of the color [white](https://en.wikipedia.org/wiki/White)). The resulting luma (Y) value will then have a nominal range from 0 to 1, and the chroma (P<sub>B</sub> and P<sub>R</sub>) values will have a nominal range from -0.5 to +0.5.

The reverse conversion process can be derived by inverting the above equations.

#### Y′PbPr to Y′CbCr

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=5)\]

When representing the signals in digital form, the results are scaled and rounded and offsets are typically added. For example, the scaling and offset applied to the Y′ component per specification (e.g. [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2)<sup>[\[3\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-3)</sup>) results in the value of 16 for black and the value of 235 for white when using an 8-bit representation. The standard has 8-bit digitized versions of C<sub>B</sub> and C<sub>R</sub> scaled to a different range of 16 to 240. Consequently, rescaling by the fraction (235-16)/(240-16) = 219/224 is sometimes required when doing color matrixing or processing in YCbCr space, resulting in quantization distortions when the subsequent processing is not performed using higher bit depths.

The scaling that results in the use of a smaller range of digital values than what might appear to be desirable for representation of the nominal range of the input data allows for some "overshoot" and "undershoot" during processing without necessitating undesirable [clipping](<https://en.wikipedia.org/wiki/Clipping_(signal_processing)>). This "[headroom](https://en.wikipedia.org/wiki/Highlight_headroom)" and "toeroom" (or "footroom")<sup>[\[4\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-4)</sup> can also be used for extension of the nominal color [gamut](https://en.wikipedia.org/wiki/Gamut) as specified by [xvYCC](https://en.wikipedia.org/wiki/XvYCC).

The value 235 accommodates a maximum overshoot of (255 - 235) / (235 - 16) = 9.1%, which is slightly larger than the theoretical maximum overshoot ([Gibbs' Phenomenon](https://en.wikipedia.org/wiki/Gibbs_phenomenon)) of about 8.9% of the maximum (black-to-white) step. The toeroom is smaller, allowing only 16 / 219 = 7.3% overshoot (here in opposite direction), which is less than the theoretical maximum overshoot of 8.9%. In addition, because values 0 and 255 are reserved in [HDMI](https://en.wikipedia.org/wiki/HDMI), the room is actually slightly less.

#### Y′CbCr to xvYCC

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=6)\]

Since the equations defining Y′CbCr are formed in a way that rotates the entire nominal RGB color cube and scales it to fit within a (larger) YCbCr color cube, there are some points within the Y′CbCr color cube that *cannot* be represented in the corresponding RGB domain (at least not within the nominal RGB range). This causes some difficulty in determining how to correctly interpret and display some Y′CbCr signals. These out-of-range Y′CbCr values are used by [xvYCC](https://en.wikipedia.org/wiki/XvYCC) to encode colors outside the BT.709 gamut.

### ITU-R BT.601 conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=7)\]

The form of Y′CbCr that was defined for [standard-definition television](https://en.wikipedia.org/wiki/Standard-definition_television) use in the [ITU-R](https://en.wikipedia.org/wiki/ITU-R) BT.601 (formerly [CCIR 601](https://en.wikipedia.org/wiki/CCIR_601)) standard for use with [digital component video](https://en.wikipedia.org/wiki/Digital_component_video) is derived from the corresponding RGB space (ITU-R BT.470-6 System M primaries) as follows:

From the above constants and formulas, the following can be derived for ITU-R BT.601.

Analog YPbPr from analog R'G'B' is derived as follows:

Digital Y′CbCr (8 bits per sample) is derived from analog R'G'B' as follows:

or simply componentwise

The resultant signals have Y′ (luma) values ranging from 16 to 235, and Cb & Cr (chrominance) values ranging from 16 to 240. The values from 0 to 15 are called *footroom*, and the values from 236 to 255 are called *headroom*. The same quantisation ranges, different for Y and Cb, Cr also apply to BT.2020 and BT.709.

Alternatively, digital Y′CbCr can be derived from digital R'dG'dB'd (8 bits per sample, each using the full range with zero representing black and 255 representing white) according to the following equations:

In the formula below, the scaling factors are multiplied by . This allows for the value 256 in the denominator, which can be calculated by a single [bitshift](https://en.wikipedia.org/wiki/Bitshift).

If the R'd G'd B'd digital source includes footroom and headroom, the footroom offset 16 needs to be subtracted first from each signal, and a scale factor of needs to be included in the equations.

The inverse transform is:

The inverse transform without any roundings (using values coming directly from ITU-R BT.601 recommendation) is:

This form of Y′CbCr is used primarily for older [standard-definition television](https://en.wikipedia.org/wiki/Standard-definition_television) systems, as it uses an RGB model that fits the phosphor emission characteristics of older CRTs.

### ITU-R BT.709 conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=8)\]

A different form of Y′CbCr is specified in the [ITU-R BT.709](https://en.wikipedia.org/wiki/ITU-R_BT.709) standard, primarily for [HDTV](https://en.wikipedia.org/wiki/HDTV) use. The newer form is also used in some computer-display oriented applications, as [sRGB](https://en.wikipedia.org/wiki/SRGB) (though the matrix used for sRGB form of YCbCr, [sYCC](https://en.wikipedia.org/wiki/SYCC), is still BT.601). In this case, the values of Kb and Kr differ, but the formulas for using them are the same. For ITU-R BT.709, the constants are:

This form of Y′CbCr is based on an RGB model that more closely fits the phosphor emission characteristics of newer CRTs and other modern display equipment.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
The conversion matrices for BT.709 are these:

The definitions of the R', G', and B' signals also differ between BT.709 and BT.601, differ within BT.601 depending on the type of TV system in use (625-line as in [PAL](https://en.wikipedia.org/wiki/PAL) and [SECAM](https://en.wikipedia.org/wiki/SECAM) or 525-line as in [NTSC](https://en.wikipedia.org/wiki/NTSC)), and differ further in other specifications. In different designs, there are differences in the definitions of the R, G, and B chromaticity coordinates, the reference white point, the supported gamut range, the exact gamma pre-compensation functions for deriving R', G', and B' from R, G, and B, and in the scaling and offsets to be applied during conversion from R'G'B' to Y′CbCr. So proper conversion of Y′CbCr from one form to the other is not just a matter of inverting one matrix and applying the other. In fact, when Y′CbCr is designed ideally, the values of K<sub>B</sub> and K<sub>R</sub> are derived from the precise specification of the RGB color primary signals, so that the luma (Y′) signal corresponds as closely as possible to a [gamma-adjusted](https://en.wikipedia.org/wiki/Gamma_correction) measurement of [luminance](https://en.wikipedia.org/wiki/Luminance) (typically based on the [CIE](https://en.wikipedia.org/wiki/International_Commission_on_Illumination) 1931 measurements of the response of the human visual system to color stimuli).[\[5\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-5)

### ITU-R BT.2020 conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=9)\]

The [ITU-R BT.2020](https://en.wikipedia.org/wiki/ITU-R_BT.2020) standard uses the same gamma function as BT.709. It defines:[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)

- Non-constant luminance Y′CbCr, similar to the previous entries, except with different K<sub>B</sub> and K<sub>R</sub>.
- Constant luminance Y′cCbcCrc, a formulation where Y′ is the gamma-codec version of the true [luminance](https://en.wikipedia.org/wiki/Luminance).<sup>[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)</sup>

For both, the coefficients derived from the primaries are:

For NCL, the definition is classical: ; ; . The encoding conversion can, as usual, be written as a matrix.<sup>[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)</sup> The decoding matrix for BT.2020-NCL is this with 14 decimal places:

The smaller values in the matrix are not rounded; they are precise values. For systems with limited precision (8 or 10 bit, for example) a lower precision of the above matrix could be used, for example, retaining only 6 digits after the decimal point.[\[7\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-7)

The CL version, YcCbcCrc, codes:[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)

- . This is the gamma function applied to the true luminance calculated from linear RGB.
-  if  otherwise .  and  are the theoretical minimum and maximum of  corresponding to the gamut. The rounded "practical" values are , . The full derivation can be found in the recommendation.<sup>[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)</sup>
- if otherwise . Again, and are theoretical limits. The rounded values are , .

The CL function can be used when preservation of luminance is of primary importance (see: [Chroma subsampling § Gamma luminance error](https://en.wikipedia.org/wiki/Chroma_subsampling#Gamma_luminance_error)), or when "there is an expectation of improved coding efficiency for delivery." The specification refers to Report ITU-R BT.2246 on this matter.<sup>[\[6\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Recommendation2020-6)</sup> BT.2246 states that CL has improved compression efficiency and luminance preservation, but NCL will be more familiar to a staff that has previously handled color mixing and other production practices in HDTV YCbCr.[\[8\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-BT2246-8)

BT.2020 does not define [PQ](https://en.wikipedia.org/wiki/High-dynamic-range_video#Perceptual_quantizer) and thus HDR; it is further defined in SMPTE ST 2084 and [BT.2100](https://en.wikipedia.org/wiki/BT.2100). BT.2100 will introduce the use of [IC<sub>T</sub>C<sub>P</sub>](https://en.wikipedia.org/wiki/ICtCp), a semi-perceptual colorspace derived from linear RGB with good hue linearity. It is "near-constant luminance".[\[9\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-chromaSub-9)

### SMPTE 240M conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=10)\]

The [SMPTE 240M](https://en.wikipedia.org/wiki/SMPTE_240M) standard defines YCC with these coefficients:

The coefficients are derived from SMPTE 170M primaries and white point, as used in 240M standard.

### JPEG conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=11)\]

[JFIF](https://en.wikipedia.org/wiki/JFIF) usage of [JPEG](https://en.wikipedia.org/wiki/JPEG) supports a modified Rec. 601 Y′CbCr, where Y′, C<sub>B</sub>, and C<sub>R</sub> have the full 8-bit range of \[0...255\].<sup>[\[10\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-10)</sup> Below are the conversion equations expressed to six decimal digits of precision. (For ideal equations, see ITU-T T.871.<sup>[\[11\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-11)</sup>)
Note that for the following formula, the range of each input (R,G,B) is also the full 8-bit range of \[0...255\].

And back:

The above conversion is identical to [sYCC](https://en.wikipedia.org/wiki/SYCC) when the input is given as sRGB, except that IEC 61966-2-1:1999/Amd1:2003 only gives four decimal digits.

JPEG also defines a "YCCK" format from Adobe for [CMYK](https://en.wikipedia.org/wiki/CMYK) input. In this format, the "K" value is passed as-is, while CMY are used to derive YCbCr with the above matrix by assuming , , and . As a result, a similar set of subsampling techniques can be used.[\[12\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-12)

### Chromaticity-derived luminance systems

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=12)\]

H.273 also describes constant and non-constant luminance systems which are derived strictly from primaries and white point, so that situations like sRGB/BT.709 default primaries of JPEG that use BT.601 matrix (that is derived from BT.470-6 System M that even uses a different from D65 white point) do not happen (the primaries of most images are [BT.709](https://en.wikipedia.org/wiki/BT.709)). Another example was [P3-D65 primaries used by Netflix in production](https://en.wikipedia.org/wiki/DCI-P3#DCI-P3+_and_Cinema_Gamut) with BT.2020-NCL matrix, which means matrix was not derived from primaries, nowadays though Netflix allows BT.2020 primaries (after 2021).<sup>[\[13\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-13)</sup> General users of Netflix did not ever get that mezzanine format though.

## Numerical approximations

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=13)\]

Prior to the development of fast [SIMD](https://en.wikipedia.org/wiki/SIMD) [floating-point](https://en.wikipedia.org/wiki/Floating-point) processors, most digital implementations of RGB → Y′UV used integer math, in particular [fixed-point](https://en.wikipedia.org/wiki/Fixed-point_arithmetic) approximations. Approximation means that the precision of the used numbers (input data, output data and constant values) is limited, and thus a precision loss of typically about the last binary digit is accepted by whoever makes use of that option in typically a trade-off to improved computation speeds.

Y′ values are conventionally shifted and scaled to the range \[16, 235\] (referred to as studio swing or "TV levels") rather than using the full range of \[0, 255\] (referred to as full swing or "PC levels"). This practice was standardized in SMPTE-125M in order to accommodate signal overshoots ("ringing") due to filtering.<sup>[\[14\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Keith-14)</sup>  U and V values, which may be positive or negative, are summed with 128 to make them always positive, giving a studio range of 16–240 for U and V. (These ranges are important in video editing and production, since using the wrong range will result either in an image with "clipped" blacks and whites or a low-contrast image.)

### Approximate 8-bit matrices for BT.601

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=14)\]

These matrices round all factors to the closest 1/256 unit. As a result, only one 16-bit intermediate value is formed for each component, and a simple right-shift with rounding `(x + 128) >> 8` can take care of the division.[\[14\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-Keith-14)

For studio-swing:

For full-swing:

Google's [Skia](https://en.wikipedia.org/wiki/Skia_Graphics_Engine) used to use the above 8-bit full-range matrix, resulting in a slight greening effect on JPEG images encoded by Android devices, more noticeable on repeated saving. The issue was fixed in 2016, when the more accurate version was used instead. Due to SIMD optimizations in [libjpeg-turbo](https://en.wikipedia.org/wiki/Libjpeg-turbo), the accurate version is actually faster.[\[15\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-15)

## Packed pixel formats and conversion

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=15)\]

RGB data are typically encoded at 8, 12, 16, or 24 bits per pixel. In the examples below, 24-bit RGB is assumed; this format is commonly denoted [RGB888](https://en.wikipedia.org/wiki/RGB888). In the standard byte order, the data are stored as `r`. <sub>0</sub>, g<sub>0</sub>, b<sub>0</sub>, r<sub>1</sub>, g<sub>1</sub>, b<sub>1</sub>, ...

YCbCr [packed pixel](https://en.wikipedia.org/wiki/Packed_pixel) formats are often referred to as "[Y′UV](https://en.wikipedia.org/wiki/Y′UV)". Such files can be encoded in 12, 16 or 24 bits per pixel. Depending on subsampling, the formats can largely be described as 4:2:0p, 4:2:2, and 4:4:4. The apostrophe after the Y is often omitted, as is the "p" (for planar) after YUV420p.  In terms of actual file formats, 4:2:0 is the most common, as the data is more reduced, and the file extension is usually `.YUV`. The relation between data rate and sampling (A:B:C) is defined by the ratio between Y to U and V channel.[\[16\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.types-16)<sup>[\[17\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.8rec-17)</sup> The notation of "YUV" followed by three numbers is vague: the three numbers could refer to the subsampling (as is done in "YUV420"), or it could refer to bit depth in each channel (as is done in "YUV565"). The unambiguous way to refer to these formats is via the [FourCC](https://en.wikipedia.org/wiki/FourCC) code.[\[18\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-v4l2-18)

To convert from RGB to YUV or back, it is simplest to use RGB888 and 4:4:4. For 4:1:1, 4:2:2, and 4:2:0, the bytes need to be converted to 4:4:4 first.

### 4:4:4

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=16)\]

**YUV444** is straightforward 3 bytes per pixel (12 bytes per 4 pixels), with no pixel-grouping done. The difference lies solely in how many bits each channel is given and their arrangement. The basic `YUV3` scheme orders the pixels as `y0, u0, v0, y1, u1, v1` (using "u" for Cb and "v" for Cr; the same applies to content below).<sup>[\[18\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-v4l2-18)</sup> In computers, it is more common to see a `AYUV` format, which adds an alpha channel and goes `a0, y0, u0, v0, a1, y1, u1, v1`, because groups of 32-bits are easier to deal with.[\[16\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.types-16)

### 4:2:2

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=17)\]

**YUV422** groups 2 pixels together horizontally in each conceptual "container", using 4 bytes per 2 pixels (8 bytes per 4 pixels). Two main arrangements are:[\[17\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.8rec-17)

- YUY2: also called YUYV, runs in the format `y0, u, y1, v`.
- UYVY: the byte-swapped reverse of YUY2, runs in the format `u, y0, v, y1`.

### 4:1:1

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=18)\]

**YUV411** is rarely used and places pixels in horizontal groups of 4 (6 bytes per 4 pixels).[\[17\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.8rec-17)

### 4:2:0

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=19)\]

**YUV420** (or **Y′UV420p**) is very commonly used. Its main formats are IMC2, IMC4, YV12, and NV12.<sup>[\[17\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-msdn.8rec-17)</sup> These four formats are "planar", meaning that the Y, U, and V values are grouped together instead of interspersed. They all occupy 12 bits per pixel (6 bytes per 4 pixels), assuming an 8-bit channel.

- IMC2 first lays the full images out in Y. It then arranges each line of chroma in the order of V<sub>0</sub> ... V<sub>n</sub>, U<sub>0</sub> ... U<sub>n</sub>, where *n* is the number of chroma samples per line, equal to half the width of Y.
- IMC4 is similar to IMC2, except it runs in U<sub>0</sub> ... U<sub>n</sub>, V<sub>0</sub> ... V<sub>n</sub>.
- I420 is a simpler design and is more commonly used. The entire image in Y is written out, followed by the image in U, then by the whole image in V.
- YV12 follows the same general design as I420, only the order between the U and V images is flipped.<sup>[\[19\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-vlc-yuv420-19)</sup>
- NV12 is possibly the most commonly used 8-bit 4:2:0 format. It is the default for [Android](<https://en.wikipedia.org/wiki/Android_(operating_system)>) camera preview.<sup>[\[20\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-20)</sup> The entire image in Y is written out, followed by interleaved lines that go U<sub>0</sub>, V<sub>0</sub>, U<sub>1</sub>, V<sub>1</sub>, etc.

There are also "tiled" variants of planar formats.[\[21\]](http://en.wikipedia.org/wiki/YCbCr#cite_note-v4l2.planar-21)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=20)\]

1. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-1) ["YUV, YCbCr, YPbPr color spaces"](https://discoverybiz.net/enu0/faq/faq_YUV_YCbCr_YPbPr.html). *DiscoveryBiz.Net*. 2024. Retrieved 2021-04-16.
2. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-2) ["H.273: Coding-independent code points for video signal type identification"](https://www.itu.int/rec/T-REC-H.273/en). *www.itu.int*. Retrieved 2025-01-06.
3. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-3) e.g. the [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) specification, ITU-T [H.262](https://en.wikipedia.org/wiki/H.262) 2000 E pg. 44
4. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-4) ["MFNominalRange (mfobjects.h) - Win32 apps"](https://docs.microsoft.com/en-US/windows/win32/api/mfobjects/ne-mfobjects-mfnominalrange). *docs.microsoft.com*. Retrieved 10 November 2020.
5. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-5) Charles Poynton, *Digital Video and HDTV*, Chapter 24, pp. 291–292, [Morgan Kaufmann](https://en.wikipedia.org/wiki/Morgan_Kaufmann), 2003.
6. [1](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-0) [2](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-1) [3](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-2) [4](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-3) [5](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-4) [6](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Recommendation2020_6-5) ["BT.2020 : Parameter values for ultra-high definition television systems for production and international programme exchange"](https://www.itu.int/rec/R-REC-BT.2020/en). [International Telecommunication Union](https://en.wikipedia.org/wiki/International_Telecommunication_Union). June 2014. Retrieved 2014-09-08.
7. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-7) ["ITU-T H Suppl. 18"](https://www.itu.int/ITU-T/recommendations/rec.aspx?rec=13441&lang=ru). October 2017. [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[11.1002/1000/13441](https://hdl.handle.net/11.1002%2F1000%2F13441).
8. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-BT2246_8-0) ["BT.2246-8 (03/2023) The present state of ultra-high definition television"](https://www.itu.int/pub/R-REP-BT.2246-8-2023). *ITU*.
9. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-chromaSub_9-0) ["Subsampling in ICtCp vs YCbCr"](https://web.archive.org/web/20181013172410/https://www.dolby.com/us/en/technologies/dolby-vision/ictcp_vs_ycbcr-subsampling.pdf) (PDF). Dolby Laboratories, Inc. Archived from [the original](https://www.dolby.com/us/en/technologies/dolby-vision/ictcp_vs_ycbcr-subsampling.pdf) (PDF) on 13 October 2018.
10. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-10) [JPEG File Interchange Format Version 1.02](http://www.w3.org/Graphics/JPEG/jfif3.pdf)
11. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-11) [*T.871: Information technology – Digital compression and coding of continuous-tone still images: JPEG File Interchange Format (JFIF)*](http://www.itu.int/rec/T-REC-T.871). [ITU-T](https://en.wikipedia.org/wiki/ITU-T). September 11, 2012. Retrieved 2016-07-25.
12. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-12) See libjpeg-turbo documentation for: [CS\_YCCK](https://github.com/libjpeg-turbo/libjpeg-turbo/blob/6b9e3b04008165260a13f77cf235170438d5adf8/java/org/libjpegturbo/turbojpeg/TJ.java#L402) 'YCCK (AKA "YCbCrK") is not an absolute colorspace but rather a mathematical transformation of CMYK designed solely for storage and transmission', [cmyk\_ycck\_convert()](https://github.com/libjpeg-turbo/libjpeg-turbo/blob/6b9e3b04008165260a13f77cf235170438d5adf8/jccolor.c#L396)
13. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-13) ["Full Non-Branded Delivery Specification v9.2"](https://partnerhelp.netflixstudios.com/hc/en-us/articles/215148917-Full-Non-Branded-Delivery-Specification-v9-2). *Netflix | Partner Help Center*. Retrieved 2022-09-24.
14. [1](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Keith_14-0) [2](http://en.wikipedia.org/wiki/YCbCr#cite_ref-Keith_14-1) Jack, Keith (1993). [*Video Demystified*](https://archive.org/details/videodemystified00jack). HighText Publications. p. 30. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-878707-09-4](https://en.wikipedia.org/wiki/Special:BookSources/1-878707-09-4).
15. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-15) ["Use libjpeg-turbo for YUV->RGB conversion in jpeg encoder · google/skia@c7d01d3"](https://github.com/google/skia/commit/c7d01d3e1d3621907c27b283fb7f8b6e177c629d). *GitHub*.
16. [1](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.types_16-0) [2](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.types_16-1) [msdn.microsoft.com, YUV Video Subtypes](<http://msdn.microsoft.com/en-us/library/windows/desktop/dd391027(v=vs.85).aspx>)
17. [1](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.8rec_17-0) [2](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.8rec_17-1) [3](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.8rec_17-2) [4](http://en.wikipedia.org/wiki/YCbCr#cite_ref-msdn.8rec_17-3) [msdn.microsoft.com, Recommended 8-Bit YUV Formats for Video Rendering](<http://msdn.microsoft.com/de-de/library/windows/desktop/dd206750(v=vs.85).aspx>)
18. [1](http://en.wikipedia.org/wiki/YCbCr#cite_ref-v4l2_18-0) [2](http://en.wikipedia.org/wiki/YCbCr#cite_ref-v4l2_18-1) ["2.7.1.1. Packed YUV formats — The Linux Kernel documentation"](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-packed-yuv.html). *docs.kernel.org*.
19. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-vlc-yuv420_19-0) ["VideoLAN Wiki: YUV"](https://wiki.videolan.org/YUV#YV12). *wiki.videolan.org*.
20. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-20) [fourcc.com YUV pixel formas](https://fourcc.org/yuv.php#NV21)
21. [↑](http://en.wikipedia.org/wiki/YCbCr#cite_ref-v4l2.planar_21-0) ["2.7.1.2. Planar YUV formats — The Linux Kernel documentation"](https://docs.kernel.org/userspace-api/media/v4l/pixfmt-yuv-planar.html). *docs.kernel.org*.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=YCbCr&action=edit&section=21)\]

- [Y′CbCr calculator](https://res18h39.netlify.app/color), including BT.1886
- [Charles Poynton — Color FAQ](https://poynton.ca/ColorFAQ.html)
- [Charles Poynton — Video engineering](https://www.poynton.ca/Poynton-video-eng.html)
- [Color Space Visualization](http://www.couleur.org/index.php?page=transformations#YCbCr) [Archived](https://web.archive.org/web/20081207014820/http://www.couleur.org/index.php?page=transformations#YCbCr) 2008-12-07 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [YUV, YCbCr, YPbPr color spaces.](https://discoverybiz.net/enu0/faq/faq_YUV_YCbCr_YPbPr.html)
- [YCbCr Definition](https://api.video/what-is/ycbcr)

Software resources for packed pixels:

- Kohn, Mike. [Y′UV422 to RGB using SSE/Assembly](https://www.mikekohn.net/stuff/image_processing.php)
- [libyuv](https://chromium.googlesource.com/libyuv/libyuv/)
- [pixfc-sse](https://code.google.com/p/pixfc-sse/) – C library of SSE-optimized color format conversions
- [YUV files](https://web.archive.org/web/20190220164028/http://www.sunrayimage.com/examples.html) – Sample / Demo YUV/RGB video files in many YUV formats, help you for the testing.
