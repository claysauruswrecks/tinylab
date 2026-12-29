---
source_url: http://en.wikipedia.org/wiki/Gamma_correction
ingested: 2026-12-28
kind: web-capture
title: "Gamma correction"
sha256: a40aa2374dcff43ded9337102e347757ac343f7691dcf517c4bb9cfe87b0c7e2
---
# Gamma correction

**Gamma correction** or **gamma** is a [nonlinear](https://en.wikipedia.org/wiki/Nonlinear) operation used to encode and decode [luminance](https://en.wikipedia.org/wiki/Relative_luminance) in [video](https://en.wikipedia.org/wiki/Video) or [images](https://en.wikipedia.org/wiki/Image#still_image).[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)

Gamma correction is, in the simplest cases, defined by the following [power-law](https://en.wikipedia.org/wiki/Power-law) expression:

where the non-negative real input value  is raised to the power  and multiplied by the constant *A* to get the output value . In the common case of *A* = 1, inputs and outputs are typically in the range 0–1.

A gamma value  is sometimes called an *encoding gamma*, and the process of encoding with this compressive power-law nonlinearity is called **gamma compression**; conversely, a gamma value  is called a *decoding gamma*, and the application of the expansive power-law nonlinearity is called **gamma expansion**.

## Explanation

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=1)\]

Gamma encoding of images is used to optimize the usage of bits when encoding an image, or bandwidth used to transport an image, by taking advantage of the non-linear manner in which humans perceive light and color.<sup>[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)</sup> The human perception of brightness ([lightness](https://en.wikipedia.org/wiki/Lightness)), under common illumination conditions (neither pitch black nor blindingly bright), follows an approximate [power function](https://en.wikipedia.org/wiki/Power_function) (which has no relation to the [gamma function](https://en.wikipedia.org/wiki/Gamma_function)), with greater sensitivity to relative differences between darker tones than between lighter tones, consistent with the [Stevens' power law](https://en.wikipedia.org/wiki/Stevens'_power_law) for brightness perception. If images are not gamma-encoded, they allocate too many bits or too much bandwidth to highlights that humans cannot differentiate, and too few bits or too little bandwidth to shadow values that humans are sensitive to and would require more bits/bandwidth to maintain the same visual quality.[\[2\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-2)[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)<sup>[\[3\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-FQAGamma-3)</sup> Gamma encoding of [floating-point](https://en.wikipedia.org/wiki/Floating-point) images is not required (and may be counterproductive), because the floating-point format already provides a piecewise linear approximation of a logarithmic curve.[\[4\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-4)

Although gamma encoding was developed originally to compensate for the brightness characteristics of [cathode-ray tube](https://en.wikipedia.org/wiki/Cathode-ray_tube) (CRT) displays, that is not its main purpose or advantage in modern systems. In CRT displays, the light intensity varies nonlinearly with the electron-gun voltage. Altering the input signal by gamma compression can cancel this nonlinearity, such that the output picture has the intended luminance. However, the gamma characteristics of the display device do not play a factor in the gamma encoding of images and video. They need gamma encoding to maximize the visual quality of the signal, regardless of the gamma characteristics of the display device.[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)<sup>[\[3\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-FQAGamma-3)</sup> The similarity of CRT physics to the inverse of gamma encoding needed for video transmission was a combination of coincidence and engineering, which simplified the electronics in early television sets.[\[5\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-5)

Photographic film has a much greater ability to record fine differences in shade than can be reproduced on printed paper. Similarly, most video screens are not capable of displaying the range of brightnesses (dynamic range) that can be captured by typical electronic cameras.<sup>[\[6\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-6)</sup>
For this reason, considerable artistic effort is invested in choosing the reduced form in which the original image should be presented. The gamma correction, or contrast selection, is part of the photographic repertoire used to adjust the reproduced image.

Analogously, digital cameras record light using electronic sensors that usually respond linearly. In the process of rendering linear raw data to conventional [RGB](https://en.wikipedia.org/wiki/RGB) data (e.g. for storage into [JPEG](https://en.wikipedia.org/wiki/JPEG) image format), color space transformations and rendering transformations will be performed. In particular, almost all standard [RGB color spaces](https://en.wikipedia.org/wiki/RGB_color_space) and file formats use a non-linear encoding (a gamma compression) of the intended intensities of the [primary colors](https://en.wikipedia.org/wiki/Primary_color) of the photographic reproduction. In addition, the intended reproduction is almost always nonlinearly related to the measured scene intensities, via a [tone reproduction](https://en.wikipedia.org/wiki/Tone_reproduction) nonlinearity.

## Generalized gamma

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=2)\]

The concept of gamma can be applied to any nonlinear relationship. For the [power-law](https://en.wikipedia.org/wiki/Power-law) relationship , the curve on a [log–log plot](https://en.wikipedia.org/wiki/Log–log_plot) is a straight line, with slope everywhere equal to gamma (slope is represented here by the [derivative](https://en.wikipedia.org/wiki/Derivative) operator):

That is, gamma can be visualized as the slope of the input–output curve when plotted on logarithmic axes. For a power-law curve, this slope is constant, but the idea can be extended to any type of curve, in which case gamma (strictly speaking, "point gamma"<sup>[\[7\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-7)</sup>) is defined as the slope of the curve in any particular region.

## Film photography

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=3)\]


When a [photographic film](https://en.wikipedia.org/wiki/Photographic_film) is exposed to light, the result of the exposure can be represented on a graph showing log of [exposure](<https://en.wikipedia.org/wiki/Exposure_(photography)>) on the horizontal axis, and density, or negative log of transmittance, on the vertical axis. For a given film formulation and processing method, this curve is its [characteristic](https://en.wikipedia.org/wiki/Sensitometry) or [Hurter–Driffield curve](https://en.wikipedia.org/wiki/Hurter_and_Driffield).[\[8\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-8)<sup>[\[9\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-kodak-9)</sup> Since both axes use logarithmic units, the slope of the linear section of the curve is called the gamma of the film. Negative film typically has a gamma less than 1;[\[9\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-kodak-9)<sup>[\[10\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-portra160-10)</sup> positive film (slide film, reversal film) typically has a gamma with absolute value greater than 1.[\[11\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-kodachromeProfessionalFilm-11)

## Standard gammas

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=4)\]

### Analog TV

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=5)\]

