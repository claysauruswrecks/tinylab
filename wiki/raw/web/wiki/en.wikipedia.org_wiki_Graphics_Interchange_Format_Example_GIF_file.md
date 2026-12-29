---
source_url: http://en.wikipedia.org/wiki/Graphics_Interchange_Format#Example_GIF_file
ingested: 2026-12-28
kind: web-capture
title: "GIF"
sha256: b45fd537abf2387c53fba11abf51e70b5845301ea7a8bd84f540d62760be1186
---
# GIF

[Graphics Interchange Format](http://en.wikipedia.org/w/index.php?title=Graphics_Interchange_Format&redirect=no))


| GIF |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | `.gif` | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) | `image/gif` | 
| [Type code](https://en.wikipedia.org/wiki/Resource_fork#Types) | `GIFf` | 
| [Uniform Type Identifier (UTI)](https://en.wikipedia.org/wiki/Uniform_Type_Identifier) | com.compuserve.gif | 
| [Magic number](https://en.wikipedia.org/wiki/File_format#Magic_number) | `GIF87a`/`GIF89a` | 
| Developed by | [CompuServe](https://en.wikipedia.org/wiki/CompuServe) | 
| Initial release | 15 June 1987 <sup>[\[1\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-87aSpec-1)</sup> | 
| [Latest release](https://en.wikipedia.org/wiki/Software_release_life_cycle) | 89a 1989<sup>[\[2\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-89aSpec-2)</sup> | 
| Type of format | [lossless](https://en.wikipedia.org/wiki/Lossless_data_compression) [bitmap](https://en.wikipedia.org/wiki/Raster_graphics) [image format](https://en.wikipedia.org/wiki/Graphics_file_format) | 
| Website | [www.w3.org/Graphics/GIF/spec-gif89a.txt](https://www.w3.org/Graphics/GIF/spec-gif89a.txt) | 

The **Graphics Interchange Format** (**GIF**; [/ɡɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) [*GHIF*](https://en.wikipedia.org/wiki/Help:Pronunciation_respelling_key) or [/dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) [*JIF*](https://en.wikipedia.org/wiki/Help:Pronunciation_respelling_key), ) is a [bitmap](https://en.wikipedia.org/wiki/Raster_graphics) [image format](https://en.wikipedia.org/wiki/Image_file_formats) that was developed by a team at the online services provider [CompuServe](https://en.wikipedia.org/wiki/CompuServe) led by American computer scientist [Steve Wilhite](https://en.wikipedia.org/wiki/Steve_Wilhite) and released on June 15, 1987.[\[1\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-87aSpec-1)

The format can contain up to [8 bits per pixel](https://en.wikipedia.org/wiki/8-bit_color), allowing a single image to reference its own [palette](<https://en.wikipedia.org/wiki/Palette_(computing)>) of up to 256 different colors chosen from the [24-bit](https://en.wikipedia.org/wiki/24-bit_color) [RGB color space](https://en.wikipedia.org/wiki/RGB_color_model). It can also represent multiple images in a file, which can be used for [animations](https://en.wikipedia.org/wiki/Animation), and allows a separate palette of up to 256 colors for each frame. These palette limitations make GIF less suitable for reproducing color photographs and other [images with color gradients](https://en.wikipedia.org/wiki/Image_gradient), but well-suited for simpler images such as graphics or logos with solid areas of color.

GIF images are compressed using the [Lempel–Ziv–Welch](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) (LZW) [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) technique to reduce the file size without degrading the visual quality. While once in widespread usage on the [World Wide Web](https://en.wikipedia.org/wiki/World_Wide_Web) because of its wide implementation and portability between applications and operating systems, usage of the format has declined for space and quality reasons, often being replaced with newer formats such as [PNG](https://en.wikipedia.org/wiki/PNG) for static images and [MP4](https://en.wikipedia.org/wiki/MP4_file_format) for videos. In this context, short video clips are sometimes termed "GIFs" despite having no relation to the original file format.[\[3\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-3)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=1)\]

[CompuServe](https://en.wikipedia.org/wiki/CompuServe) introduced GIF on 15 June 1987 to provide a color image format for their file downloading areas. This replaced their earlier [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) format, which was black and white only. GIF became popular because it used [Lempel–Ziv–Welch](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) [data compression](https://en.wikipedia.org/wiki/Data_compression). Since this was more efficient than the run-length encoding used by [PCX](https://en.wikipedia.org/wiki/PCX) and [MacPaint](https://en.wikipedia.org/wiki/MacPaint), fairly large images could be downloaded reasonably quickly even with slow [modems](https://en.wikipedia.org/wiki/Modem).

The original version of GIF was called 87a.<sup>[\[1\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-87aSpec-1)</sup> This version already supported multiple images in a stream.

In 1989, CompuServe released an enhanced version, called 89a,<sup>[\[2\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-89aSpec-2)</sup> This version added:

- support for animation delays
- [transparent](<https://en.wikipedia.org/wiki/Transparency_(graphic)>) background colors
- storage of application-specific metadata
- allowing text labels as text (not embedding them in the graphical data). However, this feature is rarely used. Modern browsers do not support it, and there is little control over fonts and styling.

The two versions can be distinguished by looking at the first six [bytes](https://en.wikipedia.org/wiki/Byte) of the file (the "[magic number](<https://en.wikipedia.org/wiki/Magic_number_(programming)>)" or signature), which, when interpreted as [ASCII](https://en.wikipedia.org/wiki/ASCII), read "GIF87a" or "GIF89a", respectively.

CompuServe encouraged the adoption of GIF by providing downloadable conversion utilities for many computers. By December 1987, for example, an [Apple IIGS](https://en.wikipedia.org/wiki/Apple_IIGS) user could view pictures created on an [Atari ST](https://en.wikipedia.org/wiki/Atari_ST) or [Commodore 64](https://en.wikipedia.org/wiki/Commodore_64).<sup>[\[4\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-caa198712-4)</sup> GIF was one of the first two image formats commonly used on Web sites, the other being the black-and-white [XBM](https://en.wikipedia.org/wiki/XBM).[\[5\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-5)

In September 1995, [Netscape Navigator](<https://en.wikipedia.org/wiki/Netscape_(web_browser)#Release_history>) 2.0 added [the ability for animated GIFs to loop](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#Animated_GIF).

While GIF was developed by [CompuServe](https://en.wikipedia.org/wiki/CompuServe), it used the [Lempel–Ziv–Welch](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) (LZW) [lossless data compression](https://en.wikipedia.org/wiki/Lossless_data_compression) algorithm patented by [Unisys](https://en.wikipedia.org/wiki/Unisys) in 1985. Controversy over the licensing agreement between Unisys and CompuServe in 1994 spurred the development of the [Portable Network Graphics](https://en.wikipedia.org/wiki/Portable_Network_Graphics) (PNG) standard. In 2004, all patents relating to the proprietary compression used for GIF expired.

The feature of storing multiple images in one file, accompanied by control data, is used extensively on the Web to produce simple [animations](https://en.wikipedia.org/wiki/Computer_animation).

The optional [interlacing](<https://en.wikipedia.org/wiki/Interlacing_(bitmaps)>) feature, which stores image scan lines out of order in such a fashion that even a partially downloaded image was somewhat recognizable, also helped GIF's popularity,<sup>[\[6\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-6)</sup> as a user could abort the download if it was not what was required.

Support for GIF was added to [Twitter](https://en.wikipedia.org/wiki/Twitter) in 2014,[\[7\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-7)<sup>[\[8\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-8)</sup> to [Facebook](https://en.wikipedia.org/wiki/Facebook) in 2015,[\[9\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-9)<sup>[\[10\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-10)</sup> to [Instagram](https://en.wikipedia.org/wiki/Instagram) in 2018,<sup>[\[11\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-11)</sup> and to YouTube in 2026.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>.

In 2016, the Internet Archive released a searchable library of GIFs from their [GeoCities](https://en.wikipedia.org/wiki/GeoCities) archive.[\[12\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Ghoshal2016-1-12)[\[13\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-gifcities.org-1-13)

## Terminology

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=2)\]

As a [noun](https://en.wikipedia.org/wiki/Noun), the word *GIF* is found in the newer editions of many dictionaries. In 2012, the American wing of the [Oxford University Press](https://en.wikipedia.org/wiki/Oxford_University_Press) recognized *GIF* as a [verb](https://en.wikipedia.org/wiki/Verb) as well, meaning "to create a GIF file", as in "GIFing was the perfect medium for sharing scenes from the [Summer Olympics](https://en.wikipedia.org/wiki/Summer_Olympics)". The press's lexicographers voted it their [word of the year](https://en.wikipedia.org/wiki/Word_of_the_year), saying that GIFs have evolved into "a tool with serious applications including research and journalism".[\[14\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-14)[\[15\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-15)

### Pronunciation

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=3)\]

The pronunciation of the first letter of *GIF* has been disputed since the 1990s. The most common pronunciations in English are [/dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) <sup>[ⓘ](http://en.wikipedia.org/wiki/File:Pronunciation_of_jif.ogg)</sup> (with a [soft *g*](https://en.wikipedia.org/wiki/Voiced_postalveolar_affricate) as in *gin*) and [/ɡɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) <sup>[ⓘ](http://en.wikipedia.org/wiki/File:Pronunciation_of_gif.ogg)</sup> (with a [hard *g*](https://en.wikipedia.org/wiki/Voiced_velar_plosive) as in *gift*), differing in the [phoneme](https://en.wikipedia.org/wiki/Phoneme) represented by the letter *G*. The creators of the format pronounced the acronym *GIF* as [/dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English), with a soft *g*, with Wilhite stating that he intended for the pronunciation to deliberately echo the American [peanut butter](https://en.wikipedia.org/wiki/Peanut_butter) brand [Jif](<https://en.wikipedia.org/wiki/Jif_(peanut_butter)>), and [CompuServe](https://en.wikipedia.org/wiki/CompuServe) employees would often quip "choosy developers choose GIF", a spoof of Jif's television commercials.<sup>[\[16\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-olsen-16)</sup> However, the word is widely pronounced as [/ɡɪf/](https://en.wikipedia.org/wiki/Help:IPA/English), with a [hard *g*](https://en.wikipedia.org/wiki/Voiced_velar_stop),<sup>[\[17\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-BBC20130522-17)</sup> and polls have generally shown that this hard *g* pronunciation is more prevalent.[\[18\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-18)[\[19\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-19)

[Dictionary.com](https://en.wikipedia.org/wiki/Dictionary.com)<sup>[\[20\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-20)</sup> cites both pronunciations, indicating [/dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) as the primary pronunciation, while *Cambridge Dictionary of American English*<sup>[\[21\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-cambridgedict-21)</sup> offers only the hard-*g* pronunciation. [Merriam-Webster's Collegiate Dictionary](https://en.wikipedia.org/wiki/Merriam-Webster's_Collegiate_Dictionary)<sup>[\[22\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-22)</sup> and Oxford Dictionaries cite both pronunciations, but place the hard *g* first: [/ɡɪf, dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English).[\[23\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-oxforddict-23)[\[24\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-24)[\[25\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-25)<sup>[\[26\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-26)</sup> The *[New Oxford American Dictionary](https://en.wikipedia.org/wiki/New_Oxford_American_Dictionary)* gave only [/dʒɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) in its second edition<sup>[\[27\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-27)</sup> but updated it to [/dʒɪf, ɡɪf/](https://en.wikipedia.org/wiki/Help:IPA/English) in the third edition.[\[28\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-28)

The disagreement over the pronunciation has led to a heated Internet debate. On the occasion of receiving a lifetime achievement award at the [2013 Webby Awards](https://en.wikipedia.org/wiki/2013_Webby_Awards) ceremony, Wilhite publicly rejected the hard-*g* pronunciation;[\[17\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-BBC20130522-17)[\[29\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-29)<sup>[\[30\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-LAT20131204-30)</sup> his speech led to more than 17,000 posts on [Twitter](https://en.wikipedia.org/wiki/Twitter) and dozens of news articles.<sup>[\[31\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-31)</sup> The [White House](https://en.wikipedia.org/wiki/White_House)<sup>[\[17\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-BBC20130522-17)</sup> and the TV program *[Jeopardy!](https://en.wikipedia.org/wiki/Jeopardy!)* also entered the debate in 2013.<sup>[\[30\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-LAT20131204-30)</sup> In February 2020, [The J.M. Smucker Company](https://en.wikipedia.org/wiki/The_J.M._Smucker_Company), the owners of the Jif brand, partnered with the animated image database and search engine [Giphy](https://en.wikipedia.org/wiki/Giphy) to release a limited-edition "Jif vs. GIF" ([hashtagged](https://en.wikipedia.org/wiki/Hashtag) as #JIFvsGIF) jar of peanut butter that had a label humorously declaring the soft-*g* pronunciation to refer exclusively to the peanut butter, and *GIF* to be exclusively pronounced with the hard-*g* pronunciation.[\[32\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Jif_CNN-32)

## Usage

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=4)\]

GIFs are suitable for sharp-edged line art with a limited number of colors, such as logos. This takes advantage of the format's lossless compression, which favors flat areas of uniform color with well-defined edges.<sup>[\[33\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-karunya2012-33)</sup> They can also be used to store low-color [sprite](<https://en.wikipedia.org/wiki/Sprite_(computer_graphics)>) data for games.<sup>[\[34\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-proandroid11-34)</sup> GIFs can be used for small animations and low-resolution video clips, or as reactions in online messaging used to convey emotion and feelings in moving pictures. They are popular on social media platforms such as [Tumblr](https://en.wikipedia.org/wiki/Tumblr),[\[35\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-35)[Facebook](https://en.wikipedia.org/wiki/Facebook), and [X](https://en.wikipedia.org/wiki/Twitter) (formerly known as Twitter).[\[36\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-36)

## File format

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=5)\]

Conceptually, a GIF file describes a fixed-sized graphical area (the "logical screen") populated with zero or more "images". Many GIF files have a single image that fills the entire logical screen. Others divide the logical screen into separate sub-images. The images may also function as animation frames in an animated GIF file, but again, these need not fill the entire logical screen.

GIF files start with a fixed-length header ("GIF87a" or "GIF89a") giving the version, followed by a fixed-length Logical Screen Descriptor giving the pixel dimensions and other characteristics of the logical screen. The screen descriptor may also specify the presence and size of a Global Color Table (GCT), which follows next if present.

Thereafter, the file is divided into segments of the following types, each introduced by a 1-byte sentinel:

- An image (introduced by 0x2C, an ASCII comma `','`)
- An extension block (introduced by 0x21, an ASCII exclamation point `'!'`)
- The trailer (a single byte of value 0x3B, an ASCII semicolon `';'`), which should be the last byte of the file.

An image starts with a fixed-length Image Descriptor, which may specify the presence and size of a Local Color Table (which follows next if present). The image data follows: one byte giving the bit width of the unencoded symbols (which must be at least 2 bits wide, even for bi-color images), followed by a series of sub-blocks containing the LZW-encoded data.

Extension blocks (blocks that "extend" the 87a definition via a mechanism already defined in the 87a spec) consist of the sentinel, an additional byte specifying the type of extension, and a series of sub-blocks with the extension data. Extension blocks that modify an image (like the Graphic Control Extension that specifies the optional animation delay time and optional transparent background color) must immediately precede the segment with the image they refer to.

Each sub-block begins with a byte giving the number of subsequent data bytes in the sub-block (1 to 255). The series of sub-blocks is terminated by an empty sub-block (a 0-byte).

This structure allows the file to be parsed even if not all parts are understood. A GIF marked 87a may contain extension blocks; the intent is that a decoder can read and display the file without the features covered in extensions it does not understand.

The full details of the file format are covered in the GIF specification.[\[2\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-89aSpec-2)

## Palettes

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=6)\]

GIF is palette-based: the colors used in an image (a frame) in the file have their [RGB](https://en.wikipedia.org/wiki/RGB) values defined in a [palette table](<https://en.wikipedia.org/wiki/Palette_(computing)>) that can hold up to 256 entries, and the data for the image refer to the colors by their indices (0–255) in the palette table. The color definitions in the palette can be drawn from a color space of millions of shades (2<sup>24</sup> shades, 8 bits for each primary), but the maximum number of colors a frame can use is 256. This limitation was reasonable when GIF was developed because hardware that could display more than 256 colors simultaneously was rare. Simple graphics, line drawings, cartoons, and grey-scale photographs typically need fewer than 256 colors.

Each frame can designate one index as a "transparent background color": any pixel assigned this index takes on the color of the pixel in the same position from the background, which may have been determined by a previous frame of animation.

Many techniques, collectively called [dithering](https://en.wikipedia.org/wiki/Dither), have been developed to approximate a wider range of colors with a small color palette by using pixels of two or more colors to approximate in-between colors. These techniques sacrifice spatial resolution to approximate deeper color resolution. While not part of the GIF specification, dithering can be used in images subsequently encoded as GIF images. This is often not an ideal solution for GIF images, both because the loss of spatial resolution typically makes an image look fuzzy on the screen, and because the dithering patterns often interfere with the compressibility of the image data, working against GIF's main purpose.

In the early days of graphical web browsers (1981–1987, see [Graphics Processing Unit](https://en.wikipedia.org/wiki/Graphics_Processing_Unit)), graphics cards with 8-bit buffers (allowing only 256 colors) were common and it was fairly common to make GIF images using the [websafe palette](https://en.wikipedia.org/wiki/Web-safe_colors).<sup>\[*[according to whom?](https://en.wikipedia.org/wiki/Wikipedia:Manual_of_Style/Words_to_watch#Unsupported_attributions)*\]</sup> This ensured predictable display, but severely limited the choice of colors. When 24-bit color became the norm, palettes could instead be populated with the optimum colors for individual images.

A small color table may suffice for small images, and keeping the color table small allows the file to be downloaded faster. Both the 87a and 89a specifications allow color tables of 2<sup>*n*</sup> colors for any *n* from 1 through 8. Most graphics applications will read and display GIF images with any of these table sizes; but some do not support all sizes when *creating* images. Tables of 2, 16, and 256 colors are widely supported.

### True color

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=7)\]

Although GIF is almost never used for [true color](<https://en.wikipedia.org/wiki/Color_depth#True_color_(24-bit)>) images, it is possible to do so.[\[37\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-aminet-37)<sup>[\[38\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-philhoward-38)</sup> A GIF image can include multiple image blocks, each of which can have its own 256-color palette, and the blocks can be tiled to create a complete image. Alternatively, the GIF89a specification introduced the idea of a "transparent" color where each image block can include its own palette of 255 visible colors plus one transparent color. A complete image can be created by layering image blocks, with the visible portion of each layer showing through the transparent portions of the layers above.

To render a full-color image as a GIF, the original image must be broken down into smaller regions having no more than 255 or 256 different colors. Each of these regions is then stored as a separate image block with its own local palette, and when the image blocks are displayed together (either by tiling or by layering partially transparent image blocks), the complete, full-color image appears. For example, breaking an image into tiles of 16 by 16 pixels (256 pixels in total) ensures that no tile has more than the local palette limit of 256 colors, although larger tiles may be used and similar colors merged, resulting in some loss of color information.[\[37\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-aminet-37)

Since each image block can have its own local color table, a GIF file having many image blocks can be very large, limiting the usefulness of full-color GIFs.<sup>[\[38\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-philhoward-38)</sup> Additionally, not all GIF rendering programs handle tiled or layered images correctly. Many rendering programs interpret tiles or layers as animation frames and display them in sequence as an animation<sup>[\[37\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-aminet-37)</sup> with most web browsers automatically displaying the frames with a delay time of 0.1 seconds or more.[\[39\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-39)[\[40\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-40)<sup>\[*[better source needed](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Questionable_sources)* \]</sup>

## Example GIF file

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=8)\]

| [Microsoft Paint](https://en.wikipedia.org/wiki/Microsoft_Paint) saves a small black-and-white image as the following GIF file (illustrated enlarged). Paint does not make optimal use of GIF; due to the unnecessarily large color table (storing a full 256 colors instead of the used 2) and symbol width, this GIF file is not an efficient representation of the 15-pixel image. Although the Graphic Control Extension block declares color index 16 (hexadecimal 10) to be transparent, that index is not used in the image. The only color indices appearing in the image data are decimal 40 and 255, which the Global Color Table maps to black and white, respectively. | Sample image (enlarged), actual size 3 pixels wide by 5 high | 

The hex numbers in the following tables are in [little-endian](https://en.wikipedia.org/wiki/Endianness) byte order, as the format specification prescribes.

| Table of example GIF image values |  |  |  |  | 
|---|---|---|---|---|
| Byte # (hex) | Hexadecimal | Text or value | Meaning |  | 
|---|---|---|---|---|
| 0 | 47 49 46 38 39 61 | GIF89a | Header |  | 
| Logical Screen Descriptor |  |  |  |  | 
| 6 | 03 00 | 3 | Logical screen width |  | 
| 8 | 05 00 | 5 | Logical screen height |  | 
| A | F7 |  | GCT follows for 256 colors with resolution 3 × 8 bits/primary, the lowest 3 bits represent the bit depth minus 1, the highest true bit means that the GCT is present |  | 
| B | 00 | 0 | Background color: index #0; #000000 black |  | 
| C | 00 | 0 | Default pixel aspect ratio, 0:0 |  | 
| Global Color Table |  |  |  |  | 
| D | 00 00 00 |  | Global Color Table, color #0: #000000, black |  | 
| 10 | 80 00 00 |  | Global Color Table, color #1: transparent bit, not used in image |  | 
| ... | ... | ... | Global Color Table extends to 30A |  | 
| 30A | FF FF FF |  | Global Color Table, color #255: #ffffff, white |  | 
| Graphic Control Extension |  |  |  |  | 
| 30D | 21 | `'!'` | An Extension Block (introduced by an ASCII exclamation point `'!'`) |  | 
| 30E | F9 |  | A Graphic Control Extension |  | 
| 30F | 04 | 4 | Amount of GCE data, 4 bytes |  | 
| 310 | 01 |  | Transparent background color; this is a bit field, the lowest bit signifies transparency |  | 
| 311 | 00 00 |  | Delay for animation in hundredths of a second; **not used** |  | 
| 313 | 10 | 16 | Color number of transparent pixel in GCT |  | 
| 314 | 00 |  | End of GCE block |  | 
| Image Descriptor |  |  |  |  | 
| 315 | 2C | `','` | An Image Descriptor (introduced by 0x2C, an ASCII comma `','`) |  | 
| 316 | 00 00 00 00 | (0, 0) | North-west corner position of image in logical screen |  | 
| 31A | 03 00 05 00 | (3, 5) | Image width and height in pixels |  | 
| 31E | 00 | 0 | Local color table bit, 0 means none |  | 
| Image Data |  |  |  |  | 
| 31F | 08 | 8 | Start of image, LZW minimum code size |  | 
| 320 | 0B | 11 | Beginning of first data sub-block, specifying 11 bytes of encoded data to follow |  | 
| 321 | 00 51 FC 1B 28 70 A0 C1 83 01 01 | \<image data> | 11 bytes of image data, see field 320 |  | 
| 32C | 00 | 0 | Ending data sub-block, specifying no following data bytes (and the end of the image) |  | 
| Trailer |  |  |  |  | 
| 32D | 3B | `';'` | File termination block indicator (an ASCII semi-colon `';'`) |  | 

| R (red) | G (green) | B (blue) | 
|---|---|---|
| 0 | 0 | 0 | 

| R (red) | G (green) | B (blue) | 
|---|---|---|
| 128 | 0 | 0 | 

| R (red) | G (green) | B (blue) | 
|---|---|---|
| 255 | 255 | 255 | 

### Image coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=9)\]

The image pixel data, scanned horizontally from top left, are converted by [LZW encoding](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) to codes that are then mapped into bytes for storing in the file. The pixel codes typically do not match the 8-bit size of the bytes, so the codes are packed into bytes by a "little-Endian" scheme: the least significant bit of the first code is stored in the least significant bit of the first byte, higher order bits of the code into higher order bits of the byte, spilling over into the low order bits of the next byte as necessary. Each subsequent code is stored starting at the least significant bit not already used.

This byte stream is stored in the file as a series of "sub-blocks". Each sub-block has a maximum length of 255 bytes and is prefixed with a byte indicating the number of data bytes in the sub-block. The series of sub-blocks is terminated by an empty sub-block (a single 0 byte, indicating a sub-block with 0 data bytes).

For the sample image above, the reversible mapping between 9-bit codes and bytes is shown below.

| Reversible mapping |  |  |  | 
|---|---|---|---|
| 9-bit code |  | Byte |  | 
|---|---|---|---|
| Hexadecimal | Binary | Binary | Hexadecimal | 
| 100 | 1 00000000 | 00000000 | 00 | 
| 028 | 00 0101000 | 0101000 1 | 51 | 
| 0FF | 011 111111 | 111111 00 | FC | 
| 103 | 1000 00011 | 00011 011 | 1B | 
| 102 | 10000 0010 | 0010 1000 | 28 | 
| 103 | 100000 011 | 011 10000 | 70 | 
| 106 | 1000001 10 | 10 100000 | A0 | 
| 107 | 10000011 1 | 1 1000001 | C1 | 
|  |  | 10000011 | 83 | 
| 101 | 1 00000001 | 00000001 | 01 | 
|  |  | 0000000 1 | 01 | 

A slight compression is evident: pixel colors defined initially by 15 bytes are exactly represented by 12 code bytes, including control codes. The encoding process that produces the 9-bit codes is shown below. A local string accumulates pixel color numbers from the palette, with no output action, as long as the local string can be found in a code table. There is special treatment of the first two pixels that arrive before the table grows from its initial size by additions of strings. After each output code, the local string is initialized to the latest pixel color (that could not be included in the output code).

**Table           9-bit**
                     <u>**string --> code      code    Action**</u>
                          #0 | 000h               Initialize root table of 9-bit codes
                    palette  |  :
                     colors  |  :
                        #255 | 0FFh
                         clr | 100h
                         end | 101h
                             |            100h     Clear
Pixel          Local         |
color Palette string         |
BLACK  #40     28            |            028h     1st pixel always to output
WHITE  #255    FF            |                     String found in table
                  28 FF      | 102h                Always add 1st string to table
               FF            |                     Initialize local string
WHITE  #255    FF FF         |                     String not found in table
                             |            0FFh     - output code for previous string
                  FF FF      | 103h                - add latest string to table
               FF            |                     - initialize local string
WHITE  #255    FF FF         |                     String found in table
BLACK  #40     FF FF 28      |                     String not found in table
                             |            103h     - output code for previous string
                  FF FF 28   | 104h                - add latest string to table
               28            |                     - initialize local string
WHITE  #255    28 FF         |                     String found in table
WHITE  #255    28 FF FF      |                     String not found in table
                             |            102h     - output code for previous string
                  28 FF FF   | 105h                - add latest string to table
               FF            |                     - initialize local string
WHITE  #255    FF FF         |                     String found in table
WHITE  #255    FF FF FF      |                     String not found in table
                             |            103h     - output code for previous string
                  FF FF FF   | 106h                - add latest string to table
               FF            |                     - initialize local string
WHITE  #255    FF FF         |                     String found in table
WHITE  #255    FF FF FF      |                     String found in table
WHITE  #255    FF FF FF FF   |                     String not found in table
                             |            106h     - output code for previous string
                  FF FF FF FF| 107h                - add latest string to table
               FF            |                     - initialize local string
WHITE  #255    FF FF         |                     String found in table
WHITE  #255    FF FF FF      |                     String found in table
WHITE  #255    FF FF FF FF   |                     String found in table
                                                   No more pixels
                                          107h     - output code for last string
                                          101h     End

For clarity, the table is shown above as being built of strings of increasing length. That scheme can function, but the table consumes an unpredictable amount of memory. Memory can be saved in practice by noting that each new string to be stored consists of a previously stored string augmented by one character. It is economical to store at each address only two words: an existing address and one character.

The LZW algorithm requires a search of the table for each pixel. A linear search through up to 4096 addresses would make the coding slow. In practice, the codes can be stored in order of numerical value; this allows each search to be done by a SAR (Successive Approximation Register, as used in some [ADCs](https://en.wikipedia.org/wiki/Successive_approximation_ADC)), with only 12 magnitude comparisons. For this efficiency, an extra table is needed to convert between codes and actual memory addresses; the extra table upkeep is needed only when a new code is stored, which happens at a much lower rate than pixel rate.

### Image decoding

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=10)\]

Decoding begins by mapping the stored bytes back to 9-bit codes. These are decoded to recover the pixel colors as shown below. A table identical to the one used in the encoder is built by adding strings according to this rule:

| Is incoming code found in the table? |  | 
|---|---|
| Yes | add string for local code, followed by first byte of string for incoming code | 
| No | add string for local code followed by a copy of its own first byte | 

**shift
9-bit ----> Local      Table                 Pixel**
<u>**code        code   code --> string   Palette color  Action**</u>
100h               000h  | #0                       Initialize root table of 9-bit codes
                    :    | palette
                    :    | colors
                   0FFh  | #255
                   100h  | clr
                   101h  | end
028h                     |             #40   BLACK  Decode 1st pixel
0FFh        028h         |                           Incoming code found in table
                         |             #255  WHITE   - output string from table
                   102h  | 28 FF                     - add to table
103h        0FFh         |                           Incoming code not found in table
                   103h  | FF FF                     - add to table
                         |                           - output string from table
                         |             #255  WHITE
                         |             #255  WHITE
102h        103h         |                           Incoming code found in table
                         |                           - output string from table
                         |             #40   BLACK
                         |             #255  WHITE
                   104h  | FF FF 28                  - add to table
103h        102h         |                           Incoming code found in table
                         |                           - output string from table
                         |             #255  WHITE
                         |             #255  WHITE
                   105h  | 28 FF FF                  - add to table
106h        103h         |                           Incoming code not found in table
                   106h  | FF FF FF                  - add to table
                         |                           - output string from table
                         |             #255  WHITE
                         |             #255  WHITE
                         |             #255  WHITE
107h        106h         |                           Incoming code not found in table
                   107h  | FF FF FF FF               - add to table
                         |                           - output string from table
                         |             #255  WHITE
                         |             #255  WHITE
                         |             #255  WHITE
                         |             #255  WHITE
101h                     |                           End

### LZW code lengths

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=11)\]

Shorter code lengths can be used for palettes smaller than the 256 colors in the example. If the palette is only 64 colors (so color indexes are 6 bits wide), the symbols can range from 0 to 63, and the symbol width can be taken to be 6 bits, with codes starting at 7 bits. In fact, the symbol width need not match the palette size: as long as the values decoded are always less than the number of colors in the palette, the symbols can be any width from 2 to 8, and the palette size any power of 2 from 2 to 256. For example, if only the first four colors (values 0 to 3) of the palette are used, the symbols can be taken to be 2 bits wide with codes starting at 3 bits.

Conversely, the symbol width could be set at 8, even if only values 0 and 1 are used; these data would only require a two-color table. Although there would be no point in encoding the file that way, something similar typically happens for bi-color images: the minimum symbol width is 2, even if only values 0 and 1 are used.

The code table initially contains codes that are one bit longer than the symbol size in order to accommodate the two special codes *clr* and *end* and codes for strings that are added during the process. When the table is full, the code length increases to give space for more strings, up to a maximum code of 4095 = FFF(hex). As the decoder builds its table, it tracks these increases in code length, and it is able to unpack incoming bytes accordingly.

### Uncompressed GIF

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=12)\]

| A 46×46 uncompressed GIF with 7-bit symbols (128 colors, 8-bit codes). Click on the image for an explanation of the code. | 

The GIF encoding process can be modified to create a file without LZW compression that is still viewable as a GIF image. This technique was introduced originally as a way to avoid patent infringement. Uncompressed GIF can also be a useful intermediate format for a graphics programmer because individual pixels are accessible for reading or painting. An uncompressed GIF file can be converted to an ordinary GIF file simply by passing it through an image editor.

The modified encoding method ignores building the LZW table and emits only the root palette codes and the codes for CLEAR and STOP. This yields a simpler encoding (a 1-to-1 correspondence between code values and palette codes) but sacrifices all of the compression: each pixel in the image generates an output code indicating its color index. When processing an uncompressed GIF, a standard GIF decoder will not be prevented from writing strings to its dictionary table, but the code width must never increase since that triggers a different packing of bits to bytes.

If the symbol width is n, the codes of width *n*+1 fall naturally into two blocks: the lower block of 2<sup>*n*</sup> codes for coding single symbols, and the upper block of 2<sup>*n*</sup> codes that will be used by the decoder for sequences of length greater than one. Of that upper block, the first two codes are already taken: 2<sup>*n*</sup> for CLEAR and 2<sup>*n*</sup> + 1 for STOP. The decoder must also be prevented from using the last code in the upper block, 2<sup>*n*+1</sup> − 1, because when the decoder fills that slot, it will increase the code width. Thus, in the upper block, there are 2<sup>*n*</sup> − 3 codes available to the decoder that won't trigger an increase in code width. Because the decoder is always one step behind in maintaining the table, it does not generate a table entry upon receiving the first code from the encoder, but it will generate one for each succeeding code. Thus, the encoder can generate 2<sup>*n*</sup> − 2 codes without triggering an increase in code width. Therefore, the encoder must emit extra CLEAR codes at intervals of 2<sup>*n*</sup> − 2 codes or fewer to make the decoder reset the coding dictionary. The GIF standard allows such extra CLEAR codes to be inserted in the image data at any time. The composite data stream is partitioned into sub-blocks that each carry from 1 to 255 bytes.

For the sample 3×5 image above, the following 9-bit codes represent "clear" (100) followed by image pixels in scan order and "stop" (101).

100 028 0FF 0FF 0FF 028 0FF 0FF 0FF 0FF 0FF 0FF 0FF 0FF 0FF 0FF 101

After the above codes are mapped to bytes, the uncompressed file differs from the compressed file, thus:

| Byte # (hex) | Hexadecimal | Text or value | Meaning | 
|---|---|---|---|
| 320 | 14 | 20 | 20 bytes uncompressed image data follow | 
| 321 | 00 51 FC FB F7 0F C5 BF 7F FF FE FD FB F7 EF DF BF 7F 01 01 |  |  | 
| 335 | 00 | 0 | End of image data | 

## Compression example

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=13)\]

The trivial example of a large image of solid color demonstrates the variable-length LZW compression used in GIF files.

| Sample compression of a GIF file |  |  |  |  |  | 
|---|---|---|---|---|---|
| Code |  |  | Pixels |  | Notes | 
|---|---|---|---|---|---|
| No.N <sub>i</sub> | ValueN <sub>i</sub> + 256 | Length(bits) | This codeN <sub>i</sub> | AccumulatedN <sub>i</sub>(N<sub>i</sub> + 1)/2 | Relations using N <sub>i</sub> only apply to same-color pixels until the coding table is full. | 
| 0 | 100h | 9 |  |  | Clear code table | 
| 1 | FFh |  | 1 | 1 | Top left pixel color chosen as the highest index of a 256-color palette | 
| 2 | 102h |  | 2 | 3 |  | 
| 3⋮255 | 103h⋮1FFh |  | 3⋮255 | 6⋮32640 | Last 9-bit code | 
| 256⋮767 | 200h⋮3FFh | 10 | 256⋮767 | 32896⋮294528 | Last 10-bit code | 
| 768⋮1791 | 400h⋮7FFh | 11 | 768⋮1791 | 295296⋮1604736 | Last 11-bit code | 
| 1792⋮3839 | 800h⋮FFFh | 12 | 1792⋮3839 | 1606528⋮7370880 | Code table full | 
| ⋮ | FFFh |  | 3839 | The maximum code may repeat for more same-color pixels.Overall data compression asymptotically approaches 3839 × 8/12 = 2559+1/3 |  | 
|  | 101h |  |  |  | End of image data | 

The code values shown are packed into bytes, which are then packed into blocks of up to 255 bytes. A block of image data begins with a byte that declares the number of bytes to follow. The last block of data for an image is marked by a zero block-length byte.

## Interlacing

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=14)\]

The GIF Specification allows each image within the logical screen of a GIF file to specify that it is interlaced; i.e., that the order of the raster lines in its data block is not sequential. This allows a partial display of the image that can be recognized before the full image is painted.

An interlaced image is divided from top to bottom into strips 8 pixels high, and the rows of the image are presented in the following order:

- Pass 1: Line 0 (the top-most line) from each strip.
- Pass 2: Line 4 from each strip.
- Pass 3: Lines 2 and 6 from each strip.
- Pass 4: Lines 1, 3, 5, and 7 from each strip.

The pixels within each line are not interlaced, but presented consecutively from left to right. As with non-interlaced images, there is no break between the data for one line and the data for the next. The indicator that an image is interlaced is a bit set in the corresponding Image Descriptor block.

## Animated GIF

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=15)\]

Although GIF was not designed as an animation medium, its ability to store multiple images in one file naturally suggested using the format to store the [frames](https://en.wikipedia.org/wiki/Film_frame) of an animation sequence. To facilitate *displaying* animations, the GIF89a spec added the Graphic Control Extension (GCE), which allows the images (frames) in the file to be painted with time delays, forming a [video clip](https://en.wikipedia.org/wiki/Digital_video). Each frame in an animation GIF is introduced by its own GCE specifying the time delay to wait after the frame is drawn. Global information at the start of the file applies by default to all frames. The data is stream-oriented, so the file offset of the start of each GCE depends on the length of preceding data. Within each frame, the LZW-coded image data is arranged in sub-blocks of up to 255 bytes; the size of each sub-block is declared by the byte that precedes it.

By default, an animation displays the sequence of frames only once, stopping when the last frame is displayed. To enable an animation to loop, [Netscape](https://en.wikipedia.org/wiki/Netscape) in the 1990s used the Application Extension block (intended to allow vendors to add application-specific information to the GIF file) to implement the Netscape Application Block (NAB).<sup>[\[41\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-41)</sup> This block, placed immediately before the sequence of animation frames, specifies the number of times the sequence of frames should be played (1 to 65535 times) or that it should repeat continuously (zero indicates loop forever). Support for these repeating animations first appeared in [Netscape Navigator](https://en.wikipedia.org/wiki/Netscape_Navigator) version 2.0, and then spread to other browsers.<sup>[\[42\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-42)</sup> Most browsers now recognize and support NAB, though it is not strictly part of the GIF89a specification.

The following example shows the structure of the animation file *[Rotating earth (large).gif](<https://en.wikipedia.org/wiki/File:Rotating_earth_(large).gif>)* shown (as a thumbnail) in the article's infobox.

| Structure of GIF |  |  |  | 
|---|---|---|---|
| Byte # (hex) | Hexadecimal | Text or value | Meaning | 
|---|---|---|---|
| 0 | 47 49 46 38 39 61 | GIF89a | Logical Screen Descriptor | 
| 6 | 90 01 | 400 | Width in pixels | 
| 8 | 90 01 | 400 | Height in pixels | 
| A | F7 |  | GCT follows for 256 colors with resolution 3 × 8 bits/primary | 
| B | 00 | 0 | Background color: #000000, black | 
| C | 00 | 0 | Default pixel aspect ratio, 0:0 | 
| D | 00 |  | Global Color Table | 
| ⋮ |  |  |  | 
| 30D | 21 | `'!'` | An Extension Block (introduced by an ASCII exclamation point `'!'`) | 
| 30E | FF |  | Application Extension | 
| 30F | 0B | 11 | Size of block including application name and verification bytes (always 11) | 
| 310 | 4E 45 54 53 43 41 50 45 32 2E 30 | NETSCAPE2.0 | 8-byte application name plus 3 verification bytes | 
| 31B | 03 | 3 | Number of bytes in the following sub-block | 
| 31C | 01 | 1 | Index of the current data sub-block *(always 1 for the NETSCAPE block)* | 
| 31D | FF FF | 65535 | [Unsigned number](https://en.wikipedia.org/wiki/Unsigned_number) of repetitions | 
| 31F | 00 |  | End of the sub-block chain for the Application Extension block | 
| 320 | 21 | `'!'` | An Extension Block (introduced by an ASCII exclamation point `'!'`) | 
| 321 | F9 |  | Graphic Control Extension for frame #1 | 
| 322 | 04 | 4 | Number of bytes (4) in the current sub-block | 
| 323 | 04 | ``` 000..... ...001.. ......0. .......0  ``` *(broken into sections for easier reading)* | Reserved, 5 lower bits are [bit field](https://en.wikipedia.org/wiki/Bit_field) Disposal method 1: do not dispose No user input Transparent color, 0 means not given | 
| 324 | 09 00 | 9 | Frame delay: 0.09 second delay before painting next frame | 
| 326 | FF |  | Transparent color index *(unused in this frame)* | 
| 327 | 00 |  | End of sub-block chain for Graphic Control Extension block | 
| 328 | 2C | `','` | An Image Descriptor (introduced by 0x2C, an ASCII comma `','`) | 
| 329 | 00 00 00 00 | (0, 0) | North-west corner position of image in logical screen: (0, 0) | 
| 32D | 90 01 90 01 | (400, 400) | Frame width and height: 400 × 400 pixels | 
| 331 | 00 | 0 | Local color table: 0 means none & no interlacing | 
| 332 | 08 | 8 | Minimum LZW code size for Image Data of frame #1 | 
| 333 | FF | 255 | Number of bytes of LZW image data in the following sub-block: 255 bytes | 
| 334 | ... | \<image data> | Image data, 255 bytes | 
| 433 | FF | 255 | Number of bytes of LZW image data in the following sub-block, 255 bytes | 
| 434 | ... | \<image data> | Image data, 255 bytes | 
| ⋮ |  |  | Repeat for next blocks | 
| 92C0 | 00 |  | End of sub-block chain for this frame | 
| 92C1 | 21 | `'!'` | An Extension Block (introduced by an ASCII exclamation point `'!'`) | 
| 92C2 | F9 |  | Graphic Control Extension for frame #2 | 
| ⋮ |  |  | Repeat for next frames | 
| EDABD | 21 | `'!'` | An Extension Block (introduced by an ASCII exclamation point `'!'`) | 
| EDABE | F9 |  | Graphic Control Extension for frame #44 | 
| ⋮ |  |  | Image information and data for frame #44 | 
| F48F5 | 3B |  | Trailer: Last byte in the file, signaling EOF | 

The animation delay for each frame is specified in the GCE in hundredths of a second. Some economy of data is possible where a frame needs only to rewrite a few of the pixels on the display, because the Image Descriptor can define a smaller rectangle to be rescanned instead of the whole image. Browsers or other displays that do not support animated GIFs typically show only the first frame.

The size and color quality of animated GIF files can vary significantly depending on the application used to create them. Strategies for minimizing file size include using a common global color table for all frames (rather than a complete local color table for each frame) and minimizing the number of pixels covered in successive frames (so that only the pixels that change from one frame to the next are included in the latter frame). More advanced techniques involve modifying color sequences to better match the existing LZW dictionary, a form of [lossy compression](https://en.wikipedia.org/wiki/Lossy_compression). Simply packing a series of independent frame images into a composite animation tends to yield large file sizes. Tools are available to minimize the file size of an existing GIF.

## Metadata

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=16)\]

[Metadata](https://en.wikipedia.org/wiki/Metadata) can be stored in GIF files as a comment block, a plain text block, or an application-specific application extension block.  Several graphics editors use unofficial application extension blocks to include the data used to generate the image, so that it can be recovered for further editing.

All of these methods technically require the metadata to be broken into sub-blocks so that applications can navigate the metadata block without knowing its internal structure.

The [Extensible Metadata Platform](https://en.wikipedia.org/wiki/Extensible_Metadata_Platform) (XMP) metadata standard introduced an unofficial but now widespread "XMP Data" application extension block for including XMP data in GIF files.<sup>[\[43\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-43)</sup> Since the XMP data is encoded using [UTF-8](https://en.wikipedia.org/wiki/UTF-8) without NUL characters, there are no 0 bytes in the data. Rather than break the data into formal sub-blocks, the extension block terminates with a "magic trailer" that routes any application treating the data as sub-blocks to a final 0 byte that terminates the sub-block chain.

## Unisys and LZW patent enforcement

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=17)\]

In 1977 and 1978, [Jacob Ziv](https://en.wikipedia.org/wiki/Jacob_Ziv) and [Abraham Lempel](https://en.wikipedia.org/wiki/Abraham_Lempel) published a pair of papers on a new class of lossless data-compression algorithms, now collectively referred to as [LZ77 and LZ78](https://en.wikipedia.org/wiki/LZ77_and_LZ78). In 1983, [Terry Welch](https://en.wikipedia.org/wiki/Terry_Welch) developed a fast variant of LZ78 which was named [Lempel–Ziv–Welch](https://en.wikipedia.org/wiki/Lempel–Ziv–Welch) (LZW).[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)[\[45\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-KYZ-45)

Welch filed a patent application for the LZW method in June 1983. The resulting patent, US4558302,<sup>[\[46\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-46)</sup> granted in December 1985, was assigned to [Sperry Corporation](https://en.wikipedia.org/wiki/Sperry_Corporation) who subsequently merged with [Burroughs Corporation](https://en.wikipedia.org/wiki/Burroughs_Corporation) in 1986 and formed [Unisys](https://en.wikipedia.org/wiki/Unisys).<sup>[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)</sup> Further patents were obtained in the United Kingdom, France, Germany, Italy, Japan and Canada.

In addition to the above patents, Welch's 1983 patent also includes citations to several other patents that influenced it, including:

- two 1980 Japanese patents from [NEC](https://en.wikipedia.org/wiki/NEC)'s Jun Kanatsu,<sup>[\[47\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-47)</sup><sup>[\[48\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-48)</sup>
- [U.S. patent 4,021,782](https://patents.google.com/patent/US4021782) (1974) from John S. Hoerning,
- [U.S. patent 4,366,551](https://patents.google.com/patent/US4366551) (1977) from Klaus E. Holtz, and
- a 1981 German patent from Karl Eckhart Heinz.<sup>[\[49\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-49)</sup><sup>[\[50\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-50)</sup>

In June 1984, an article by Welch was published in the [IEEE](https://en.wikipedia.org/wiki/IEEE) magazine, which publicly described the LZW technique for the first time.<sup>[\[51\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-cloanto-51)</sup> LZW became a popular data compression technique and, when the patent was granted, Unisys entered into licensing agreements with over a hundred companies.[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)[\[52\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-LPF-52)

The popularity of LZW led [CompuServe](https://en.wikipedia.org/wiki/CompuServe) to choose it as the compression technique for their version of GIF, developed in 1987. At the time, CompuServe was not aware of the patent.<sup>[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)</sup> Unisys became aware that the version of GIF used the LZW compression technique and entered into licensing negotiations with CompuServe in January 1993. The subsequent agreement was announced on 24 December 1994.<sup>[\[45\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-KYZ-45)</sup> Unisys stated that they expected all major commercial online information services companies employing the LZW patent to license the technology from Unisys at a reasonable rate, but that they would not require licensing or fees to be paid for non-commercial, non-profit GIF-based applications, including those for use on the online services.[\[52\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-LPF-52)

Following this announcement, there was widespread condemnation of CompuServe and Unisys, and many software developers threatened to stop using GIF. The [PNG format](https://en.wikipedia.org/wiki/Portable_Network_Graphics) (see below) was developed in 1995 as an intended replacement.[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)[\[45\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-KYZ-45)<sup>[\[51\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-cloanto-51)</sup> However, obtaining support from the makers of Web browsers and other software for the PNG format proved difficult, and it was not possible to replace GIF, although PNG has gradually increased in popularity.<sup>[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)</sup> Therefore, GIF variations without LZW compression were developed. For instance the libungif library, based on [Eric S. Raymond](https://en.wikipedia.org/wiki/Eric_S._Raymond)'s giflib, allows creation of GIFs that followed the data format but avoided the compression features, thus avoiding use of the Unisys LZW patent.<sup>[\[53\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-53)</sup> A 2001 *[Dr. Dobb's](https://en.wikipedia.org/wiki/Dr._Dobb's_Journal)* article described a way to achieve LZW-compatible encoding for data that would compress well under a run-length encoding mechanism without infringing on its patents.[\[54\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-54)

In August 1999, Unisys changed the details of its licensing practice, announcing the option for owners of certain non-commercial and private websites to obtain licenses on payment of a one-time license fee of $5000 or $7500.<sup>[\[55\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Unisys-55)</sup> Such licenses were not required for website owners or other GIF users who had used licensed software to generate GIFs. Nevertheless, Unisys was subjected to thousands of online attacks and abusive emails from users believing that they were going to be charged $5000 or sued for using GIFs on their websites.<sup>[\[56\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-slashdot-56)</sup> Despite giving free licenses to hundreds of non-profit organizations, schools and governments, Unisys was completely unable to generate any good publicity and continued to be condemned by individuals and organizations such as the [League for Programming Freedom](https://en.wikipedia.org/wiki/League_for_Programming_Freedom) who started the "Burn All GIFs" campaign in 1999.[\[57\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-57)[\[58\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-burn-58)

The United States LZW patent expired on 20 June 2003.<sup>[\[59\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Unisys2-59)</sup> The counterpart patents in the United Kingdom, France, Germany, and Italy expired on 18 June 2004, the Japanese patents expired on 20 June 2004, and the Canadian patent expired on 7 July 2004.<sup>[\[59\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Unisys2-59)</sup> Consequently, while Unisys has further patents and patent applications relating to improvements to the LZW technique,<sup>[\[59\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-Unisys2-59)</sup> LZW itself (and consequently GIF) have been free to use since July 2004.[\[60\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-60)

## Alternatives

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=18)\]

### PNG

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=19)\]

[Portable Network Graphics](https://en.wikipedia.org/wiki/Portable_Network_Graphics) (PNG) was designed as a replacement for GIF to avoid infringement of Unisys' patent on the LZW compression technique.<sup>[\[44\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-PNG-44)</sup> PNG offers better compression and more features than GIF,<sup>[\[61\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-png_fea-61)</sup> animation being the only significant exception. PNG is more suitable than GIF in instances where true-color imaging and [alpha transparency](https://en.wikipedia.org/wiki/Alpha_transparency) are required.

Although support for PNG format came slowly, new [web browsers](https://en.wikipedia.org/wiki/Web_browser) support PNG. Older versions of [Internet Explorer](https://en.wikipedia.org/wiki/Internet_Explorer) do not support all features of PNG. Versions 6 and earlier do not support [alpha channel](https://en.wikipedia.org/wiki/Alpha_channel) transparency without using Microsoft-specific HTML extensions.[\[62\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-62)[Gamma](https://en.wikipedia.org/wiki/Gamma_correction) correction of PNG images was not supported before version 8, and the display of these images in earlier versions may have the wrong tint.[\[63\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-new_ie7-63)

For identical 8-bit (or lower) image data, PNG files are typically smaller than the equivalent GIFs, due to the more efficient compression techniques used in PNG encoding.<sup>[\[64\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-png_opt-64)</sup> Complete support for GIF is complicated chiefly by the complex canvas structure it allows, though this is what enables the compact animation features.

### Animation formats

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=20)\]

Videos resolve many issues that GIFs present through common usage on the web. They include drastically smaller [file sizes](https://en.wikipedia.org/wiki/File_size), the ability to surpass the [8-bit color](https://en.wikipedia.org/wiki/8-bit_color) restriction, and better frame-handling and compression through [inter-frame coding](https://en.wikipedia.org/wiki/Inter_frame). Virtually universal support for the GIF format in [web browsers](https://en.wikipedia.org/wiki/Web_browser), and a lack of official support for video in the [HTML](https://en.wikipedia.org/wiki/HTML) standard, caused GIF to rise to prominence for the purpose of displaying short video-like files on the web.

- [MNG](https://en.wikipedia.org/wiki/Multiple-image_Network_Graphics) ("Multiple-image Network Graphics") was originally developed as a PNG-based solution for animations. MNG reached version 1.0 in 2001, but few applications support it.
- [APNG](https://en.wikipedia.org/wiki/Animated_Portable_Network_Graphics) ("Animated Portable Network Graphics") was proposed by [Mozilla](https://en.wikipedia.org/wiki/Mozilla) in 2006. APNG is an extension to the PNG format as an alternative to the MNG format. APNG is supported by most browsers as of 2019.<sup>[\[65\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-65)</sup> APNG provides the ability to animate PNG files, while retaining backwards compatibility in decoders that cannot understand the animation chunk (unlike MNG). Older decoders will simply render the first frame of the animation.

  The PNG group officially rejected APNG as an official extension on 20 April 2007.<sup>[\[66\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-66)</sup>

  There have been several subsequent proposals for a simple animated graphics format based on PNG using several different approaches.<sup>[\[67\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-proposalcomparison-67)</sup> Nevertheless, APNG is still under development by Mozilla and is supported in [Firefox 3.0](https://en.wikipedia.org/wiki/Mozilla_Firefox#Version_3.0)<sup>[\[68\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-APNG-68)</sup><sup>[\[69\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-mozlabsapng-69)</sup> while MNG support was dropped.<sup>[\[70\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-70)</sup><sup>[\[71\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-71)</sup> APNG is currently supported by all major web browsers including Chrome (since version 59.0), Opera, Firefox and Edge.

- Embedded [Adobe Flash](https://en.wikipedia.org/wiki/Adobe_Flash) objects and [MPEG](https://en.wikipedia.org/wiki/MPEG) files were used on some websites to display simple video, but required the use of an additional browser plugin.

- [WebM](https://en.wikipedia.org/wiki/WebM) and [WebP](https://en.wikipedia.org/wiki/WebP) are in development and are supported by some web browsers.<sup>[\[72\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-72)</sup> Compared with the [WebP](https://en.wikipedia.org/wiki/WebP) format, GIF is limited to a palette of at most 256 colors per frame and only binary (on/off) transparency, whereas animated WebP supports 24-bit color with 8-bit alpha transparency and both lossy and lossless compression. According to Google, animated GIFs converted to lossy WebP are on average about 64% smaller, and lossless WebP animations about 19% smaller than the equivalent GIFs.<sup>[\[73\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-73)</sup> GIF remains widely used where maximum compatibility is required.

- Other options for web animation include serving individual frames using [AJAX](https://en.wikipedia.org/wiki/AJAX), or animating [SVG](https://en.wikipedia.org/wiki/Scalable_vector_graphics) ("Scalable vector graphics") images using [JavaScript](https://en.wikipedia.org/wiki/JavaScript) or [SMIL](https://en.wikipedia.org/wiki/Synchronized_Multimedia_Integration_Language) ("Synchronized Multimedia Integration Language").<sup>[\[74\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-74)</sup>
- With the introduction of widespread support of the [HTML video](https://en.wikipedia.org/wiki/HTML_video) (`<video>`) tag in most web browsers, some websites use a looped version of the video tag generated. This gives the appearance of a GIF, but with the size and speed advantages of compressed video.

  Notable examples are [Gfycat](https://en.wikipedia.org/wiki/Gfycat) and [Imgur](https://en.wikipedia.org/wiki/Imgur) and their GIFV metaformat, which is really a video tag playing a looped [MP4](https://en.wikipedia.org/wiki/MP4) or [WebM](https://en.wikipedia.org/wiki/WebM) compressed video.<sup>[\[75\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-75)</sup>

- [HEIF](https://en.wikipedia.org/wiki/High_Efficiency_Image_File_Format) ("High Efficiency Image File Format") is an image file format, finalized in 2015, which uses a [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) (DCT) [lossy compression](https://en.wikipedia.org/wiki/Lossy_compression) algorithm based on the [HEVC](https://en.wikipedia.org/wiki/HEVC) video format, and related to the [JPEG](https://en.wikipedia.org/wiki/JPEG) image format. In contrast to JPEG, HEIF supports animation.<sup>[\[76\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-76)</sup>

  Compared to the GIF format, which lacks DCT compression, HEIF allows significantly more efficient compression. HEIF stores more information and produces higher-quality animated images at a small fraction of an equivalent GIF's size.<sup>[\[77\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-77)</sup>

- [VP9](https://en.wikipedia.org/wiki/VP9) only supports [alpha compositing](https://en.wikipedia.org/wiki/Alpha_compositing) with 4:2:0 [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling),<sup>[\[78\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-78)</sup> which may be unsuitable for GIFs that combine transparency with [rasterised](https://en.wikipedia.org/wiki/Rasterisation) [vector graphics](https://en.wikipedia.org/wiki/Vector_graphics) with fine color details.
- [AV1](https://en.wikipedia.org/wiki/AV1) video codec or [AVIF](https://en.wikipedia.org/wiki/AVIF) can also be used either as a video or a sequenced image.

#### Uses

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=21)\]

In April 2014, [4chan](https://en.wikipedia.org/wiki/4chan) added support for silent [WebM](https://en.wikipedia.org/wiki/WebM) videos that are under 3 MB in size and 2 min in length,[\[79\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-79)<sup>[\[80\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-80)</sup> and in October 2014, [Imgur](https://en.wikipedia.org/wiki/Imgur) started converting any GIF files uploaded to the site to [H.264](https://en.wikipedia.org/wiki/H.264) video and giving the link to the HTML player the appearance of an actual file with a `.gifv` extension.[\[81\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-81)[\[82\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-82)

In January 2016, [Telegram](<https://en.wikipedia.org/wiki/Telegram_(software)>) started re-encoding all GIFs to [MPEG-4](https://en.wikipedia.org/wiki/MPEG-4) videos that "require up to 95% less disk space for the same image quality."[\[83\]](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_note-83)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=22)\]

- [AVIF](https://en.wikipedia.org/wiki/AVIF)
- [Cinemagraph](https://en.wikipedia.org/wiki/Cinemagraph), a partially animated photograph often in GIF
- [Clear GIF](https://en.wikipedia.org/wiki/Web_beacon), a technique used to check content access
- [Comparison of graphics file formats](https://en.wikipedia.org/wiki/Comparison_of_graphics_file_formats)
- [GIF art](https://en.wikipedia.org/wiki/GIF_art), a form of [digital art](https://en.wikipedia.org/wiki/Digital_art) associated with GIF
- [GIFBuilder](https://en.wikipedia.org/wiki/GIFBuilder), early [animated GIF](https://en.wikipedia.org/wiki/Animated_GIF) creation program
- [GNU plotutils](https://en.wikipedia.org/wiki/Plotutils) (supports pseudo-GIF, which uses [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) rather than LZW)
- [Microsoft GIF Animator](https://en.wikipedia.org/wiki/Microsoft_GIF_Animator), a historic program to create simple animated GIFs
- [Software patent](https://en.wikipedia.org/wiki/Software_patent)

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=23)\]

1. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-87aSpec_1-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-87aSpec_1-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-87aSpec_1-2) ["Graphics Interchange Format, Version 87a"](http://www.w3.org/Graphics/GIF/spec-gif87.txt). [W3C](https://en.wikipedia.org/wiki/W3C). 15 June 1987. [Archived](https://web.archive.org/web/20181222025600/http://www.w3.org/Graphics/GIF/spec-gif87.txt) from the original on 22 December 2018. Retrieved 13 October 2012.
2. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-89aSpec_2-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-89aSpec_2-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-89aSpec_2-2) ["Graphics Interchange Format, Version 89a"](http://www.w3.org/Graphics/GIF/spec-gif89a.txt). [W3C](https://en.wikipedia.org/wiki/W3C). 31 July 1990. [Archived](https://web.archive.org/web/20181222182620/http://www.w3.org/Graphics/GIF/spec-gif89a.txt) from the original on 22 December 2018. Retrieved 6 March 2009.
3. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-3) Tiffany, Kaitlyn (7 October 2022). ["The GIF Is on Its Deathbed"](https://www.theatlantic.com/technology/archive/2022/10/using-reaction-gifs-over-tumblr-giphy/671680/). [The Atlantic](https://en.wikipedia.org/wiki/The_Atlantic). Retrieved 21 October 2023.
4. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-caa198712_4-0) ["Online Art"](https://archive.org/stream/COMPUTEs_Apple_Applications_Vol._5_No._2_Issue_6_1987-12_COMPUTE_Publications_US#page/n11/mode/2up). *Compute!'s Apple Applications*. December 1987. p. 10. Retrieved 14 September 2016.
5. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-5) Holdener III, Anthony (2008). *Ajax: The Definitive Guide: Interactive Applications for the Web*. O'Reilly Media. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0596528386](https://en.wikipedia.org/wiki/Special:BookSources/978-0596528386).
6. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-6) Furht, Borko (2008). *Encyclopedia of Multimedia*. Springer. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0387747248](https://en.wikipedia.org/wiki/Special:BookSources/978-0387747248).
7. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-7) Kastrenakes, Jacob (18 June 2014). ["Twitter now supports GIFs"](https://www.theverge.com/2014/6/18/5821394/twitter-adds-gif-support). *[The Verge](https://en.wikipedia.org/wiki/The_Verge)*. Retrieved 27 November 2026.
8. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-8) ["Twitter Now Supports Animated GIFs Online And On Mobile"](https://techcrunch.com/2014/06/18/twitter-now-supports-animated-gifs-online-and-on-mobile/). *[TechCrunch](https://en.wikipedia.org/wiki/TechCrunch)*. 18 June 2014. Retrieved 27 November 2026.
9. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-9) McHugh, Molly (29 May 2015). ["You Can Finally, Actually, Really, Truly Post GIFs on Facebook"](https://www.wired.com/2015/05/real-gif-posting-on-facebook/). *[Wired](<https://en.wikipedia.org/wiki/Wired_(magazine)>)*. [Archived](https://web.archive.org/web/20150530004146/http://www.wired.com/2015/05/real-gif-posting-on-facebook/) from the original on 30 May 2015. Retrieved 29 May 2015.
10. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-10) Perez, Sarah (29 May 2015). ["Facebook Confirms It Will Officially Support GIFs"](https://techcrunch.com/2015/05/29/facebook-confirms-it-will-officially-support-gifs). [TechCrunch](https://en.wikipedia.org/wiki/TechCrunch). [Archived](https://web.archive.org/web/20150530043012/http://techcrunch.com/2015/05/29/facebook-confirms-it-will-officially-support-gifs/) from the original on 30 May 2015. Retrieved 29 May 2015.
11. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-11) ["Introducing GIF Stickers"](https://instagram-press.com/blog/2018/01/23/introducing-gif-stickers/). *Instagram*. 23 January 2018. [Archived](https://web.archive.org/web/20191212103358/https://instagram-press.com/blog/2018/01/23/introducing-gif-stickers/) from the original on 12 December 2019. Retrieved 19 September 2019.
12. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Ghoshal2016-1_12-0) Ghoshal, Abhimanyu (28 October 2016). ["Enjoy 1.6 million gloriously old-school GIFs from the GeoCities era"](https://thenextweb.com/news/you-can-now-enjoy-1-6-million-gloriously-old-school-gifs-from-the-geocities-era). *TNW | Shareables*. Retrieved 4 November 2024.
13. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-gifcities.org-1_13-0) ["GifCities"](https://gifcities.org/). *gifcities.org*. Retrieved 4 November 2024.
14. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-14) ["Oxford Dictionaries USA Word of the Year 2012"](https://web.archive.org/web/20140803083637/http://blog.oxforddictionaries.com/press-releases/us-word-of-the-year-2012/). *OxfordWords blog*. Oxford American Dictionaries. 13 November 2012. Archived from [the original](http://blog.oxforddictionaries.com/press-releases/us-word-of-the-year-2012/) on 3 August 2014. Retrieved 1 May 2013.
15. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-15) Flood, Alison (27 April 2013). ["*Gif* is America's word of the year? Now that's what I call an omnishambles"](https://www.theguardian.com/books/booksblog/2012/nov/14/gif-america-word-year-omnishambles). Books blog. *[The Guardian](https://en.wikipedia.org/wiki/The_Guardian)*. London. [Archived](https://web.archive.org/web/20161201172504/https://www.theguardian.com/books/booksblog/2012/nov/14/gif-america-word-year-omnishambles) from the original on 1 December 2016. Retrieved 1 May 2013.
16. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-olsen_16-0) Olsen, Steve. ["The GIF Pronunciation Page"](http://www.olsenhome.com/gif/). [Archived](https://web.archive.org/web/20090225075707/http://www.olsenhome.com/gif/) from the original on 25 February 2009. Retrieved 6 March 2009.
17. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-BBC20130522_17-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-BBC20130522_17-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-BBC20130522_17-2) ["Gif's inventor says ignore dictionaries and say 'Jif'"](https://www.bbc.co.uk/news/technology-22620473). *BBC News*. 22 May 2013. [Archived](https://web.archive.org/web/20180627083454/https://www.bbc.co.uk/news/technology-22620473) from the original on 27 June 2018. Retrieved 22 May 2013.
18. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-18) Buck, Stephanie (21 October 2014). ["70 percent of people worldwide pronounce *GIF* with a hard *g*"](https://mashable.com/archive/mispronounced-words-tech). *[Mashable](https://en.wikipedia.org/wiki/Mashable)*. [Archived](https://web.archive.org/web/20211223162234/https://mashable.com/archive/mispronounced-words-tech) from the original on 23 December 2021. Retrieved 24 December 2021.
19. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-19) van der Meulen, Marten (22 May 2019). ["Obama, SCUBA or gift?: Authority and argumentation in online discussion on the pronunciation of *GIF*"](https://www.cambridge.org/core/journals/english-today/article/obama-scuba-or-gift/0057DB6B7B1FAABBE3112342FE14E27D). *[English Today](https://en.wikipedia.org/wiki/English_Today)*. **36** (1): 45–50. [Archived](https://web.archive.org/web/20220524072220/https://www.cambridge.org/core/journals/english-today/article/obama-scuba-or-gift/0057DB6B7B1FAABBE3112342FE14E27D) from the original on 24 May 2022. Retrieved 22 May 2022.
20. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-20) ["GIF"](http://dictionary.reference.com/browse/GIF). *The American Heritage Abbreviations Dictionary, Third Edition*. Houghton Mifflin Company. 2005. [Archived](https://web.archive.org/web/20110903171835/http://dictionary.reference.com/browse/GIF) from the original on 3 September 2011. Retrieved 15 April 2007.
21. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-cambridgedict_21-0) ["GIF"](http://dictionary.cambridge.org/us/dictionary/business-english/gif?q=gif). *The Cambridge Dictionary of American English*. Cambridge University Press. [Archived](https://web.archive.org/web/20140227180258/http://dictionary.cambridge.org/us/dictionary/business-english/gif?q=gif) from the original on 27 February 2014. Retrieved 19 February 2014.
22. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-22) ["Gif - Definition from the Merriam-Webster Dictionary"](http://www.merriam-webster.com/dictionary/gif). *Merriam-Webster Dictionary*. Merriam-Webster, Incorporated. [Archived](https://web.archive.org/web/20131022062546/http://www.merriam-webster.com/dictionary/gif) from the original on 22 October 2013. Retrieved 6 June 2013.
23. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-oxforddict_23-0) ["GIF"](https://web.archive.org/web/20141012205125/http://www.oxforddictionaries.com/definition/english/GIF). *Oxford Dictionaries Online*. Oxford University Press. Archived from [the original](http://www.oxforddictionaries.com/definition/english/GIF) on 12 October 2014. Retrieved 7 October 2014.
24. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-24) ["gif noun - Definition, pictures, pronunciation and usage notes | Oxford Advanced Learner's Dictionary"](https://www.oxfordlearnersdictionaries.com/definition/english/gif). *Oxford Learner's Dictionaries*. [Archived](https://web.archive.org/web/20201124151618/https://www.oxfordlearnersdictionaries.com/definition/english/gif) from the original on 24 November 2020. Retrieved 6 February 2021.
25. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-25) ["GIF | Definition of GIF by Oxford Dictionary"](https://web.archive.org/web/20210213163951/https://www.lexico.com/definition/gif). *[Lexico](https://en.wikipedia.org/wiki/Lexico)*. Archived from [the original](https://www.lexico.com/definition/gif) on 13 February 2021. Retrieved 6 February 2021.
26. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-26) Stevenson, Angus, ed. (2010). *Oxford Dictionary of English* (3rd ed.). Oxford University Press. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9780199571123](https://en.wikipedia.org/wiki/Special:BookSources/9780199571123). [OCLC](<https://en.wikipedia.org/wiki/OCLC_(identifier)>) [729551189](https://search.worldcat.org/oclc/729551189).
27. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-27) *The New Oxford American Dictionary* (2nd ed.). Oxford University Press. 2005. p. 711.
28. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-28) *The New Oxford American Dictionary* (3rd ed.). 2012. (part of the Macintosh built-in dictionaries).
29. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-29) O'Leary, Amy (21 May 2013). ["An Honor for the Creator of the GIF"](https://bits.blogs.nytimes.com/2013/05/21/an-honor-for-the-creator-of-the-gif/?smid=tw-nytimes). *The New York Times*. [Archived](https://web.archive.org/web/20130522145554/http://bits.blogs.nytimes.com/2013/05/21/an-honor-for-the-creator-of-the-gif/?smid=tw-nytimes) from the original on 22 May 2013. Retrieved 22 May 2013.
30. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-LAT20131204_30-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-LAT20131204_30-1) Rothberg, Daniel (4 December 2013). ["'Jeopardy' wades into 'GIF' pronunciation battle"](http://www.latimes.com/nation/shareitnow/la-sh-alex-trebek-gif-pronunciation-jeopardy-20131204,0,1162165.story#axzz2mYD3tX3M). *[Los Angeles Times](https://en.wikipedia.org/wiki/Los_Angeles_Times)*. [Archived](https://web.archive.org/web/20131206004148/http://www.latimes.com/nation/shareitnow/la-sh-alex-trebek-gif-pronunciation-jeopardy-20131204,0,1162165.story#axzz2mYD3tX3M) from the original on 6 December 2013. Retrieved 4 December 2013.
31. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-31) O'Leary, Amy (23 May 2013). ["Battle Over 'GIF' Pronunciation Erupts"](https://bits.blogs.nytimes.com/2013/05/23/battle-over-gif-pronunciation-erupts/?_r=0). *The New York Times*. [Archived](https://web.archive.org/web/20131216170719/http://bits.blogs.nytimes.com/2013/05/23/battle-over-gif-pronunciation-erupts/?_r=0) from the original on 16 December 2013. Retrieved 5 December 2013.
32. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Jif_CNN_32-0) Valinsky, Jordan (February 25, 2020). ["Jif settles the great debate with a GIF peanut butter jar"](https://www.cnn.com/2020/02/25/business/jif-gif-peanut-butter-trnd/index.html). *[CNN](https://en.wikipedia.org/wiki/CNN)*. [Archived](https://web.archive.org/web/20200225173743/https://www.cnn.com/2020/02/25/business/jif-gif-peanut-butter-trnd/index.html) from the original on February 25, 2020. Retrieved February 25, 2020.
33. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-karunya2012_33-0) Marur, D.R.; Bhaskar, V. (March 2012). ["Comparison of platform independent electronic document distribution techniques"](https://web.archive.org/web/20170702070125/http://www.ieee.org/conferences_events/conferences/conferencedetails/index.htm?Conf_ID=19586). *Devices, Circuits and Systems (ICDCS)*. [2012 International Conference on Devices, Circuits and Systems (ICDCS)](http://www.ieee.org/conferences_events/conferences/conferencedetails/index.htm?Conf_ID=19586). Karunya University; Coimbatore, India: IEEE. pp. 297–301. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/ICDCSyst.2012.6188724](https://doi.org/10.1109%2FICDCSyst.2012.6188724). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781457715457](https://en.wikipedia.org/wiki/Special:BookSources/9781457715457). Archived from [the original](http://www.ieee.org/conferences_events/conferences/conferencedetails/index.htm?Conf_ID=19586) on 2 July 2017. Retrieved 11 March 2015.
34. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-proandroid11_34-0) S. Chin; D. Iverson; O. Campesato; P. Trani (2011). [*Pro Android Flash*](http://yuliana.lecturer.pens.ac.id/Android/Buku/Pro-Android-Flash.pdf) (PDF). New York: Apress. p. 350. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781430232315](https://en.wikipedia.org/wiki/Special:BookSources/9781430232315). [Archived](https://web.archive.org/web/20150402110502/http://yuliana.lecturer.pens.ac.id/Android/Buku/Pro-Android-Flash.pdf) (PDF) from the original on 2 April 2015. Retrieved 11 March 2015.
35. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-35) Bakhshi, Saeideh; Shamma, David A.; Kennedy, Lyndon; Song, Yale; de Juan, Paloma; Kaye, Joseph "Jofish" (7 May 2016). ["Fast, Cheap, and Good: Why Animated GIFs Engage Us"](https://doi.org/10.1145/2858036.2858532). *Proceedings of the 2016 CHI Conference on Human Factors in Computing Systems*. pp. 575–586. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/2858036.2858532](https://doi.org/10.1145%2F2858036.2858532). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781450333627](https://en.wikipedia.org/wiki/Special:BookSources/9781450333627). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [7417853](https://api.semanticscholar.org/CorpusID:7417853). Retrieved 17 August 2022.
36. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-36) Highfield, Tim; Leaver, Tama (2016). ["Instagrammatics and digital methods: studying visual social media, from selfies and GIFs to memes and emoji"](https://doi.org/10.1080/22041451.2016.1155332). *Communication Research and Practice*. **2** (1): 47–62. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1080/22041451.2016.1155332](https://doi.org/10.1080%2F22041451.2016.1155332). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[20.500.11937/36939](https://hdl.handle.net/20.500.11937%2F36939). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [148538216](https://api.semanticscholar.org/CorpusID:148538216). Retrieved 17 August 2022.
37. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-aminet_37-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-aminet_37-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-aminet_37-2) Andreas Kleinert (2007). ["GIF 24 Bit (truecolor) extensions"](https://web.archive.org/web/20120316215949/http://uk.aminet.net/docs/misc/GIF24.readme). Archived from [the original](http://uk.aminet.net/docs/misc/GIF24.readme) on 16 March 2012. Retrieved 23 March 2012.
38. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-philhoward_38-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-philhoward_38-1) Philip Howard. ["True-Color GIF Example"](https://web.archive.org/web/20150222123613/http://phil.ipal.org/tc.html). Archived from [the original](http://phil.ipal.org/tc.html) on 22 February 2015. Retrieved 23 March 2012.
39. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-39) ["Nullsleep - Jeremiah Johnson - Animated GIF Minimum Frame Delay Browser Compatibility Study"](https://nullsleep.tumblr.com/post/16524517190/animated-gif-minimum-frame-delay-browser-compatibility). [Archived](https://web.archive.org/web/20141010173918/http://nullsleep.tumblr.com/post/16524517190/animated-gif-minimum-frame-delay-browser-compatibility) from the original on 10 October 2014. Retrieved 26 May 2015.
40. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-40) ["They're different! How to match the animation rate of gif files accross \[*sic*\] browsers"](https://web.archive.org/web/20170201034945/http://blog.fenrir-inc.com/us/2012/02/theyre-different-how-to-match-the-animation-rate-of-gif-files-accross-browsers.html). *Developer's Blog*. 14 February 2012. Archived from [the original](http://blog.fenrir-inc.com/us/2012/02/theyre-different-how-to-match-the-animation-rate-of-gif-files-accross-browsers.html) on 1 February 2017. Retrieved 15 June 2017.
41. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-41) Royal Frazier. ["All About GIF89a"](https://web.archive.org/web/19990418091037/http://www6.uniovi.es/gifanim/gifabout.htm). Archived from [the original](http://www6.uniovi.es/gifanim/gifabout.htm) on 18 April 1999. Retrieved 7 January 2013.
42. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-42) Scott Walter (1996). *Web Scripting Secret Weapons*. [Que Publishing](https://en.wikipedia.org/wiki/Que_Publishing). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-7897-0947-3](https://en.wikipedia.org/wiki/Special:BookSources/0-7897-0947-3).
43. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-43) ["XMP Specification Part 3: Storage in Files"](https://wwwimages2.adobe.com/content/dam/acom/en/devnet/xmp/pdfs/XMP%20SDK%20Release%20cc-2016-08/XMPSpecificationPart3.pdf) (PDF). Adobe. 2016. pp. 11–12. [Archived](https://web.archive.org/web/20180225154501/https://wwwimages2.adobe.com/content/dam/acom/en/devnet/xmp/pdfs/XMP%20SDK%20Release%20cc-2016-08/XMPSpecificationPart3.pdf) (PDF) from the original on 25 February 2018. Retrieved 16 August 2018.
44. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-2) [4](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-3) [5](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-4) [6](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-5) [7](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-PNG_44-6) Greg Roelofs. ["History of the Portable Network Graphics (PNG) Format"](http://www.libpng.org/pub/png/pnghist.html). [Archived](https://web.archive.org/web/20120307042624/http://www.libpng.org/pub/png/pnghist.html) from the original on 7 March 2012. Retrieved 23 March 2012.
45. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-KYZ_45-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-KYZ_45-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-KYZ_45-2) Stuart Caie. ["Sad day... GIF patent dead at 20"](http://www.kyzer.me.uk/essays/giflzw/). [Archived](https://web.archive.org/web/20120210060008/http://www.kyzer.me.uk/essays/giflzw/) from the original on 10 February 2012. Retrieved 23 March 2012.
46. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-46) [US 4558302](https://worldwide.espacenet.com/textdoc?DB=EPODOC&IDX=US4558302), [Welch, Terry A.](https://en.wikipedia.org/wiki/Terry_Welch), published 10 December 1985,  assigned to [Sperry Corp.](https://en.wikipedia.org/wiki/Sperry_Corp.)
47. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-47) [JP patent S5719857A](https://worldwide.espacenet.com/textdoc?DB=EPODOC&IDX=JPS5719857A), Kanatsu, Jiyun, "Data compression storage device", published 2 February 1982,  assigned to [NEC](https://en.wikipedia.org/wiki/NEC)
48. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-48) [JP patent S57101937A](https://worldwide.espacenet.com/textdoc?DB=EPODOC&IDX=JPS57101937A), Kanatsu, Jiyun, "Data storage device", published 1986-20-24,  assigned to [NEC](https://en.wikipedia.org/wiki/NEC)
49. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-49) [DE patent 3118676](https://worldwide.espacenet.com/textdoc?DB=EPODOC&IDX=DE3118676), Eckhart, Heinz Karl, "Verfahren zur Kompression redundanter Folgen serieller Datenelemente \[Method for compressing redundant sequences of serial data elements\]", published 2 December 1982
50. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-50) [U.S. patent 4,558,302](https://patents.google.com/patent/US4558302)
51. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-cloanto_51-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-cloanto_51-1) ["The GIF Controversy: A Software Developer's Perspective"](https://mike.pub/19950127-gif-lzw). 27 January 1995. [Archived](https://web.archive.org/web/20160823024419/https://mike.pub/19950127-gif-lzw) from the original on 23 August 2016. Retrieved 26 May 2015.
52. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-LPF_52-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-LPF_52-1) ["Unisys Clarifies Policy Regarding Patent Use in On-Line Service Offerings"](https://web.archive.org/web/20070207110047/http://lpf.ai.mit.edu/Patents/Gif/unisys.html). Archived from [the original](https://www.thefreelibrary.com/UNISYS+CLARIFIES+POLICY+REGARDING+PATENT+USE+IN+ON-LINE+SERVICE+...-a016000999) on 7 February 2007. – archived by [League for Programming Freedom](https://en.wikipedia.org/wiki/League_for_Programming_Freedom)
53. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-53) ["Libungif"](https://directory.fsf.org/wiki/Libungif). [Archived](https://web.archive.org/web/20150413095700/http://directory.fsf.org/wiki/Libungif) from the original on 13 April 2015. Retrieved 26 May 2015.
54. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-54) Cargill, Tom (1 October 2001). ["Replacing a Dictionary with a Square Root"](https://web.archive.org/web/20170628173622/http://www.drdobbs.com/architecture-and-design/replacing-a-dictionary-with-a-square-roo/184404817). *[Dr. Dobb's Journal](https://en.wikipedia.org/wiki/Dr._Dobb's_Journal)*. Archived from [the original](http://www.drdobbs.com/architecture-and-design/replacing-a-dictionary-with-a-square-roo/184404817) on 28 June 2017. Retrieved 20 January 2017.
55. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Unisys_55-0) ["LZW Software and Patent Information"](https://web.archive.org/web/20090608194513/http://www.unisys.com/about__unisys/lzw/lzw__license__english.htm). Archived from [the original](http://www.unisys.com/about__unisys/lzw/lzw__license__english.htm) on 8 June 2009. Retrieved 31 January 2007. – clarification of 2 September 1999
56. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-slashdot_56-0) [Unisys Not Suing (most) Webmasters for Using GIFs](https://slashdot.org/story/99/08/31/0143246/unisys-not-suing-most-webmasters-for-using-gifs) [Archived](https://web.archive.org/web/20170510024223/https://slashdot.org/story/99/08/31/0143246/unisys-not-suing-most-webmasters-for-using-gifs) 10 May 2017 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) – [Slashdot](https://en.wikipedia.org/wiki/Slashdot) investigation into the controversy
57. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-57) ["Burn All GIFs Day"](https://web.archive.org/web/19991013083423/http://burnallgifs.org/). Archived from [the original](http://burnallgifs.org/) on 13 October 1999.
58. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-burn_58-0) [Burn All GIFs](http://burnallgifs.org/archives/) [Archived](https://web.archive.org/web/20070203044403/http://burnallgifs.org/archives/) 3 February 2007 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) – A project of the League for Programming Freedom (latest version)
59. [1](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Unisys2_59-0) [2](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Unisys2_59-1) [3](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-Unisys2_59-2) ["License Information on GIF and Other LZW-based Technologies"](https://web.archive.org/web/20090602212118/http://www.unisys.com/about__unisys/lzw). Archived from [the original](http://www.unisys.com/about__unisys/lzw) on 2 June 2009. Retrieved 26 April 2005.
60. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-60) ["Why There Are No GIF Files on GNU Web Pages"](https://www.gnu.org/philosophy/gif.html). Free Software Foundation. [Archived](https://web.archive.org/web/20120519232602/http://www.gnu.org/philosophy/gif.html) from the original on 19 May 2012. Retrieved 19 May 2012.
61. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-png_fea_61-0) ["PNG versus GIF Compression"](http://www.websiteoptimization.com/speed/tweak/png/). 31 March 2007. [Archived](https://web.archive.org/web/20090715080828/http://www.websiteoptimization.com/speed/tweak/png/) from the original on 15 July 2009. Retrieved 8 June 2009.
62. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-62) ["AlphaImageLoader Filter"](<http://msdn.microsoft.com/en-us/library/ms532969(VS.85).aspx>). Microsoft. 4 September 2012. [Archived](<https://web.archive.org/web/20141003214847/http://msdn.microsoft.com/en-us/library/ms532969(VS.85).aspx>) from the original on 3 October 2014. Retrieved 26 May 2015.
63. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-new_ie7_63-0) ["What's New in Internet Explorer 7"](http://msdn.microsoft.com/en-us/library/ms649487%28VS.85%29.aspx). *[MSDN](https://en.wikipedia.org/wiki/MSDN)*. [Archived](<https://web.archive.org/web/20090301140032/http://msdn.microsoft.com/en-us/library/ms649487(VS.85).aspx>) from the original on 1 March 2009. Retrieved 6 March 2009.
64. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-png_opt_64-0) ["PNG Image File Format"](http://www.scantips.com/basics9p.html). [Archived](https://web.archive.org/web/20090614110627/http://www.scantips.com/basics9p.html) from the original on 14 June 2009. Retrieved 8 June 2009.
65. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-65) ["Can I use... Support tables for HTML5, CSS3, etc"](https://caniuse.com/#feat=apng). *caniuse.com*. [Archived](https://web.archive.org/web/20180219074228/https://caniuse.com/#feat=apng) from the original on 19 February 2018. Retrieved 10 April 2020.
66. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-66) ["VOTE FAILED: APNG 20070405a"](https://sourceforge.net/mailarchive/message.php?msg_id=131482). [SourceForge](https://en.wikipedia.org/wiki/SourceForge) mailing list. 20 April 2007. [Archived](https://web.archive.org/web/20130213103632/http://sourceforge.net/mailarchive/message.php?msg_id=131482) from the original on 13 February 2013. Retrieved 14 July 2013.
67. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-proposalcomparison_67-0) ["Discussion for a simple "animated" PNG format"](https://web.archive.org/web/20090226103407/http://gjuyn.xs4all.nl/pnganim.html). Archived from [the original](http://gjuyn.xs4all.nl/pnganim.html) on 26 February 2009. Retrieved 12 July 2011.
68. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-APNG_68-0) ["APNG Specification"](https://wiki.mozilla.org/APNG_Specification). [Archived](https://web.archive.org/web/20100705233055/https://wiki.mozilla.org/APNG_Specification) from the original on 5 July 2010. Retrieved 26 May 2015.
69. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-mozlabsapng_69-0) ["Mozilla Labs » Blog Archive » Better animations in Firefox 3"](https://blog.mozilla.org/labs/2007/08/better-animations-in-firefox-3/). 13 August 2007. [Archived](https://web.archive.org/web/20160307093938/https://blog.mozilla.org/labs/2007/08/better-animations-in-firefox-3/) from the original on 7 March 2016. Retrieved 3 February 2016.
70. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-70) ["195280 – Removal of MNG/JNG support"](https://bugzilla.mozilla.org/show_bug.cgi?id=195280). [Archived](https://web.archive.org/web/20210225102000/https://bugzilla.mozilla.org/show_bug.cgi?id=195280) from the original on 25 February 2021. Retrieved 26 May 2015.
71. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-71) ["18574 – (mng) restore support for MNG animation format and JNG image format"](https://bugzilla.mozilla.org/show_bug.cgi?id=18574). [Archived](https://web.archive.org/web/20210317013748/https://bugzilla.mozilla.org/show_bug.cgi?id=18574) from the original on 17 March 2021. Retrieved 26 May 2015.
72. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-72) ["Chromium Blog: Chrome 32 Beta: Animated WebP images and faster Chrome for Android touch input"](https://blog.chromium.org/2013/11/chrome-32-beta-animated-webp-images-and.html). Blog.chromium.org. 21 November 2013. [Archived](https://web.archive.org/web/20180717235844/https://blog.chromium.org/2013/11/chrome-32-beta-animated-webp-images-and.html) from the original on 17 July 2018. Retrieved 1 February 2014.
73. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-73) ["Frequently Asked Questions"](https://developers.google.com/speed/webp/faq). *Google for Developers*. Retrieved 26 September 2026.
74. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-74) Calou, Juan. ["SVG Animation - A Guide"](https://www.toptal.com/front-end/svg-animation-guide). *Toptal*. Retrieved 15 March 2024.
75. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-75) ["Introducing GIFV - Imgur Blog"](http://imgur.com/blog/2014/10/09/introducing-gifv/). imgur.com. 9 October 2014. [Archived](https://web.archive.org/web/20141214115941/http://imgur.com/blog/2014/10/09/introducing-gifv/) from the original on 14 December 2014. Retrieved 14 December 2014.
76. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-76) Thomson, Gavin; Shah, Athar (2017). ["Introducing HEIF and HEVC"](https://devstreaming-cdn.apple.com/videos/wwdc/2017/503i6plfvfi7o3222/503/503_introducing_heif_and_hevc.pdf) (PDF). [Apple Inc.](https://en.wikipedia.org/wiki/Apple_Inc.) [Archived](https://web.archive.org/web/20200119034339/https://devstreaming-cdn.apple.com/videos/wwdc/2017/503i6plfvfi7o3222/503/503_introducing_heif_and_hevc.pdf) (PDF) from the original on 19 January 2020. Retrieved 5 August 2019.
77. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-77) ["HEIF Comparison - High Efficiency Image File Format"](https://nokiatech.github.io/heif/comparison.html). [Nokia Technologies](https://en.wikipedia.org/wiki/Nokia_Technologies). [Archived](https://web.archive.org/web/20190725135250/http://nokiatech.github.io/heif/comparison.html) from the original on 25 July 2019. Retrieved 5 August 2019.
78. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-78) ["#3271 (Allow using additional pixel formats with libvpx-vp9) – FFmpeg"](https://trac.ffmpeg.org/ticket/3271?cversion=0&cnum_hist=3). *trac.ffmpeg.org*. [Archived](https://web.archive.org/web/20200616041834/https://trac.ffmpeg.org/ticket/3271?cversion=0&cnum_hist=3) from the original on 16 June 2020. Retrieved 10 April 2020.
79. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-79) Dewey, Caitlin. ["Meet the technology that could make GIFs obsolete"](https://www.washingtonpost.com/blogs/style-blog/wp/2014/04/08/meet-the-technology-that-could-make-gifs-obsolete/). *[The Washington Post](https://en.wikipedia.org/wiki/The_Washington_Post)*. [Archived](https://web.archive.org/web/20150511102846/http://www.washingtonpost.com/blogs/style-blog/wp/2014/04/08/meet-the-technology-that-could-make-gifs-obsolete/) from the original on 11 May 2015. Retrieved 4 February 2015.
80. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-80) ["WebM support on 4chan"](http://blog.4chan.org/post/81896300203/webm-support-on-4chan). [4chan Blog](https://en.wikipedia.org/wiki/4chan). Retrieved 4 February 2015.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: url-status ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_url-status))
81. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-81) ["Introducing GIFV"](http://blog.imgur.com/2014/10/09/introducing-gifv/). Imgur. 9 August 2014. [Archived](https://web.archive.org/web/20200505012906/https://blog.imgur.com/2014/10/09/introducing-gifv/) from the original on 5 May 2020. Retrieved 21 July 2016.
82. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-82) Allan, Patrick (9 October 2014). ["Imgur Revamps GIFs for Faster Speeds and Higher Quality with GIFV"](https://lifehacker.com/imgur-revamps-gifs-for-faster-speeds-and-higher-quality-1644494212). [Lifehacker](https://en.wikipedia.org/wiki/Lifehacker). [Archived](https://web.archive.org/web/20150203080613/http://lifehacker.com/imgur-revamps-gifs-for-faster-speeds-and-higher-quality-1644494212) from the original on 3 February 2015. Retrieved 4 February 2015.
83. [↑](http://en.wikipedia.org/wiki/Graphics_Interchange_Format#cite_ref-83) ["GIF Revolution"](https://telegram.org/blog/gif-revolution). *Official Telegram Blog*. 4 January 2016. [Archived](https://web.archive.org/web/20160110202119/https://telegram.org/blog/gif-revolution) from the original on 10 January 2016. Retrieved 4 January 2016.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=GIF&action=edit&section=24)\]

[GIF file format](https://commons.wikimedia.org/wiki/Category:GIF%20file%20format).

- [The GIFLIB project](https://giflib.sourceforge.net/)
- [spec-gif89a.txt](https://www.w3.org/Graphics/GIF/spec-gif89a.txt) GIF 89a specification on [w3.org](https://en.wikipedia.org/wiki/W3.org)
- [GIF 89a specification reformatted into HTML](https://web.archive.org/web/20160304075538/http://qalle.net/gif89a.php)
- [LZW and GIF explained](https://www.eecis.udel.edu/~amer/CISC651/lzw.and.gif.explained.html)
- [Animated GIFs](https://www.pbs.org/video/-off-book-animated-gifs/): a six-minute documentary produced by [Off Book (web series)](<https://en.wikipedia.org/wiki/Off_Book_(web_series)>)