Output to CRT-based television receivers and monitors does not usually require further gamma correction. The standard video signals that are transmitted or stored in image files incorporate gamma compression matching the gamma expansion of the CRT (although it is not the exact inverse). 
For television signals, gamma values are fixed and defined by the analog video standards. [CCIR System M](https://en.wikipedia.org/wiki/CCIR_System_M), associated with [NTSC](https://en.wikipedia.org/wiki/NTSC) color, use gamma 2.2;  systems [B](https://en.wikipedia.org/wiki/CCIR_System_B)/[G](https://en.wikipedia.org/wiki/CCIR_System_G), [H](https://en.wikipedia.org/wiki/CCIR_System_H), [I](https://en.wikipedia.org/wiki/CCIR_System_I), [D](https://en.wikipedia.org/wiki/CCIR_System_D)/[K](https://en.wikipedia.org/wiki/CCIR_System_K), [K1](https://en.wikipedia.org/wiki/CCIR_System_K1), [L](https://en.wikipedia.org/wiki/CCIR_System_L), M, and [N](https://en.wikipedia.org/wiki/CCIR_System_N), associated with [PAL](https://en.wikipedia.org/wiki/PAL) or [SECAM](https://en.wikipedia.org/wiki/SECAM) color use gamma 2.8.[\[12\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-12)[\[13\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-:0-13)

### Computer displays

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=6)\]

In most computer display systems, images are encoded with a gamma of about 0.45 and decoded with the reciprocal gamma of 2.2. A notable exception, until the release of [Mac OS X 10.6 (Snow Leopard)](https://en.wikipedia.org/wiki/Mac_OS_X_Snow_Leopard) in September 2009, were [Macintosh](https://en.wikipedia.org/wiki/Macintosh) computers, which encoded with a gamma of 0.55 and decoded with a gamma of 1.8. In any case, [binary](https://en.wikipedia.org/wiki/Binary_file) data in still image files (such as JPEG) are explicitly encoded (that is, they carry gamma-encoded values, not linear intensities), as are motion picture files (such as [MPEG](https://en.wikipedia.org/wiki/MPEG)). The system can optionally further manage both cases, through [color management](https://en.wikipedia.org/wiki/Color_management), if a better match to the output device gamma is required.

The [sRGB color space](https://en.wikipedia.org/wiki/SRGB_color_space) standard used with most cameras, PCs, and printers does not use a simple power-law nonlinearity as above, but has a decoding gamma value near 2.2 over much of its range, as shown in the plot to the right/above. Below a compressed value of 0.04045 or a linear intensity of 0.00313, the curve is linear (encoded value proportional to intensity), so *γ* = 1. The dashed black curve behind the red curve is a standard *γ* = 2.2 power-law curve, for comparison.

Gamma correction in computers is used, for example, to display a gamma = 1.8 Apple picture correctly on a gamma = 2.2 PC monitor by changing the image gamma. Another usage is equalizing of the individual color-channel gammas to correct for monitor discrepancies.

## Gamma meta information

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=7)\]

Some picture formats allow an image's intended gamma (of transformations between encoded image samples and light output) to be stored as [metadata](https://en.wikipedia.org/wiki/Metadata), facilitating automatic gamma correction. The [PNG](https://en.wikipedia.org/wiki/PNG) specification includes the gAMA chunk for this purpose<sup>[\[14\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-14)</sup> and with formats such as JPEG and [TIFF](https://en.wikipedia.org/wiki/TIFF) the [Exif](https://en.wikipedia.org/wiki/Exif) Gamma tag can be used. Some formats can specify the ICC profile which includes a transfer function.

These features have historically caused problems, especially on the web. For HTML and CSS colors and JPG or GIF images without attached color profile metadata, popular browsers passed numerical color values to the display without color management, resulting in substantially different appearance between devices; however those same browsers sent images with gamma explicitly set in metadata through color management, and also applied a default gamma to PNG images with metadata omitted. This made it impossible for PNG images to simultaneously match HTML or untagged JPG colors on every device.[\[15\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-15)[\[16\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-16)<sup>[\[17\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-17)</sup> This situation has since improved, as most major browsers now support the gamma setting (or lack of it).[\[18\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-18)[\[19\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-19)

## Power law for video display

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=8)\]

A *gamma characteristic* is a [power-law](https://en.wikipedia.org/wiki/Power-law) relationship that approximates the relationship between the encoded [luma](<https://en.wikipedia.org/wiki/Luma_(video)>) in a [television](https://en.wikipedia.org/wiki/Television) system and the actual desired image luminance.

With this nonlinear relationship, equal steps in encoded luminance correspond roughly to subjectively equal steps in brightness. Ebner and Fairchild[\[20\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-EbnerCIC61998-20)[used an exponent of 0.43](https://en.wikipedia.org/wiki/ICtCp#In_IPT) to convert linear intensity into lightness (luma) for neutrals; the reciprocal, approximately 2.33 (quite close to the 2.2 figure cited for a typical display subsystem), was found to provide approximately optimal perceptual encoding of grays.

The following illustration shows the difference between a scale with linearly-increasing encoded luminance signal (linear gamma-compressed luma input) and a scale with linearly-increasing intensity scale (linear luminance output).

| Linear encoding | *V*<sub>S</sub> = | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 
| Linear intensity | *I* = | 0.0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 | 0.8 | 0.9 | 1.0 | 

On most displays (those with gamma of about 2.2), one can observe that the linear-intensity scale has a large jump in perceived brightness between the intensity values 0.0 and 0.1, while the steps at the higher end of the scale are hardly perceptible. The gamma-encoded scale, which has a nonlinearly-increasing intensity, will show much more even steps in perceived brightness.

A CRT, for example, converts a video signal to light in a nonlinear way, because the electron gun's intensity (brightness) as a function of applied video voltage is nonlinear. The light intensity *I* is related to the source [voltage](https://en.wikipedia.org/wiki/Voltage) *V*<sub>s</sub> according to

where *γ* is the [Greek](https://en.wikipedia.org/wiki/Greek_alphabet) letter [gamma](https://en.wikipedia.org/wiki/Gamma). For a CRT, the gamma that relates brightness to voltage is usually in the range 2.35 to 2.55; video [look-up tables](https://en.wikipedia.org/wiki/Look-up_table) in computers usually adjust the system gamma to the range 1.8 to 2.2,<sup>[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)</sup> which is in the region that makes a uniform encoding difference give approximately uniform perceptual brightness difference, as illustrated in the diagram at the top of this section.

For simplicity, consider the example of a monochrome CRT. In this case, when a video signal of 0.5 (representing a mid-gray) is fed to the display, the intensity or brightness is about 0.22 (resulting in a mid-gray, about 22% the intensity of white). Pure black (0.0) and pure white (1.0) are the only shades that are unaffected by gamma.

To compensate for this effect, the inverse transfer function (gamma correction) is sometimes applied to the video signal so that the end-to-end response is linear. In other words, the transmitted signal is deliberately distorted so that, after it has been distorted again by the display device, the viewer sees the correct brightness. The inverse of the function above is

where *V*<sub>c</sub> is the corrected voltage, and *V*<sub>s</sub> is the source voltage, for example, from an [image sensor](https://en.wikipedia.org/wiki/Image_sensor) that converts photocharge linearly to a voltage. In our CRT example 1/*γ* is 1/2.2 ≈ 0.45.

A color CRT receives three video signals (red, green, and blue) and in general each color has its own value of gamma, denoted *γ*<sub>*R*</sub>, *γ*<sub>*G*</sub> or *γ*<sub>*B*</sub>. However, in simple display systems, a single value of *γ* is used for all three colors.

Other display devices have different values of gamma: for example, a [Game Boy Advance](https://en.wikipedia.org/wiki/Game_Boy_Advance) display has a gamma between 3 and 4 depending on lighting conditions. In LCDs such as those on laptop computers, the relation between the signal voltage *V*<sub>s</sub> and the intensity *I* is very nonlinear and cannot be described with gamma value. However, such displays apply a correction onto the signal voltage in order to approximately get a standard *γ* = 2.5 behavior. In [NTSC](https://en.wikipedia.org/wiki/NTSC) [television](https://en.wikipedia.org/wiki/Television) recording, *γ* = 2.2.

The power-law function, or its inverse, has a slope of infinity at zero. This leads to problems in converting from and to a gamma colorspace. For this reason most formally defined colorspaces such as [sRGB](https://en.wikipedia.org/wiki/SRGB) will define a straight-line segment near zero and add raising *x* + *K* (where *K* is a constant) to a power so the curve has continuous slope. This straight line does not represent what the CRT does, but does make the rest of the curve more closely match the effect of ambient light on the CRT. In such expressions the exponent is *not* the gamma; for instance, the sRGB function uses a power of 2.4 in it, but more closely resembles a power-law function with an exponent of 2.2, without a linear portion.

## Methods to perform display gamma correction in computing

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=9)\]

Up to four elements can be manipulated in order to achieve gamma encoding to correct the image to be shown on a typical 2.2- or 1.8-gamma computer display:

- The pixel's intensity values in a given image file; that is, the binary pixel values are stored in the file in such way that they represent the light intensity via gamma-compressed values instead of a linear encoding. This is done systematically with digital video files (as those in a [DVD](https://en.wikipedia.org/wiki/DVD) movie), in order to minimize the gamma-decoding step while playing, and maximize image quality for the given storage. Similarly, pixel values in standard image file formats are usually gamma-compensated, either for sRGB gamma (or equivalent, an approximation of typical of legacy monitor gammas), or according to some gamma specified by metadata such as an [ICC profile](https://en.wikipedia.org/wiki/ICC_profile). If the encoding gamma does not match the reproduction system's gamma, further correction may be done, either on display or to create a modified image file with a different profile.
- The rendering software writes gamma-encoded pixel binary values directly to the video memory (when [highcolor](https://en.wikipedia.org/wiki/Highcolor)/[truecolor](<https://en.wikipedia.org/wiki/Color_depth#True_color_(24-bit)>) modes are used) or in the [CLUT](https://en.wikipedia.org/wiki/CLUT) [hardware registers](https://en.wikipedia.org/wiki/Hardware_register) (when [indexed color](https://en.wikipedia.org/wiki/Indexed_color) modes are used) of the [display adapter](https://en.wikipedia.org/wiki/Display_adapter). They drive [digital-to-analog converters](https://en.wikipedia.org/wiki/Digital-to-analog_converter) (DAC) which output the proportional voltages to the display. For example, when using [24-bit RGB](https://en.wikipedia.org/wiki/List_of_monochrome_and_RGB_color_formats#24-bit_RGB) color (8 bits per channel), writing a value of 128 (rounded midpoint of the 0–255 [byte](https://en.wikipedia.org/wiki/Byte) range) in video memory it outputs the proportional ≈ 0.5 voltage to the display, which it is shown darker due to the monitor behavior. Alternatively, to achieve ≈ 50% intensity, a gamma-encoded [look-up table](https://en.wikipedia.org/wiki/Look-up_table) can be applied to write a value near to 187 instead of 128 by the rendering software.
- Modern display adapters have dedicated calibrating CLUTs, which can be loaded once with the appropriate gamma-correction [look-up table](https://en.wikipedia.org/wiki/Look-up_table) in order to modify the encoded signals digitally before the DACs that output voltages to the monitor.<sup>[\[21\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-21)</sup> Setting up these tables to be correct is called *hardware calibration*.<sup>[\[22\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-cm-22)</sup>
- Some modern monitors allow the user to manipulate their gamma behavior (as if it were merely another brightness/contrast-like setting), encoding the input signals by themselves before they are displayed on screen. This is also a *calibration by hardware* technique but it is performed on the analog electric signals instead of remapping the digital values, as in the previous cases.

In a correctly calibrated system, each component will have a specified gamma for its input and/or output encodings.<sup>[\[22\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-cm-22)</sup> Stages may change the gamma to correct for different requirements, and finally the output device will do gamma decoding or correction as needed, to get to a linear intensity domain. All the encoding and correction methods can be arbitrarily superimposed, without mutual knowledge of this fact among the different elements; if done incorrectly, these conversions can lead to highly distorted results, but if done correctly as dictated by standards and conventions will lead to a properly functioning system.

In a typical system, for example from camera through JPEG file to display, the role of gamma correction will involve several cooperating parts. The camera encodes its rendered image into the JPEG file using one of the standard gamma values such as 2.2, for storage and transmission. The display computer may use a [color management](https://en.wikipedia.org/wiki/Color_management) engine to convert to a different color space (such as older Macintosh's *γ* = 1.8 color space) before putting pixel values into its video memory. The monitor may do its own gamma correction to match the CRT gamma to that used by the video system. Coordinating the components via standard interfaces with default standard gamma values makes it possible to get such system properly configured.

## Simple monitor tests

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=10)\]

This procedure is useful for making a monitor display images approximately correctly, on systems in which profiles are not used (for example, the Firefox browser prior to version 3.0 and many others) or in systems that assume untagged source images are in the sRGB colorspace.

In the test pattern, the intensity of each solid color bar is intended to be the average of the intensities in the surrounding dotted dither; therefore, ideally, the solid areas and the dithers should appear equally bright in a system properly adjusted to the indicated gamma.

Normally a graphics card has contrast and brightness control and a [transmissive LCD](https://en.wikipedia.org/wiki/Transflective_liquid-crystal_display) monitor has contrast, brightness, and [backlight](https://en.wikipedia.org/wiki/Backlight) control.  Graphics card and monitor contrast and brightness have an influence on effective gamma, and should not be changed after gamma correction is completed.

The top two bars of the test image help to set correct contrast and brightness values. There are eight three-digit numbers in each bar. A good monitor with proper calibration shows the six numbers on the right in both bars; a cheap monitor shows only four numbers.

Given a desired display-system gamma, if the observer sees the same brightness in the checkered part and in the homogeneous part of every colored area, then the gamma correction is approximately correct.[\[23\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-23)[\[24\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-24)<sup>[\[25\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-25)</sup> In many cases the gamma correction values for the primary colors are slightly different.

Setting the [color temperature](https://en.wikipedia.org/wiki/Color_temperature) or [white point](https://en.wikipedia.org/wiki/White_point) is the next step in monitor adjustment.

Before gamma correction the desired gamma and [color temperature](https://en.wikipedia.org/wiki/Color_temperature) should be set using the monitor controls. Using the controls for gamma, contrast and brightness, the gamma correction on an [LCD](https://en.wikipedia.org/wiki/LCD) can only be done for one specific vertical viewing angle, which implies one specific horizontal line on the monitor, at one specific brightness and contrast level. An [ICC profile](https://en.wikipedia.org/wiki/ICC_profile) allows one to adjust the monitor for several brightness levels. The quality (and price) of the monitor determines how much deviation of this operating point still gives a satisfactory gamma correction. [Twisted nematic](https://en.wikipedia.org/wiki/Twisted_nematic) (TN) displays with 6-bit [color depth](https://en.wikipedia.org/wiki/Color_depth) per primary color have lowest quality. [In-plane switching](https://en.wikipedia.org/wiki/In-plane_switching) (IPS) displays with typically 8-bit color depth are better. Good monitors have 10-bit color depth, have hardware [color management](https://en.wikipedia.org/wiki/Color_management) and allow hardware calibration with a [tristimulus colorimeter](https://en.wikipedia.org/wiki/Tristimulus_colorimeter). Often a 6bit plus [FRC](https://en.wikipedia.org/wiki/Frame_rate_control) panel is sold as 8bit and a 8bit plus FRC panel is sold as 10bit. FRC is no true replacement for more bits. The 24-bit and 32-bit color depth formats have 8 bits per primary color.

With Microsoft [Windows 7](https://en.wikipedia.org/wiki/Windows_7) and above the user can set the gamma correction through the display color calibration tool dccw.exe or other programs.[\[26\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-26)[\[27\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-27)<sup>[\[28\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-28)</sup> These programs create an [ICC profile](https://en.wikipedia.org/wiki/ICC_profile) file and load it as default. This makes [color management](https://en.wikipedia.org/wiki/Color_management) easy.<sup>[\[29\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-29)</sup> Increase the gamma slider in the dccw program until the last colored area, often the green color, has the same brightness in checkered and homogeneous area. Use the color balance or individual colors gamma correction sliders in the gamma correction programs to adjust the two other colors. Some old graphics card drivers do not load the [color Look Up Table](https://en.wikipedia.org/wiki/Color_Look_Up_Table) correctly after waking up from standby or hibernate mode and show wrong gamma. In this case update the graphics card driver.

On some operating systems running the [X Window System](https://en.wikipedia.org/wiki/X_Window_System), one can set the gamma correction factor (applied to the existing gamma value) by issuing the command `xgamma -gamma 0.9` for setting gamma correction factor to 0.9, and `xgamma` for querying current value of that factor (the default is 1.0). In [macOS](https://en.wikipedia.org/wiki/MacOS) systems, the gamma and other related screen calibrations are made through the System Preferences.

### Scaling and blending

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=11)\]

*Generally,* operations on pixel values should be performed in "linear light" (gamma 1). Eric Brasseur discusses the issue at length and provides test images.<sup>[\[30\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-30)</sup> They serve to point out a widespread problem: Many programs perform scaling in a color space with gamma, instead of a physically correct linear space. The test images are constructed so as to have a drastically different appearance when downsampled incorrectly. Jonas Berlin has created a "your scaling software sucks/rules" image based on this principle.[\[31\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-31)

In addition to scaling, the problem also applies to other forms of [downsampling](<https://en.wikipedia.org/wiki/Resampling_(bitmap)>) (scaling down), such as [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling) in JPEG's gamma-enabled [Y′CbCr](https://en.wikipedia.org/wiki/Y′CbCr).[\[32\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-32)[WebP](https://en.wikipedia.org/wiki/WebP) solves this problem by calculating the chroma averages in linear space then converting back to a gamma-enabled space; an iterative solution is used for larger images. The same *sharp YUV* (formerly *smart YUV*) code is used in sjpeg and optionally in [AVIF](https://en.wikipedia.org/wiki/AVIF). Kornelski provides a simpler approximation by luma-based weighted average.[\[33\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-33)[Alpha compositing](https://en.wikipedia.org/wiki/Alpha_compositing), [color gradients](https://en.wikipedia.org/wiki/Color_gradient), and 3D rendering are also affected by this issue.[\[34\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-34)[\[35\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-35)

Paradoxically, when upsampling (scaling up) an image, the result processed in a "wrong" (non-physical) gamma color space is often more aesthetically pleasing.<sup>[\[36\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-36)</sup> This is because resampling filters with negative lobes like [Mitchell–Netravali](https://en.wikipedia.org/wiki/Mitchell–Netravali_filters) and [Lanczos](https://en.wikipedia.org/wiki/Lanczos_resampling) create [ringing artifacts](https://en.wikipedia.org/wiki/Ringing_artifacts) linearly even though human perception is non-linear and better approximated by gamma. (Emulating "stepping back," which motivates downsampling in linear light (gamma=1), does not apply when upsampling.) A related method of reducing the visibility of ringing artifacts consists of using a [sigmoidal](https://en.wikipedia.org/wiki/Sigmoid_function) light transfer function as pioneered by [ImageMagick](https://en.wikipedia.org/wiki/ImageMagick) and [GIMP](https://en.wikipedia.org/wiki/GIMP)'s LoHalo filter and adapted to video upsampling by [madVR](https://en.wikipedia.org/wiki/Video_renderer), [AviSynth](https://en.wikipedia.org/wiki/AviSynth) and [Mpv](<https://en.wikipedia.org/wiki/Mpv_(media_player)>).[\[37\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-37)[\[38\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-38)[\[39\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-39)[\[40\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-40)[\[41\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-41)

Inverting a high-contrast image (such as text) by doing 1-x looks correct (same weight of the letters) in a gamma space. Also several of the "Photoshop operations" (overlay, hard light, soft light, etc) were designed to work in gamma space and look incorrect in linear space. These functions must be adjusted to work in a different gamma or linear space. Programmers must also watch out for whether "premultiplication" by the alpha was done before or after converting to the stored space, and whether the alpha channel itself is linear or gamma corrected.

## Terminology

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=12)\]

The term [intensity](https://en.wikipedia.org/wiki/Luminous_exitance) refers strictly to the amount of light that is emitted per unit of time and per unit of surface, in units of [lux](https://en.wikipedia.org/wiki/Lux). Note, however, that in many fields of science this quantity is called [luminous exitance](https://en.wikipedia.org/wiki/Luminous_exitance), as opposed to [luminous intensity](https://en.wikipedia.org/wiki/Luminous_intensity), which is a different quantity. These distinctions, however, are largely irrelevant to gamma compression, which is applicable to any sort of normalized linear intensity-like scale.

"Luminance" can mean several things even within the context of video and imaging:

- *[luminance](https://en.wikipedia.org/wiki/Luminance)* is the photometric brightness of an object (in units of [cd](https://en.wikipedia.org/wiki/Candela)/m<sup>2</sup>), taking into account the wavelength-dependent sensitivity of the human eye (the [photopic curve](https://en.wikipedia.org/wiki/Photopic_vision));
- *[relative luminance](https://en.wikipedia.org/wiki/Relative_luminance)* is the luminance relative to a white level, used in a color-space encoding;
- *[luma](<https://en.wikipedia.org/wiki/Luma_(video)>)* is the encoded video brightness signal, i.e., similar to the signal voltage *V*<sub>*S*</sub>.

One contrasts relative luminance in the sense of color (no gamma compression) with luma in the sense of video (with gamma compression), and denote relative luminance by *Y* and luma by *Y*′, the prime symbol (′) denoting gamma compression.<sup>[\[42\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-42)</sup> Note that luma is not directly calculated from luminance, it is the (somewhat arbitrary) weighted sum of gamma-compressed RGB components.[\[1\]](http://en.wikipedia.org/wiki/Gamma_correction#cite_note-poynton-1)

Likewise, *[brightness](https://en.wikipedia.org/wiki/Brightness)* is sometimes applied to various measures, including light levels, though it more properly applies to a subjective visual attribute.

Gamma correction is a type of power-law function whose exponent is the [Greek letter](https://en.wikipedia.org/wiki/Greek_letter) [gamma](https://en.wikipedia.org/wiki/Gamma) (*γ*). It should not be confused with the mathematical [Gamma function](https://en.wikipedia.org/wiki/Gamma_function). The lower case gamma, *γ*, is a [parameter](https://en.wikipedia.org/wiki/Parameter) of the former; the upper case letter, Γ, is the name of (and symbol used for) the latter (as in Γ(*x*)). To use the word "function" in conjunction with gamma correction, one may avoid confusion by saying "generalized power-law function".

Without context, a value labeled gamma might be either the encoding or the decoding value. Caution must be taken to correctly interpret the value as that to be applied-to-compensate or to be compensated-by-applying its inverse. In common parlance, in many occasions the decoding value (as 2.2) is employed as if it were the encoding value, instead of its inverse (1/2.2 in this case), which is the *real* value that must be applied to encode gamma.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=13)\]

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=14)\]

1. [1](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-0) [2](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-1) [3](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-2) [4](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-3) [5](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-4) [6](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-poynton_1-5) Charles A. Poynton (2003). [*Digital Video and HDTV: Algorithms and Interfaces*](https://books.google.com/books?id=ra1lcAwgvq4C&q=gamma-encoding&pg=RA1-PA630). Morgan Kaufmann. pp. 260, 630. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-55860-792-7](https://en.wikipedia.org/wiki/Special:BookSources/1-55860-792-7).
2. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-2) ["PNG Specification 13. Appendix: Gamma Tutorial"](http://www.w3.org/TR/PNG-GammaAppendix.html). W3C. 1996-10-01. Retrieved 2018-12-03. What is gamma correction?
3. [1](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-FQAGamma_3-0) [2](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-FQAGamma_3-1) [Charles Poynton (2010). Frequently Questioned Answers about Gamma.](http://www.poynton.com/notes/color/GammaFQA.html)
4. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-4) Erik Reinhard; Wolfgang Heidrich; Paul Debevec; Sumanta Pattanaik; Greg Ward; Karol Myszkowski (2010). [*High Dynamic Range Imaging: Acquisition, Display, and Image-Based Lighting*](https://books.google.com/books?id=w1i_1kejoYcC&pg=PA82). Morgan Kaufmann. p. 82. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780080957111](https://en.wikipedia.org/wiki/Special:BookSources/9780080957111).
5. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-5) McKesson, Jason L. ["Chapter 12. Dynamic Range – Linearity and Gamma"](https://web.archive.org/web/20130718042406/http://www.arcsynthesis.org/gltut/Illumination/Tut12%20Monitors%20and%20Gamma.html). *Learning Modern 3D Graphics Programming*. Archived from [the original](http://www.arcsynthesis.org/gltut/Illumination/Tut12%20Monitors%20and%20Gamma.html) on 18 July 2013. Retrieved 11 July 2013.
6. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-6) Peter Hodges (2004). [*An introduction to video and audio measurement*](https://books.google.com/books?id=Fmd0lbD32R0C&pg=PA174) (3rd ed.). Elsevier. p. 174. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-240-80621-1](https://en.wikipedia.org/wiki/Special:BookSources/978-0-240-80621-1).
7. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-7) R. W. G. Hunt, *The Reproduction of Colour*, 6th Ed., p. 48.
8. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-8) Kodak, "Basic sensitometry and characteristics of film" [Archived](https://web.archive.org/web/20120820051450/http://motion.kodak.com/motion/uploadedFiles/US_plugins_acrobat_en_motion_newsletters_filmEss_06_Characteristics_of_Film.pdf) 2012-08-20 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine): "A characteristic curve is like a film's fingerprint."
9. [1](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-kodak_9-0) [2](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-kodak_9-1) ["Kodak Professional Tri-X 320 and 400 Films"](https://web.archive.org/web/20090802104632/http://www.kodak.com/global/en/professional/support/techPubs/f4017/f4017.jhtml). [Eastman Kodak Company](https://en.wikipedia.org/wiki/Eastman_Kodak_Company). May 2007. Archived from [the original](http://www.kodak.com/global/en/professional/support/techPubs/f4017/f4017.jhtml) (PDF) on 2009-08-02. Retrieved 2015-01-03.
10. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-portra160_10-0) ["KODAK PROFESSIONAL PORTRA 160 Film"](http://imaging.kodakalaris.com/sites/prod/files/files/products/e4051_portra_160.pdf) (PDF). *imaging.kodakalaris.com*. kodak. Retrieved 29 January 2019.
11. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-kodachromeProfessionalFilm_11-0) ["KODACHROME 25, 64, and 200 Professional Film"](http://wwwuk.kodak.com/global/en/professional/support/techPubs/e55/e55.pdf) (PDF). *wwwuk.kodak.com*. Kodak. Retrieved 29 January 2019.
12. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-12) "11A: Characteristics of systems for monochrome and color television". [*Reports of the CCIR, 1990: Also Decisions : XVIIth Plenary Assembly, Dusseldorf*](https://search.itu.int/history/HistoryDigitalCollectionDocLibrary/4.283.43.en.1030.pdf) (PDF). International Radio Consultative Committee. 1990.
13. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-:0_13-0) [*Rec. ITU-R BT.470-6 - Conventional Television Systems*](https://www.itu.int/dms_pubrec/itu-r/rec/bt/R-REC-BT.470-6-199811-S!!PDF-E.pdf#page=9) (PDF). ITU-R. 1998. p. 9.
14. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-14) ["Portable Network Graphics (PNG) Specification (Second Edition)"](https://www.w3.org/TR/PNG). *www.w3.org*. [World Wide Web Consortium](https://en.wikipedia.org/wiki/World_Wide_Web_Consortium). Retrieved 2020-01-25.
15. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-15) Sivonen, Henri (2010-03-31). ["The Sad Story of PNG Gamma "Correction""](https://hsivonen.fi/png-gamma/). *hsivonen.fi*. Retrieved 2021-01-25.
16. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-16) Nicol, Jonathan (December 2006). ["Fixing PNG Gamma"](https://jonathannicol.com/blog/2006/12/01/fixing-png-gamma/).
17. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-17) Roelofs, Greg (2005-08-21). ["Browser Gamma-Consistency Test"](http://www.libpng.org/pub/png/colorcube/gamma-consistency-test.html). *www.libpng.org*. Retrieved 2020-01-25.
18. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-18) ["Gamma Test Page: Gamma-labelled PNGs (1/1.6) on HTML Colors"](http://www.libpng.org/pub/png/colorcube/colorcube-pngs-gamma16.html). *www.libpng.org*. Retrieved 2023-07-26.
19. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-19) ["Browser gamma test"](https://pmt.sourceforge.io/gamma_test/).
20. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-EbnerCIC61998_20-0) Fritz Ebner and Mark D Fairchild, "Development and testing of a color space (IPT) with improved hue uniformity," *Proceedings of IS&T/SID's Sixth Color Imaging Conference,* p 8-13 (1998).
21. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-21) [*SetDeviceGammaRamp*, the Win32 API to download arbitrary gamma ramps to display hardware](http://msdn2.microsoft.com/en-us/library/ms536529.aspx)
22. [1](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-cm_22-0) [2](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-cm_22-1) [Jonathan Sachs (2003). Color Management. Digital Light & Color.](http://ftp2.bmtmicro.com/dlc/Color%20Management.pdf) [Archived](https://web.archive.org/web/20080704074540/http://ftp2.bmtmicro.com/dlc/Color%20Management.pdf) 2008-07-04 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
23. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-23) Koren, Norman. ["Monitor calibration and gamma"](http://www.normankoren.com/makingfineprints1A.html#gammachart). Retrieved 2018-12-10. The chart below enables you to set the black level (brightness) and estimate display gamma over a range of 1 to 3 with precison \[*sic*\] better than 0.1.
24. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-24) Nienhuys, Han-Kwang (2008). ["Gamma calibration"](http://www.lagom.nl/lcd-test/gamma_calibration.php). Retrieved 2018-11-30. The reason for using 48% rather than 50% as a luminance is that many LCD screens have saturation issues in the last 5 percent of their brightness range that would distort the gamma measurement.
25. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-25) Andrews, Peter. ["The Monitor calibration and Gamma assessment page"](http://www.photoscientia.co.uk/Gamma.htm). Retrieved 2018-11-30. the problem is caused by the risetime of most monitor hardware not being sufficiently fast to turn from full black to full white in the space of a single pixel, or even two, in some cases.
26. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-26) ["Get the best display on your monitor - Calibrate your display"](https://support.microsoft.com/en-us/help/14217/windows-8-get-best-display-on-your-monitor). Microsoft. Retrieved 2018-12-10. If you have a display calibration device and software, it's a good idea to use them instead of Display Color Calibration because they'll give you better calibration results.
27. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-27) Werle, Eberhard. ["Quickgamma"](https://www.quickgamma.de/indexen.html). Retrieved 2018-12-10. QuickGamma is a small utility program to calibrate a monitor on the fly without having to buy expensive hardware tools.
28. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-28) Walters, Mike. ["Monitor Calibration Wizard"](http://www.hex2bit.com/products/product_mcw.html). Retrieved 2018-12-10. Easy wizard for creating color profiles for you monitor.
29. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-29) ["About Color Management"](https://support.microsoft.com/en-gb/help/4462979/windows-about-color-management). Microsoft. Retrieved 2018-12-10. Usually Windows handles this on its own
30. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-30) Brasseur, Eric (August 2007). ["Gamma error in picture scaling"](http://www.ericbrasseur.org/gamma.html). Retrieved 22 March 2020. Technically speaking, the problem is that 'the computations are performed as if the scale of brightnesses was linear while in fact it is a power scale.' In mathematical terms: 'a gamma of 1.0 is assumed while it is 2.2.' Lots of filters, plug-ins and scripts make the same error.
31. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-31) Brasseur, Eric. ["Gamma error in picture scaling, Acknowledgements"](http://www.ericbrasseur.org/gamma.html#acknowledgments). Jonas Berlin sent this image. Scale it down 1:2 with your software...
32. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-32) Chan, Glenn (May 2008). ["Toward Better Chroma Subsampling: Recipient of the 2007 SMPTE Student Paper Award"](https://doi.org/10.5594%2FJ15100). *SMPTE Motion Imaging Journal*. **117** (4): 39–45. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.5594/J15100](https://doi.org/10.5594%2FJ15100).
33. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-33) ["Gamma-correct chroma subsampling · Issue #193 · mozilla/mozjpeg"](https://github.com/mozilla/mozjpeg/issues/193). *GitHub*.
34. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-34) Archived at [Ghostarchive](https://ghostarchive.org/varchive/youtube/20211211/LKnqECcg6Gw) and the [Wayback Machine](https://web.archive.org/web/20150321235204/https://www.youtube.com/watch?v=LKnqECcg6Gw): Minute Physics (March 20, 2015). ["Computer Color is Broken"](https://www.youtube.com/watch?v=LKnqECcg6Gw). *[YouTube](https://en.wikipedia.org/wiki/YouTube)*.
35. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-35) Novak, John (September 21, 2016). ["What every coder should know about gamma"](https://blog.johnnovak.net/2016/09/21/what-every-coder-should-know-about-gamma/).
36. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-36) Nicolas Robidoux. ["Re: Enlarge with sRGB, RGB, LAB, LUV, XYZ, sigmoidal...?"](https://legacy.imagemagick.org/discourse-server/viewtopic.php?p=89754#p89754). *ImageMagick discourse server*. Generally, the linear light colour spaces (linear RGB and XYZ) produce exaggerated dark halos, and the "perceptual" colour spaces (sRGB, LAB, LUV) produce exaggerated light halos. If you think about it for a minute, this makes complete sense, because the perceptual colour spaces pack lots of bits at the darker end of the intensity spectrum, and "hollow out" the lighter end, so as to mimick the HVS (Human Visual System). So, 1 unit of dark overshoot gets you less "far" in sRGB than in linear RGB, but 1 unit of light overshoot gets you less "far" in linear RGB than sRGB.
37. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-37) Anthony Thyssen. ["Resizing using a Sigmoidal Colorspace"](https://imagemagick.org/Usage/resize/#resize_sigmoidal). *imagemagick.org*. A new technique has been developed in which rather than trying to resize images in a linear color space, the image is resized in a modified colorspace using the Sigmoidal Color Modifier Operator (-sigmoidal-contrast). This can reduce the clipping of extreme halo or Ringing Artefacts that may develop along very sharp edges.
38. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-38) ["GNOME/gegl: gegl-sampler-lohalo.c"](https://github.com/GNOME/gegl/blob/master/gegl/buffer/gegl-sampler-lohalo.c). *GitHub*. Sigmoidization was invented by N. Robidoux as a method of minimizing the over and undershoots that arise out of filtering with kernel with one more negative lobe. It basically consists of resampling through a colorspace in which gamut extremes are "far" from midtones.
39. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-39) Mathias Rauen. ["madVR - high quality video renderer (GPU) assisted)"](https://forum.doom9.org/showthread.php?p=1595323#post1595323). *forum.doom9.org*. I've now implemented your sigmoid function "stretching" and it seems to work well, from what I can see.
40. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-40) ["Dither tools"](http://avisynth.nl/index.php/Dither_tools#Dither_sigmoid_direct.2C_Dither_sigmoid_inverse). *AviSynth wiki*. Dither\_sigmoid\_inverse applies the inverse sigmoid curve to a clip in linear luminance in order to lessen the ringing when resizing it. Dither\_sigmoid\_direct converts back a clip to linear luminance. The chroma channels remain untouched.
41. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-41) ["mpv-player: options.rst"](https://github.com/mpv-player/mpv/blob/d8c2e33a5d3840045a84cd5fa22c9c601fb1a0ae/DOCS/man/options.rst). *GitHub*. When upscaling, use a sigmoidal color transform to avoid emphasizing ringing artifacts. Enabled by default. This is incompatible with and replaces --linear-upscaling. (Note that sigmoidization also requires linearization, so the LINEAR rendering step fires in both cases)
42. [↑](http://en.wikipedia.org/wiki/Gamma_correction#cite_ref-42) Engineering Guideline EG 28, "Annotated Glossary of Essential Terms for Electronic Production," SMPTE, 1993.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=15)\]

[Gamma correction](https://commons.wikimedia.org/wiki/Category:Gamma%20correction).

### General information

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=16)\]

- [PNG Specification; Version 1.0; 13. Appendix: Gamma Tutorial](http://www.w3.org/TR/PNG-GammaAppendix.html)
- [Rehabilitation of Gamma](http://www.poynton.com/PDFs/Rehabilitation_of_gamma.pdf) by [Charles Poynton](https://en.wikipedia.org/wiki/Charles_Poynton)
- [Frequently Asked Questions about Gamma](http://www.poynton.com/notes/colour_and_gamma/GammaFAQ.html)
- [CGSD – Gamma Correction Home Page](https://web.archive.org/web/20070701001437/http://www.cgsd.com/papers/gamma.html) by Computer Graphics Systems Development Corporation
- Stanford University CS 178 [interactive Flash demo](http://graphics.stanford.edu/courses/cs178/applets/gamma.html) about gamma correction. Last update: March 1, 2012 12:59:45 AM
- [A Standard Default Color Space for the Internet – sRGB](http://www.w3.org/Graphics/Color/sRGB.html), defines and explains *viewing gamma*, *camera gamma*, *CRT gamma*, *LUT gamma* and *display gamma*
- [Alvy Ray Smith](https://en.wikipedia.org/wiki/Alvy_Ray_Smith) (1 September 1995). [*Gamma Correction*](https://www.cs.princeton.edu/courses/archive/fall00/cs426/papers/smith95d.pdf) (PDF) (Technical Memo 9). [Microsoft](https://en.wikipedia.org/wiki/Microsoft).
- [Gamma error in picture scaling by Eric Brasseur](http://www.ericbrasseur.org/gamma.html?i=1)
- [WHAT EVERY CODER SHOULD KNOW ABOUT GAMMA by JOHN NOVAK](http://blog.johnnovak.net/2016/09/21/what-every-coder-should-know-about-gamma/)

### Monitor gamma tools

\[
[edit](http://en.wikipedia.org/w/index.php?title=Gamma_correction&action=edit&section=17)\]

- [The Lagom LCD monitor test pages](http://www.lagom.nl/lcd-test/index.php)
- [The Gamma adjustment page](http://www.photoscientia.co.uk/Gamma.htm)
- [Monitor test pattern](http://www.normankoren.com/makingfineprints1A.html#Monitor_test_pattern) for correct gamma correction (by Norman Koren)
- [QuickGamma](http://www.quickgamma.de/indexen.html)
