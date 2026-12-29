---
source_url: http://en.wikipedia.org/wiki/BMP_file_format
ingested: 2026-12-28
kind: web-capture
title: "BMP file format"
sha256: 1b6860d7a42d45dd8b50fa507150f19df374fced5af5cc8f00b050d42017e2d9
---
# BMP file format

| Windows Bitmap |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | `.bmp`, `.dib` | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) | `image/bmp`<sup>[\[1\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-1)</sup> `image/x-bmp` | 
| [Type code](https://en.wikipedia.org/wiki/Resource_fork#Types) | `'BMP '` `'BMPf'` `'BMPp'` | 
| [Uniform Type Identifier (UTI)](https://en.wikipedia.org/wiki/Uniform_Type_Identifier) | com.microsoft.bmp | 
| Developed by | [Microsoft Corporation](https://en.wikipedia.org/wiki/Microsoft_Corporation) | 
| Initial release | December 1987 | 
| Type of format | [Raster graphics](https://en.wikipedia.org/wiki/Raster_graphics) | 
| [Open format](https://en.wikipedia.org/wiki/Open_file_format)? | [OSP](https://en.wikipedia.org/wiki/Microsoft_Open_Specification_Promise) for [WMF](https://en.wikipedia.org/wiki/Windows_Metafile) | 

The **BMP file format** (also known as **bitmap image file)** the **Windows Bitmap** file format, or simply **bitmap**, is a [raster graphics](https://en.wikipedia.org/wiki/Raster_graphics) [image file format](https://en.wikipedia.org/wiki/Image_file_format) used to store [bitmap](https://en.wikipedia.org/wiki/Bitmap) [digital images](https://en.wikipedia.org/wiki/Digital_image), independently of the [display device](https://en.wikipedia.org/wiki/Display_device) (such as a [graphics adapter](https://en.wikipedia.org/wiki/Graphics_adapter)).<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> The underlying device-independent bitmap representation is commonly called a **DIB**: it consists of a DIB header, optional color information, and pixel data, describing the image independently of the display device; a BMP file wraps such a DIB in an additional 14-byte file header. It originated in the closely linked early development of [Microsoft Windows](https://en.wikipedia.org/wiki/Microsoft_Windows) and [OS/2](https://en.wikipedia.org/wiki/OS/2), whose bitmap formats were at first identical;<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup>; used by the [GDI](https://en.wikipedia.org/wiki/Graphics_Device_Interface) subsystem of both platforms, it is sometimes called the *Windows and OS/2 bitmap file format* and is usually named with the [file extension](https://en.wikipedia.org/wiki/File_extension) .bmp or .dib.[\[4\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-LoC-4)

The BMP file format is capable of storing [two-dimensional](https://en.wikipedia.org/wiki/2D_computer_graphics) digital images in various [color depths](https://en.wikipedia.org/wiki/Color_depth), and optionally with [data compression](https://en.wikipedia.org/wiki/Data_compression), [alpha channels](https://en.wikipedia.org/wiki/Alpha_compositing), and [color profiles](https://en.wikipedia.org/wiki/Color_management).[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)

The format's simplicity, its familiarity on Windows, and its status as a relatively well-documented, [open](https://en.wikipedia.org/wiki/Open_format) format have made it very widely supported, so that image-processing programs on many operating systems can read and write BMP files.[\[5\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-5)<sup>[\[4\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-LoC-4)</sup> The same bitmap structure is embedded in related Windows formats: [ICO](<https://en.wikipedia.org/wiki/ICO_(file_format)>) and CUR files, for example, contain images that begin with a BITMAPINFOHEADER. Because uncompressed BMP files hold a great deal of redundant data, they can often be reduced substantially by general-purpose [lossless compression](https://en.wikipedia.org/wiki/Lossless_data_compression) such as [ZIP](<https://en.wikipedia.org/wiki/ZIP_(file_format)>) or [RAR](<https://en.wikipedia.org/wiki/RAR_(file_format)>).

The bitmap header structures were documented from the outset in Microsoft's general Windows and OS/2 programmer's references rather than in a specification dedicated to BMP alone;<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> a formal specification of the same structures, using normative language, was only later folded into the [Windows Metafile](https://en.wikipedia.org/wiki/Windows_Metafile) (WMF) specification,<sup>[\[6\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-v11-6)</sup> which Microsoft placed under its [Open Specification Promise](https://en.wikipedia.org/wiki/Microsoft_Open_Specification_Promise).

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=1)\]

The bitmap formats associated with [Microsoft Windows](https://en.wikipedia.org/wiki/Microsoft_Windows) are among the oldest image formats on the [IBM PC](https://en.wikipedia.org/wiki/IBM_Personal_Computer), having originated with the first release of Windows and evolved alongside it — and, for a time, alongside [OS/2](https://en.wikipedia.org/wiki/OS/2) — over the following decade. Because the format carries no field recording its header version, the successive variants are distinguished by the size of their header, and an application identifies a variant by reading the header-size field at the start of the bitmap header.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)

[Windows 1.0](https://en.wikipedia.org/wiki/Windows_1.0) (1985) introduced only a simple *device-dependent bitmap* (DDB) — not yet the device-independent, DIB-based file format described in this article — highly dependent on the output device for which it was created, so a bitmap suited to one display was not necessarily usable on another.<sup>[\[8\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-petzold-8)</sup> A program created such a bitmap through handle-based [GDI](https://en.wikipedia.org/wiki/Graphics_Device_Interface) calls and loaded it from a module's resources; the BITMAP structure recorded only its width, height, plane count and bits-per-pixel, and the raw bits followed in the device's own format, with no color table of its own.[\[9\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win20ref-9)

While these early versions of Windows were being developed, Microsoft shared responsibility with [IBM](https://en.wikipedia.org/wiki/IBM) for the first releases of [OS/2](https://en.wikipedia.org/wiki/OS/2), whose [Presentation Manager](https://en.wikipedia.org/wiki/Presentation_Manager) graphical interface used a closely related bitmap format. According to the *Encyclopedia of Graphics File Formats*, support for a programmable color palette was added to both Windows and BMP as [Windows 2.x](https://en.wikipedia.org/wiki/Windows_2.x) (1987) was being developed, making its DIB format identical to that of [OS/2 1.1](https://en.wikipedia.org/wiki/OS/2_1.1) (1988).[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> This *device-independent bitmap* (DIB) emerged from that joint work, and sources differ over which side originated it — and even over when it reached Windows. The *Encyclopedia* credits Windows itself, with Presentation Manager adopting the format afterward.<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> Other accounts instead trace the DIB to OS/2: [Charles Petzold](https://en.wikipedia.org/wiki/Charles_Petzold) writes that the DIB "is new in Windows 3" and "an extension of the bitmap format supported in the OS/2 1.1 Presentation Manager",[\[8\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-petzold-8)<sup>[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)</sup> and a 1990 *BYTE* column reported that "DIBs first surfaced in OS/2 1.1 as the Graphics Programming Interface bit map".<sup>[\[10\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bytedibs-10)</sup> Raymond Chen, a longtime Microsoft engineer, dates this earlier, to Windows 2.0, stating that "Windows 2.0 adopted OS/2's bitmap format in order to foster interoperability" between the two systems.[\[11\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-oldnewthing-11)

That early format used a 12-byte information header — later named BITMAPCOREHEADER — whose leading size field was required to be 12.<sup>[\[12\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ref11-12)</sup> IBM's own documentation,<sup>[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)</sup> and that same Microsoft reference,<sup>[\[12\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ref11-12)</sup> instead name this OS/2 header BITMAPINFOHEADER — the same name Microsoft later gave the unrelated 40-byte structure below. To avoid that collision, some secondary sources instead call the OS/2 1.x and 2.x headers OS21XBITMAPHEADER and OS22XBITMAPHEADER;<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> this article uses IBM's own names for them.

[Windows 3.0](https://en.wikipedia.org/wiki/Windows_3.0) (1990) carried the device-independent bitmap forward in the form still dominant today, built around a new 40-byte BITMAPINFOHEADER, which superseded the earlier 12-byte header. When written to disk with a BITMAPFILEHEADER, this became the basis of the modern BMP file format.[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)<sup>[\[8\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-petzold-8)</sup> The release also added [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) for 4- and 8-bit-per-pixel (bpp) images (BI\_RLE4 and BI\_RLE8),<sup>[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)</sup> and still accepted the older 12-byte header, which it documented as a BITMAPCOREHEADER "compatible with … OS/2 Presentation Manager versions 1.1 and 1.2".[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)

[OS/2 2.0](https://en.wikipedia.org/wiki/OS/2_2.0) (1992) then extended its version independently. The 64-byte BITMAPINFOHEADER2 widened the dimensions to 32 bits and added 24-bit [RLE](https://en.wikipedia.org/wiki/Run-length_encoding) compression and [Huffman 1D](https://en.wikipedia.org/wiki/Huffman_coding) compression for bi-level images.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> OS/2 also defined a bitmap-array container — identified by the BA signature and holding images tagged BM, IC, PT, CI or CP — that could bundle several device-dependent and device-independent renderings of a bitmap, icon or pointer in a single file, the device-independent version first.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> As the two companies' operating-system efforts diverged, the Windows and OS/2 formats grew steadily further apart.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)

[Windows NT](https://en.wikipedia.org/wiki/Windows_NT) (1993) introduced support for using BI\_BITFIELDS with 16- and 32-bpp DIBs, with the color masks following the 40-byte header instead of a color table.<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> Two further, historically undocumented header variants of 52 and 56 bytes, which fold those RGB masks (and an alpha mask) into the header itself, are also encountered (described [below](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header)).

[Windows 95](https://en.wikipedia.org/wiki/Windows_95) (1995) introduced the 108-byte BITMAPV4HEADER, later also supported by [Windows NT 4.0](https://en.wikipedia.org/wiki/Windows_NT_4.0) (1996), which added an explicit alpha-channel mask together with a color-space identifier, [CIE](https://en.wikipedia.org/wiki/CIE_1931_color_space) color endpoints and per-channel [gamma](https://en.wikipedia.org/wiki/Gamma_correction) values, allowing [Image Color Matching](https://en.wikipedia.org/wiki/Color_management) information to travel with the bitmap.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)[Windows 98](https://en.wikipedia.org/wiki/Windows_98) (1998) followed with the 124-byte BITMAPV5HEADER, later also supported by [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) (1999), which can embed or link an [ICC color profile](https://en.wikipedia.org/wiki/ICC_profile).[\[4\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-LoC-4)

Independently of this header-borne alpha mask (see [below](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header)), the [alpha-blending](https://en.wikipedia.org/wiki/Alpha_compositing) functions available in [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) and later could take a per-pixel alpha value directly from a 32-bit BI\_RGB image, with no color mask involved.[\[14\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-AlphaBlending-14)[\[15\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BlendFunction-15)

Rather than being defined in a single specification dedicated to BMP, the format's structures were documented release by release inside the general Windows and OS/2 programmer's references, header files and online help.<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> The later [Windows Metafile](https://en.wikipedia.org/wiki/Windows_Metafile) specification was the first to define these structures formally, in normative language.[\[6\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-v11-6)

## Windows bitmap format

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=2)\]

The bitmap image file consists of fixed-size structures (headers) as well as variable-sized structures appearing in a predetermined sequence. Many different versions of some of these structures can appear in the file, due to the long evolution of this file format. Some applications create bitmap image files which are not compliant with the Microsoft documentation; not all fields are used, and a value of 0 will be found in these unused fields.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> All multi-byte integer fields defined by the BMP and Windows/OS/2 bitmap structures — every header field, as well as the color masks — are stored in [little-endian](https://en.wikipedia.org/wiki/Little-endian) byte order, a heritage of the format's origin on Intel-based machines.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)

A device-independent bitmap (DIB) is a format for defining bitmaps at various color resolutions so that an image can be moved from one device to another independently of the display hardware — hence the "device-independent" in the name. Unlike a device-dependent bitmap, which exists inside the system as a bitmap object, a DIB is an external format, normally transported in metafiles, in BMP files, and on the clipboard (the CF\_DIB data format).<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> A BMP file and a bare DIB are not identical, however: the file begins with the 14-byte bitmap file header (BITMAPFILEHEADER), whereas a DIB transported in a metafile or on the clipboard omits that header and begins directly with the DIB header.

Diagram 1 shows the layout of a BMP file using the BITMAPV5HEADER, the most extensive Windows DIB header — it appears in the diagram because it contains every field added by the successive header extensions. Earlier DIB header variants contain fewer fields, but the structures they define form the initial part of the same layout; the variant actually present in a given file is determined by the DIB header's size field.

In its simplest form, a BMP file contains three structures in sequence: the 14-byte bitmap file header (BITMAPFILEHEADER), which identifies the file and records the offset of the pixel array; a DIB header — most commonly BITMAPINFOHEADER — whose size determines the header variant; and the pixel array, which holds the image data, with each row (scan line) padded to a multiple of four bytes.

Beyond this minimal layout, a file may contain further structures, depending on the pixel format and the header variant:

- **Color masks** — RGB masks may follow a BITMAPINFOHEADER when biCompression is BI\_BITFIELDS; in BITMAPV4HEADER and later, the masks are stored as header fields.
- **Color table** — an array of RGBQUAD entries; required for indexed-color images (8 bpp or less) and normally absent at 16 bpp and above.
- **ICC color profile** — available only with BITMAPV5HEADER; it may be embedded in the file or referenced by a path to an external profile.<sup>[\[17\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBHeaderTypes-17)</sup>

Because the pixel array and the optional profile are located by offset fields rather than fixed positions, the format also permits small alignment gaps before them. In practice such gaps are almost always absent.

### File header

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=3)\]

This block of bytes (BITMAPFILEHEADER) stands at the start of the file and is used to identify it: an application typically reads it first to confirm that the file is a BMP file and is not damaged.

| Windows BITMAPFILEHEADER \[2\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member <sup>[\[18\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPFILEHEADER-msdn-18)</sup> | Description | 
|---|---|---|---|
| 0 | 2 | bfType | The [header field](https://en.wikipedia.org/wiki/File_format#Magic_number) used to identify the file; it must be `BM` (the ASCII characters "B" and "M", `0x424D`). | 
| 2 | 4 | bfSize | The size of the BMP file in bytes | 
| 6 | 2 | bfReserved1 | Reserved; must be zero | 
| 8 | 2 | bfReserved2 | Reserved; must be zero | 
| 10 | 4 | bfOffBits | The offset, i.e. starting address, of the byte where the bitmap image data (pixel array) can be found. | 

### DIB header

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=4)\]

The DIB header records the image's dimensions, color depth, compression method and related properties. It comes in several variants that all begin with a 32-bit size field, which tells an application which variant is present, since Microsoft extended the format several times. The 12-byte BITMAPCOREHEADER is the oldest and simplest variant; the 40-byte BITMAPINFOHEADER introduced with [Windows 3.0](https://en.wikipedia.org/wiki/Windows_3.0) is the common format still written today, and BITMAPV4HEADER and later extend it further.

| Windows DIB headers |  |  |  | 
|---|---|---|---|
| Size (bytes) | Header name | OS support | Features | 
|---|---|---|---|
| 12 | BITMAPCOREHEADER | [OS/2 1.1](https://en.wikipedia.org/wiki/OS/2_1.1)<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup>; [Windows 3.0](https://en.wikipedia.org/wiki/Windows_3.0)<sup>[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)</sup><sup>[\[8\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-petzold-8)</sup> | The original and smallest DIB header; stores width and height as 16-bit values and supports no compression. | 
| 40 | BITMAPINFOHEADER | [Windows 3.0](https://en.wikipedia.org/wiki/Windows_3.0)<sup>[\[7\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-win30ref-7)</sup><sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> | Extends bitmap width and height to 4 bytes. Adds RLE compression. | 
| 108 | BITMAPV4HEADER | [Windows NT 4.0](https://en.wikipedia.org/wiki/Windows_NT_4.0), [95](https://en.wikipedia.org/wiki/Windows_95)<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> | Adds color space type and [gamma correction](https://en.wikipedia.org/wiki/Gamma_correction) | 
| 124 | BITMAPV5HEADER | [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000), [98](https://en.wikipedia.org/wiki/Windows_98)<sup>[\[4\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-LoC-4)</sup> | Adds a rendering intent and [ICC color profiles](https://en.wikipedia.org/wiki/ICC_profile) | 

The 12-byte BITMAPCOREHEADER — identical to the [OS/2 1.1](https://en.wikipedia.org/wiki/OS/2_1.1) header (detailed [below](http://en.wikipedia.org/wiki/BMP_file_format#DIB_headers)) — contains:

| Windows BITMAPCOREHEADER \[19\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member | Description | 
|---|---|---|---|
| 14 | 4 | bcSize | The size of this header, in bytes (12) | 
| 18 | 2 | bcWidth | The bitmap width in pixels (unsigned 16-bit) | 
| 20 | 2 | bcHeight | The bitmap height in pixels (unsigned 16-bit) | 
| 22 | 2 | bcPlanes | The number of color planes (must be 1) | 
| 24 | 2 | bcBitCount | The number of bits per pixel | 

For compatibility reasons, most applications write the older BITMAPINFOHEADER, which remains the common Windows format; it is described in the next table. Unless explicitly noted, the members in this table are unsigned integers.

| Windows BITMAPINFOHEADER \[2\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member <sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> | Description | 
|---|---|---|---|
| 14 | 4 | biSize | The size of this header, in bytes (40) | 
| 18 | 4 | biWidth | The bitmap width in pixels (signed integer, but required to be positive) <sup>[\[21\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-BitmapInfoHeader-21)</sup> | 
| 22 | 4 | biHeight | The bitmap height in pixels (signed integer, must not be zero); a negative value selects top-down row order (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Row_order))<sup>[\[21\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-BitmapInfoHeader-21)</sup> | 
| 26 | 2 | biPlanes | The number of color planes (must be 1) | 
| 28 | 2 | biBitCount | The number of bits per pixel, which is the color depth of the image. Typical values are 1, 4, 8, 16, 24 and 32. | 
| 30 | 4 | biCompression | The compression method being used. Listed below | 
| 34 | 4 | biSizeImage | The image size. This is the size of the raw bitmap data; a dummy 0 can be given for BI\_RGB bitmaps. | 
| 38 | 4 | biXPelsPerMeter | The bitmap's intended horizontal resolution on the target device, in [pixels per meter](https://en.wikipedia.org/wiki/Pixel_density) (signed integer); an application can use it to pick the best-matching resource or print scale, but GDI itself never reads the field. 0 means unspecified.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> | 
| 42 | 4 | biYPelsPerMeter | The intended vertical resolution, in pixels per meter (signed integer); see biXPelsPerMeter above <sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> | 
| 46 | 4 | biClrUsed | The number of color table entries used by the bitmap, or, for 16 bpp and higher, the size of a color table used for palette optimization only — not as an index table for pixel values; 0 means the default size (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Color_table)) | 
| 50 | 4 | biClrImportant | The number of color table entries considered important for display, or 0 if all are (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Color_table)) | 

Versions after BITMAPINFOHEADER only add fields to its end. Two further extensions, rarely encountered and never officially documented by Microsoft, are known: the 52-byte BITMAPV2INFOHEADER adds fields to BITMAPINFOHEADER for red, green and blue color masks, and the 56-byte BITMAPV3INFOHEADER in turn adds a field to BITMAPV2INFOHEADER for an [alpha channel](https://en.wikipedia.org/wiki/Alpha_channel) mask, together forming an RGBA mask set later standardized as header fields in BITMAPV4HEADER (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks)). Their existence was confirmed by an Adobe employee, who stated that this documentation had at one point been included in official Microsoft documentation.<sup>[\[22\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-chriscox-22)</sup> The same engineer stated that [Photoshop](https://en.wikipedia.org/wiki/Adobe_Photoshop) writes only two DIB header sizes — the 40-byte BITMAPINFOHEADER and the 56-byte BITMAPV3INFOHEADER — reserving the latter for its advanced formats, among them 16-bpp images that carry an alpha channel, such as A1R5G5B5 and A4R4G4B4.[\[22\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-chriscox-22)[GIMP](https://en.wikipedia.org/wiki/GIMP) likewise offers 16-bpp A1R5G5B5 among its documented BMP export formats.[\[23\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-gimpbmp-23)

The compression method (offset 30) is most often BI\_RGB (0), meaning no compression. BI\_RLE8 (1) and BI\_RLE4 (2) apply [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) and are limited to 8- and 4-bpp bitmaps respectively. BI\_BITFIELDS (3), restricted to 16- or 32-bpp images,<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> means that three color masks specify the RGB bit layout for each pixel; their placement relative to the header is detailed [below](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks).

A handful of further values exist but are rarely encountered in practice: BI\_JPEG (4) and BI\_PNG (5) embed a [JPEG](https://en.wikipedia.org/wiki/JPEG) or [PNG](https://en.wikipedia.org/wiki/Portable_Network_Graphics) image in place of raw pixel data (from BITMAPV4HEADER on); these values are documented as valid only for the StretchDIBits and SetDIBitsToDevice functions, and only when their destination is a printer device, letting an application forward already-compressed image data straight to printers with hardware JPEG/PNG support rather than for general bitmap storage or display.<sup>[\[24\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-onlyprint-24)</sup> BI\_ALPHABITFIELDS (6) is a [Windows CE](https://en.wikipedia.org/wiki/Windows_CE) extension, valid in Windows CE .NET 4.0 and later,<sup>[\[25\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-AlphaBitFields-25)</sup> and is described [below](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks); Windows CE also departs from the desktop format with a non-standard 2 bpp format ([below](http://en.wikipedia.org/wiki/BMP_file_format#Pixel_formats)). BI\_CMYK (11), BI\_CMYKRLE8 (12) and BI\_CMYKRLE4 (13) appear only inside [Windows Metafiles](https://en.wikipedia.org/wiki/Windows_Metafile), holding uncompressed, RLE-8 and RLE-4 [CMYK](https://en.wikipedia.org/wiki/CMYK_color_model) images respectively.[\[6\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-v11-6)

BITMAPV4HEADER and later reuse BITMAPINFOHEADER's first 40 bytes unchanged, each member merely renamed with a bV4/bV5 prefix, and then append further fields.

| Windows BITMAPV4HEADER extension fields |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member <sup>[\[26\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV4HEADER-msdn-26)</sup> | Description | 
|---|---|---|---|
| 54 | 4 | bV4RedMask | Mask selecting the red bits of each pixel; used only when bV4Compression is BI\_BITFIELDS (see [Color masks](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks) below) | 
| 58 | 4 | bV4GreenMask | Mask selecting the green bits of each pixel | 
| 62 | 4 | bV4BlueMask | Mask selecting the blue bits of each pixel | 
| 66 | 4 | bV4AlphaMask | Mask selecting the alpha bits of each pixel | 
| 70 | 4 | bV4CSType | The color space of the DIB. The possible values are listed below | 
| 74 | 36 | bV4Endpoints | The [CIE XYZ](https://en.wikipedia.org/wiki/CIE_1931_color_space) coordinates of the color space's red, green and blue endpoints, used only when bV4CSType is LCS\_CALIBRATED\_RGB | 
| 110 | 4 | bV4GammaRed | [Gamma](https://en.wikipedia.org/wiki/Gamma_correction) response curve for red, in unsigned 16.16 fixed-point format; used only when bV4CSType is LCS\_CALIBRATED\_RGB | 
| 114 | 4 | bV4GammaGreen | Gamma response curve for green | 
| 118 | 4 | bV4GammaBlue | Gamma response curve for blue | 

BITMAPV5HEADER in turn keeps every BITMAPV4HEADER field unchanged, renamed with a bV5 prefix, and appends four more fields to support linked or embedded [ICC color profiles](https://en.wikipedia.org/wiki/ICC_profile):

| Windows BITMAPV5HEADER extension fields |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member <sup>[\[27\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV5HEADER-msdn-27)</sup> | Description | 
|---|---|---|---|
| 122 | 4 | bV5Intent | The [rendering intent](https://en.wikipedia.org/wiki/Color_management) to use for the bitmap. The possible values are listed below | 
| 126 | 4 | bV5ProfileData | Offset, in bytes from the start of this header, to an embedded or linked ICC profile | 
| 130 | 4 | bV5ProfileSize | Size, in bytes, of the embedded profile data | 
| 134 | 4 | bV5Reserved | Reserved; should be zero | 

### Color management

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=5)\]

bV4CSType and bV5CSType (offset 70) identify the color space of the DIB.[\[28\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-LogicalColorSpace-28)<sup>[\[29\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-LogicalColorSpaceV5-29)</sup> LCS\_CALIBRATED\_RGB (0) means the endpoints and gamma values are given in the endpoint and gamma fields of the BITMAPV4HEADER extension table above; LCS\_sRGB (`0x73524742`) selects [sRGB](https://en.wikipedia.org/wiki/SRGB), and LCS\_WINDOWS\_COLOR\_SPACE (`0x57696E20`) the Windows default color space, which on modern Windows is sRGB.<sup>[\[30\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-WCSStructures-30)</sup> These three logical color-space values are available in BITMAPV4HEADER and are also valid in BITMAPV5HEADER.

BITMAPV5HEADER accepts two further values for bV5CSType: PROFILE\_LINKED (`0x4C494E4B`) and PROFILE\_EMBEDDED (`0x4D424544`), specific to it since BITMAPV4HEADER lacks the profile-data fields they require. For all values other than LCS\_CALIBRATED\_RGB, the endpoint and gamma fields above are ignored.[\[27\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV5HEADER-msdn-27)

When bV5CSType is PROFILE\_LINKED or PROFILE\_EMBEDDED, bV5ProfileData gives the offset, in bytes from the beginning of the BITMAPV5HEADER structure, to the profile data; for a packed DIB, and similarly in the BMP file format, this data follows the pixel array.<sup>[\[27\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV5HEADER-msdn-27)</sup> For PROFILE\_EMBEDDED, the data found there is the [ICC profile](https://en.wikipedia.org/wiki/ICC_profile) itself; for PROFILE\_LINKED, it is instead the null-terminated path of an external profile file — which may be a fully qualified local or network path — composed of characters from the [Windows-1252](https://en.wikipedia.org/wiki/Windows-1252) code page, not Unicode. For an embedded profile, bV5ProfileSize gives the size of the profile data in bytes.[\[27\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV5HEADER-msdn-27)

bV5Intent (offset 122, BITMAPV5HEADER only) sets the [rendering intent](https://en.wikipedia.org/wiki/Color_management).[\[27\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV5HEADER-msdn-27)[\[31\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-GamutMappingIntent-31)<sup>[\[32\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-WCS-RenderingIntents-32)</sup> It can be LCS\_GM\_BUSINESS (1), the ICC *Saturation* intent, which maintains saturation and is used for business charts and other situations requiring undithered colors; LCS\_GM\_GRAPHICS (2), *Relative Colorimetric*, which maintains a colorimetric match and is used for graphic designs and named colors; LCS\_GM\_IMAGES (4), *Perceptual*, which maintains contrast and is used for photographs and natural images; or LCS\_GM\_ABS\_COLORIMETRIC (8), *Absolute Colorimetric*, which maintains the white point and matches colors to their nearest color in the destination gamut.

Several classic GDI bitmap functions use the color-space information in the header when performing color matching: CreateDIBitmap, CreateDIBSection, SetDIBits, SetDIBitsToDevice and StretchDIBits do so only when it is BITMAPV4HEADER or BITMAPV5HEADER; for any other header, the current device context's own color profile (or, failing that, sRGB) is used instead.[\[33\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-WCSGDIFunctions-33)

### Color masks

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=6)\]

Color masks specify exactly which bits, within a 16- or 32-bit pixel, belong to each color channel. These masks can be supplied in two ways: when the compression method is BI\_BITFIELDS, three DWORD color masks — for red, green and blue — follow the header;<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> alternatively, versions after BITMAPINFOHEADER include the masks as part of the header itself (see [above](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header) for how this developed across versions), with all four — red, green, blue and alpha — officially documented as header fields from BITMAPV4HEADER onward.<sup>[\[26\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV4HEADER-msdn-26)</sup> Of these, only the red, green and blue masks are tied to BI\_BITFIELDS — valid only under that compression method, whichever way they are supplied — while the alpha mask, available only as a header field, carries no such restriction and is described as always valid, regardless of compression method.[\[26\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV4HEADER-msdn-26)<sup>[\[34\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-BitmapV4Header-34)</sup> The following example illustrates the mechanism:

| A sample 16-bit color-mask layout, R5G6B5, from the most significant bit to the least |  |  |  | 
|---|---|---|---|
| Channel | Bit positions | Width (bits) | Mask | 
|---|---|---|---|
| Red | 15–11 | 5 | `0x0000F800` | 
| Green | 10–5 | 6 | `0x000007E0` | 
| Blue | 4–0 | 5 | `0x0000001F` | 

The bit fields defined by the color masks must be contiguous and non-overlapping, but their order is arbitrary; a common bit-significance ordering is A-R-G-B, from the most significant bit to the least significant.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)

| A sample 32-bit color-mask layout, A8R8G8B8, in the most common order, with the alpha mask supplied as a header field |  |  |  | 
|---|---|---|---|
| Channel | Bit positions | Width (bits) | Mask | 
|---|---|---|---|
| Alpha | 31–24 | 8 | `0xFF000000` | 
| Red | 23–16 | 8 | `0x00FF0000` | 
| Green | 15–8 | 8 | `0x0000FF00` | 
| Blue | 7–0 | 8 | `0x000000FF` | 

When no masks are supplied at all, a fixed default layout is assumed for the bit depth, shown below for every depth.

| The standard pixel formats in a DIB |  |  |  | 
|---|---|---|---|
| Bits per pixel | BITMAPCOREHEADER (no compression) <sup>[\[19\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPCOREHEADER-msdn-19)</sup> | BITMAPINFOHEADER and later <sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup><sup>d</sup> |  | 
|---|---|---|---|
|  |  | BI\_RGB | BI\_BITFIELDS | 
| 1 | 2 colors <sup>a</sup> | up to 2 colors <sup>b</sup> | *Not defined* | 
| 4 | 16 colors <sup>a</sup> | up to 16 colors <sup>b</sup> | *Not defined* | 
| 8 | 256 colors <sup>a</sup> | up to 256 colors <sup>b</sup> | *Not defined* | 
| 16 | *Not defined* | X1R5G5B5 | user-defined masks <sup>c</sup> | 
| 24 | R8G8B8 | R8G8B8 | *Not defined* | 
| 32 | *Not defined* | X8R8G8B8 | user-defined masks <sup>c</sup> | 

<sup>a</sup>Color table entries are 3-byte RGBTRIPLE values, and the table is always full-size, with no biClrUsed-style override.

<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup>

<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup>

<sup>b</sup> Color table entries are 4-byte RGBQUAD values; a smaller count may be given instead.[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)<sup>c</sup> Any contiguous, non-overlapping red, green and blue bit masks — for example R5G6B5 at 16 bpp.[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)

<sup>d</sup>Versions after BITMAPINFOHEADER can also declare a separate alpha mask as a header field (see

[above](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header)), valid independently of whether the compression method is BI\_RGB or BI\_BITFIELDS.

<sup>[\[26\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPV4HEADER-msdn-26)</sup>

<sup>[\[34\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-MSWMF-BitmapV4Header-34)</sup>

A less common extension, found on [Windows CE](https://en.wikipedia.org/wiki/Windows_CE), adds a fourth compression value, BI\_ALPHABITFIELDS, which appends a fourth mask, for alpha, directly after the three color masks — the trailing-mask counterpart, for the plain BITMAPINFOHEADER, of the alpha mask that versions after it instead carry as a header field, officially documented as such from BITMAPV4HEADER onward.[\[25\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-AlphaBitFields-25)

### Color table

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=7)\]

The color table, or palette, lists the colors used by the image. In an indexed-color bitmap each pixel is stored as a number of bits (1, 4 or 8) that form an index into this table; the entry it selects gives the color the pixel is displayed in.<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> The table thus tells the application which actual color each index value represents. When present, it follows the header and any trailing color masks (see [above](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks)).

For indexed-color images, the default number of entries is 2<sup>*n*</sup>, where *n* is the bit depth (the biBitCount member); a smaller count may be given instead in the biClrUsed member, and a value of zero means the table uses the full, default size for that bit depth.<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> The biClrImportant member can likewise record how many of those color indexes are actually required to display the bitmap; a value of zero means all of them are.<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> Unlike biClrUsed, biClrImportant is purely advisory for applications — GDI itself never reads it.[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)

In Windows bitmaps each entry occupies 4 bytes in the order blue, green, red, 0x00 — the X8R8G8B8 layout (a RGBQUAD), whose fourth byte is reserved rather than a true alpha channel.

The BITMAPCOREHEADER format handles the color table differently: it supports only the full-size table, with no biClrUsed-style override, and each entry is 3 bytes, in blue, green, red order (a RGBTRIPLE), rather than the 4-byte RGBQUAD used elsewhere.[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)

Because the palette is always stored explicitly in the file, the choice of colors is left to the encoder.<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> A monochrome (1 bpp) image carries a two-entry table that is most often black and white, although the two entries are ordinary palette colors and may be any pair. By convention, 16-color (4 bpp) images tend to use a fixed, standard palette — typically the 16-color [VGA/EGA palette](https://en.wikipedia.org/wiki/List_of_software_palettes), whose entries also correspond closely to the reserved static colors that Windows keeps in its system palette and does not allow to be changed.<sup>[\[35\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-StaticSysColors-35)</sup> 256-color (8 bpp) images, by contrast, are more often given a palette tailored to the individual image through [color quantization](https://en.wikipedia.org/wiki/Color_quantization).

One edge case falls outside this description: for DIBs held in memory rather than in a file, the color table may instead consist of 2-byte entries that are indexes into the currently realized palette,<sup>[\[36\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFO-36)</sup> rather than explicit color values.

At 16 bpp and higher the pixels carry their color directly, so a color table is normally absent, but it may be present as a palette for optimizing colors on palette-based devices — in which case biClrUsed specifies its size.<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> Even then, it is not an indexed palette, and none of its entries are read back as pixel indices.

### Pixel array

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=8)\]

The pixel array (also called the bitmap data) holds the actual image, one row (also called a scan line) at a time; its offset from the start of the file is given by the file header, after the DIB header and any color table or color masks.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> The size of a stored row, including padding, is commonly called its stride. For uncompressed bitmaps, the pixel array consists of such DWORD-aligned scan lines; RLE-compressed bitmaps instead hold a variable-length encoded stream (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Compression)).

#### Row order

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=9)\]

Rows are usually stored "bottom-up": the first row of the pixel data is the bottom of the image, and each row runs left to right.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> When the Image Height value is negative, an uncompressed bitmap is instead stored "top-down", with the first row at the top of the image;<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> top-down DIBs cannot be compressed, so their compression value must be BI\_RGB or BI\_BITFIELDS.<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> BITMAPCOREHEADER can never select top-down order this way, since its height field is unsigned (see [above](http://en.wikipedia.org/wiki/BMP_file_format#DIB_headers)).

#### Row padding

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=10)\]

The size of each row is rounded up to a multiple of 4 bytes (a 32-bit [DWORD](https://en.wikipedia.org/wiki/DWORD)) by padding; the padding bytes are not necessarily zero.[\[37\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-Image_Stride-37)<sup>[\[38\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-charlap2-38)</sup> The total number of bytes necessary to store one row of pixels can be calculated as:

*ImageWidth*is expressed in pixels. The equation above uses the

[floor and ceiling functions](https://en.wikipedia.org/wiki/Floor_and_ceiling_functions).

For images with height above 1, multiple padded rows are stored consecutively, forming the pixel array, whose total size can be calculated by accounting for the effect of rounding up the size of each row to a multiple of 4 bytes, as follows:

*ImageHeight*is expressed in pixels. The absolute value is necessary because

*ImageHeight*is expressed as a negative number for top-down images. This formula applies to uncompressed pixel arrays only; RLE-compressed bitmaps hold a variable-length encoded data stream instead (see

[below](http://en.wikipedia.org/wiki/BMP_file_format#Compression)).

When the pixel array is loaded into memory, each row must begin at a memory address that is a multiple of 4; this restriction applies only in memory — for file storage, only the size of each row must be a multiple of 4 bytes, while the offset of the pixel array itself can be arbitrary.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup> A 24 bpp bitmap with Width=1 would have 3 bytes of data per row (blue, green, red) and 1 byte of padding, while Width=2 would have 6 bytes of data and 2 bytes of padding, Width=3 would have 9 bytes of data and 3 bytes of padding, and Width=4 would have 12 bytes of data and no padding.

#### Pixel formats

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=11)\]

The BITMAPINFOHEADER (and later) supports 1, 4, 8, 16, 24 and 32 bpp;<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup> the older BITMAPCOREHEADER is limited to 1, 4, 8 or 24 bpp, its bcBitCount field excluding 16 and 32.<sup>[\[19\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPCOREHEADER-msdn-19)</sup> Within a row, pixels are packed as follows:

- At **1 bpp**, each bit is one pixel, the left-most pixel in the most significant bit of the first byte; each bit indexes a two-entry [color table](http://en.wikipedia.org/wiki/BMP_file_format#Color_table).<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup>
- At **4 bpp**, each byte holds two pixels, the left-most in the more significant [nibble](https://en.wikipedia.org/wiki/Nibble); each nibble indexes a [color table](http://en.wikipedia.org/wiki/BMP_file_format#Color_table) of up to 16 colors.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup>
- At **8 bpp**, each byte is one pixel, indexing a [color table](http://en.wikipedia.org/wiki/BMP_file_format#Color_table) of up to 256 colors.<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup>
- At **16 bpp**, each pixel is a 2-byte WORD; by default its bits form the X1R5G5B5 layout (the top bit unused), or one given by [color masks](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks) (commonly R5G6B5).<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup>
- At **24 bpp**, each pixel is 3 bytes in blue, green, red order (R8G8B8).<sup>[\[16\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-DIBhelp-16)</sup><sup>[\[38\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-charlap2-38)</sup>
- At **32 bpp**, each pixel is a 4-byte DWORD; by default its bits form the X8R8G8B8 layout (the high byte unused), or one given by [color masks](http://en.wikipedia.org/wiki/BMP_file_format#Color_masks) (commonly A8R8G8B8).<sup>[\[20\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPINFOHEADER-msdn-20)</sup><sup>[\[39\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-GdiplusPixelFormats-39)</sup>

The standard BI\_RGB layout does not assign a color channel to the fourth byte of a 32-bit pixel. Windows' [GDI](https://en.wikipedia.org/wiki/Graphics_Device_Interface) can nonetheless treat it as a per-pixel alpha value: its AlphaBlend function supports per-pixel alpha only for 32-bit BI\_RGB data, always taking the alpha from a fixed high byte (the bytes being blue, green, red, alpha in memory) — no color mask is involved, and this holds regardless of which DIB header describes the bitmap, so even a BITMAPV4HEADER's or BITMAPV5HEADER's own bV4AlphaMask field is not consulted.<sup>[\[14\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-AlphaBlending-14)</sup> AlphaBlend expects the alpha to be [premultiplied](https://en.wikipedia.org/wiki/Alpha_compositing) and has been available since [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000).<sup>[\[15\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BlendFunction-15)</sup> Applications that parse the header themselves, by contrast, such as GIMP and [Google Chrome](https://en.wikipedia.org/wiki/Google_Chrome), do honor a declared bV4AlphaMask when reading a file.[\[40\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-gimp-bmp-alpha-40)[\[41\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-chrome-bmp-alpha-41)

A few pixel formats fall outside this standard set. At **2 bpp**, found only on [Windows CE](https://en.wikipedia.org/wiki/Windows_CE), each byte holds four pixels, the left-most in the two most significant bits, each indexing a color table of up to 4 colors.<sup>[\[42\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-PSformats-42)</sup> At **64 bpp**, a [GDI+](https://en.wikipedia.org/wiki/Graphics_Device_Interface)-specific extension to the header's bit-depth field (undocumented in the core BITMAPINFOHEADER spec),<sup>[\[43\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-43)</sup> each of the alpha, red, green and blue channels occupies 16 bits.[\[39\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-GdiplusPixelFormats-39)

#### Compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=12)\]

Indexed images at 4 or 8 bpp may be compressed with a run-length encoding (RLE) scheme, BI\_RLE4 or BI\_RLE8 respectively (see the [compression values](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header) above); ordinary pixel arrays at 1, 16, 24 or 32 bpp are otherwise always stored uncompressed, and any depth may be stored uncompressed if desired.<sup>[\[2\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmp-2)</sup> BI\_JPEG and BI\_PNG are a separate case, reserved for specific GDI printer operations rather than ordinary pixel storage (see the [compression values](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header) above).<sup>[\[24\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-onlyprint-24)</sup> A run is normally encoded, in *encoded mode*, as a count byte followed by a single byte that either gives the color index to repeat (BI\_RLE8) or packs two alternating color indices into its high and low [nibbles](https://en.wikipedia.org/wiki/Nibble) (BI\_RLE4); a count of zero instead introduces one of three escapes: end of line, end of bitmap, or a delta that skips to a new position without drawing. In *absolute mode* (also flagged by a zero count byte), the following byte instead gives the number, 3–255, of literal pixels that follow — one color-index byte per pixel for BI\_RLE8, or two nibble-packed pixels per byte for BI\_RLE4 — with the run zero-padded to end on a 16-bit word boundary.[\[44\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmpcompression-44)[\[38\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-charlap2-38)

### Example

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=13)\]

The following is an example of a 2×2-pixel, 24 bpp (R8G8B8) bitmap using the Windows BITMAPINFOHEADER DIB header.

| Offset (bytes) | Size (bytes) | Hex value | Value | Description | 
|---|---|---|---|---|
| [File header](http://en.wikipedia.org/wiki/BMP_file_format#File_header) |  |  |  |  | 
| 0 | 2 | 42 4D | "BM" | ID field ( `42 4D`) | 
| 2 | 4 | 46 00 00 00 | 70 bytes (54+16) | Size of the BMP file (54 bytes header + 16 bytes data) | 
| 6 | 2 | 00 00 | 0 | bfReserved1 — reserved; must be zero | 
| 8 | 2 | 00 00 | 0 | bfReserved2 — reserved; must be zero | 
| 10 | 4 | 36 00 00 00 | 54 bytes (14+40) | Offset where the pixel array (bitmap data) can be found | 
| [DIB header](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header) |  |  |  |  | 
| 14 | 4 | 28 00 00 00 | 40 bytes | Number of bytes in the DIB header (from this point) | 
| 18 | 4 | 02 00 00 00 | 2 pixels (left to right order) | Width of the bitmap in pixels | 
| 22 | 4 | 02 00 00 00 | 2 pixels (bottom to top order) | Height of the bitmap in pixels. Positive for bottom to top pixel order. | 
| 26 | 2 | 01 00 | 1 plane | Number of color planes being used | 
| 28 | 2 | 18 00 | 24 bits | Number of bits per pixel | 
| 30 | 4 | 00 00 00 00 | 0 | BI\_RGB, no pixel array compression used | 
| 34 | 4 | 10 00 00 00 | 16 bytes | Size of the raw bitmap data (including padding) | 
| 38 | 4 | 13 0B 00 00 | 2835 pixels/metre horizontal | Print resolution of the image, [72 DPI](https://en.wikipedia.org/wiki/Dots_per_inch) × 39.3701 inches per metre yields 2834.6472 | 
| 42 | 4 | 13 0B 00 00 | 2835 pixels/metre vertical |  | 
| 46 | 4 | 00 00 00 00 | 0 colors | Number of colors in the palette | 
| 50 | 4 | 00 00 00 00 | 0 important colors | 0 means all colors are important | 
| [Pixel array](http://en.wikipedia.org/wiki/BMP_file_format#Pixel_array) |  |  |  |  | 
| 54 | 3 | 00 00 FF | 0 0 255 | Red, Pixel (x=0, y=1) | 
| 57 | 3 | FF FF FF | 255 255 255 | White, Pixel (x=1, y=1) | 
| 60 | 2 | 00 00 | 0 0 | Padding for 4 byte alignment (could be a value other than zero) | 
| 62 | 3 | FF 00 00 | 255 0 0 | Blue, Pixel (x=0, y=0) | 
| 65 | 3 | 00 FF 00 | 0 255 0 | Green, Pixel (x=1, y=0) | 
| 68 | 2 | 00 00 | 0 0 | Padding for 4 byte alignment (could be a value other than zero) | 

This example illustrates several properties of the BMP format at once. The pixel array begins at offset 54, immediately after the 14-byte file header and 40-byte DIB header. Because the image is 24 bpp and two pixels wide, each row contains 6 bytes of pixel data and 2 bytes of padding. The positive height means that the first stored row is the bottom row of the image.

## OS/2 bitmap format

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=14)\]

The headers and behavior described in this section are OS/2-specific — rarely produced by current software, but still occasionally encountered when reading older bitmap files.

IBM's documentation, and the Microsoft-published OS/2 Programmer's Reference, name the OS/2 1.x and 2.x DIB headers BITMAPINFOHEADER and BITMAPINFOHEADER2 respectively — the names this section uses below.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[12\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ref11-12)

Structurally, an OS/2 bitmap file is a chain of structures, each nested as a literal member of the structure enclosing it, down to the pixel array at the bottom. When the file uses the bitmap-array container format (see [below](http://en.wikipedia.org/wiki/BMP_file_format#Bitmap_arrays)), a bitmap-array header sits at the very top of this chain — itself never nested inside anything else — wrapping an ordinary file header, which in turn wraps a DIB header, itself immediately followed by a color table when one is present.<sup>[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)</sup> Because of this nesting, each structure's own recorded size is cumulative: a BITMAPFILEHEADER is 26 bytes (14 plus its nested 12-byte BITMAPINFOHEADER), a BITMAPFILEHEADER2 up to 78 (14 plus a BITMAPINFOHEADER2 of up to 64 bytes, less if truncated; see [below](http://en.wikipedia.org/wiki/BMP_file_format#DIB_headers)), a BITMAPARRAYFILEHEADER 40 (14 plus the 26-byte BITMAPFILEHEADER), and a BITMAPARRAYFILEHEADER2 up to 92 (14 plus a BITMAPFILEHEADER2 of up to 78 bytes).[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)<sup>[\[45\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-charlap1-45)</sup> In practice, though, this recorded size (cbSize) is often simply written as 0;<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> parsers should instead rely on the nested header's own size field to determine its variant — just as usType ([below](http://en.wikipedia.org/wiki/BMP_file_format#File_headers)) determines the resource type — and on offNext rather than cbSize to walk a bitmap array.[\[45\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-charlap1-45)

### File headers

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=15)\]

This file header is analogous to the Windows BITMAPFILEHEADER ([above](http://en.wikipedia.org/wiki/BMP_file_format#File_header)), but with two differences: Windows' two reserved 16-bit fields instead hold the X and Y coordinates of a hotspot, used only when the file is an icon or pointer; and the size field records the size of the header structure itself, rather than the size of the whole file.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[46\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ref11v3-46)

Its type field (usType in IBM's BITMAPFILEHEADER/BITMAPFILEHEADER2, bfType in Windows) also records which kind of resource the file holds:

| OS/2 usType signatures \[13\] \[3\] |  |  |  | 
|---|---|---|---|
| Signature | Value (hex) | Constant | Resource type | 
|---|---|---|---|
| `BM` | `0x4D42` | BFT\_BMAP | Bitmap | 
| `BA` | `0x4142` | BFT\_BITMAPARRAY | Bitmap array | 
| `IC` | `0x4349` | BFT\_ICON | Icon | 
| `CI` | `0x4943` | BFT\_COLORICON | Color icon | 
| `PT` | `0x5450` | BFT\_POINTER | Pointer (mouse cursor) | 
| `CP` | `0x5043` | BFT\_COLORPOINTER | Color pointer | 

| OS/2 BITMAPFILEHEADER/BITMAPFILEHEADER2 \[13\] \[46\] \[12\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member | Description | 
|---|---|---|---|
| 0 | 2 | usType | The resource-type signature (see the table above) | 
| 2 | 4 | cbSize | The size of this file header structure in bytes — nominally cumulative with its nested DIB header, but in practice often simply written as 0 (see above); Windows' bfSize instead gives the size of the entire file | 
| 6 | 2 | xHotspot | For an icon or pointer, the X coordinate of its hotspot; ignored for plain bitmaps (occupies the position of Windows' unused bfReserved1) | 
| 8 | 2 | yHotspot | The corresponding Y coordinate of the hotspot (Windows' bfReserved2) | 
| 10 | 4 | offBits | The offset, in bytes, from the start of this structure to the pixel data (Windows' bfOffBits) | 
| 14 | variable | bmp / bmp2 | The nested information header: BITMAPINFOHEADER inside a BITMAPFILEHEADER, BITMAPINFOHEADER2 inside a BITMAPFILEHEADER2 (see [below](http://en.wikipedia.org/wiki/BMP_file_format#DIB_headers)) | 

### Bitmap arrays

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=16)\]

A separate container format, with no Windows counterpart, bundles several device-dependent or device-independent renderings of the same bitmap, icon or pointer — for different display resolutions or color depths — together in one file as a *bitmap array*. Each rendering gets its own complete chain, headed by a BITMAPARRAYFILEHEADER (OS/2 1.x) or BITMAPARRAYFILEHEADER2 (OS/2 2.x), signature `BA`, wrapping an ordinary file header for that rendering. These per-rendering chains sit side by side in the file rather than nested inside one another: their array headers form a singly linked list, each one pointing, via an absolute file offset rather than one relative to itself, to the next (zero ending the chain); each also carries the pixel dimensions of the display device it targets (for example, 640×480 for [VGA](https://en.wikipedia.org/wiki/Video_Graphics_Array)), and the device-independent rendering is required to come first.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)

| OS/2 BITMAPARRAYFILEHEADER/BITMAPARRAYFILEHEADER2 \[13\] \[3\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member | Description | 
|---|---|---|---|
| 0 | 2 | usType | BFT\_BITMAPARRAY ( `BA`) | 
| 2 | 4 | cbSize | The size of this array-header structure in bytes — nominally cumulative with its nested file header (see above) | 
| 6 | 4 | offNext | The absolute file offset of the next array header — not an offset relative to this one — or zero if this is the last one | 
| 10 | 2 | cxDisplay | The width, in pixels, of the display device this rendering targets (for example, 640 for VGA) | 
| 12 | 2 | cyDisplay | The corresponding height of the target display device (for example, 480 for VGA) | 
| 14 | variable | bfh / bfh2 | The file header for this rendering (BITMAPFILEHEADER or BITMAPFILEHEADER2) | 

IBM shipped its own system icons this way: a single array could bundle a 32×32 4 bpp rendering for VGA together with a 40×40 4 bpp rendering for [8514/A](https://en.wikipedia.org/wiki/8514/A) and [XGA](https://en.wikipedia.org/wiki/Extended_Graphics_Array) displays, alongside smaller 1 bpp 32×32, 20×20 and 16×16 mini-icon renderings.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)

### Icons and pointers

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=17)\]

Icons and pointers (mouse cursors) are stored as bitmaps using the same family of file headers, with the hotspot recorded in the file header. The AND and XOR masks always occupy a single 1-bit-per-pixel bitmap twice the declared height (BFT\_ICON/BFT\_POINTER), XOR first and AND second — the same arrangement used by monochrome Windows icons and cursors. A color icon or pointer (BFT\_COLORICON/BFT\_COLORPOINTER) adds a separate color layer after this one, giving two consecutive file headers: the AND/XOR bitmap first, the color layer second. For the mechanics of combining these masks, see [ICO/CUR](<https://en.wikipedia.org/wiki/ICO_(file_format)>).[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[47\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-petzoldos2-47)

### DIB headers

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=18)\]

The [OS/2 1.1](https://en.wikipedia.org/wiki/OS/2_1.1) header (BITMAPINFOHEADER) is byte-for-byte identical to the Windows BITMAPCOREHEADER (detailed [above](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header)), merely using IBM's own field names — cbFix, cx, cy, cPlanes and cBitCount, corresponding to Windows' bcSize, bcWidth, bcHeight, bcPlanes and bcBitCount respectively.[\[19\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-BITMAPCOREHEADER-msdn-19)

The OS/2 2.x BITMAPINFOHEADER2 corresponds field-for-field to the [Windows 3.0](https://en.wikipedia.org/wiki/Windows_3.0) BITMAPINFOHEADER ([above](http://en.wikipedia.org/wiki/BMP_file_format#DIB_header)), then adds 24 further bytes:[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)[\[48\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-panov95-48)

| OS/2 BITMAPINFOHEADER2, additional fields \[3\] |  |  |  | 
|---|---|---|---|
| Offset (bytes) | Size (bytes) | Member <sup>[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)</sup> | Description <sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> | 
|---|---|---|---|
| 54 | 2 | usUnits | An enumerated value specifying the units for the horizontal and vertical resolutions (offsets 38 and 42). The default value, BRU\_METRIC (0), means pixels per metre | 
| 56 | 2 | usReserved | Padding. Ignored and should be zero | 
| 58 | 2 | usRecording | An enumerated value indicating the direction in which the bits fill the bitmap. The default value, BRA\_BOTTOMUP (0), means the origin is the lower-left corner.  Bits fill from left-to-right, then bottom-to-top. Note that Windows bitmaps (which don't include this field) can also specify an upper-left origin (bits fill from left-to-right, then top-to-bottom) by using a negative value for the image height | 
| 60 | 2 | usRendering | An enumerated value indicating a halftoning algorithm that should be used when rendering the image. | 
| 62 | 4 | cSize1 | Halftoning parameter 1 (see below) | 
| 66 | 4 | cSize2 | Halftoning parameter 2 (see below) | 
| 70 | 4 | ulColorEncoding | An enumerated value indicating the color encoding for each entry in the color table. The default value, BCE\_RGB (0), specifies RGB triples | 
| 74 | 4 | ulIdentifier | An application-defined identifier. Not used for image rendering | 

The structure can be truncated after cBitCount or any subsequent field, with the omitted fields taking their default (generally zero) values[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)<sup>[\[49\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-tabi-49)</sup> — a truncated 16-byte form of the BITMAPINFOHEADER2 is encountered<sup>[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)</sup> in, for example, the file [pal8os2v2-16.bmp](http://entropymine.com/jason/bmpsuite/bmpsuite/q/pal8os2v2-16.bmp)<sup>[\[50\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-pal8os2v2-16.bmp-50)</sup> of the BMP Suite.[\[51\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-bmpsuite-51)

### Compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=19)\]

OS/2 2.x stores the compression scheme in the same field as Windows (ulCompression), but assigns some of the same values to different, OS/2-specific schemes: besides RLE for 4- and 8-bpp images (shared with Windows), it defines BCA\_HUFFMAN1D (3), a modified Huffman encoding for bi-level (1 bpp) images, and BCA\_RLE24 (4), a run-length encoding for 24 bpp images.[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)[\[3\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2bmp-3)

### Halftoning

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=20)\]

Rather than affecting how the pixel data itself is stored, usRendering (offset 60) records which halftoning algorithm should be used when rendering the image.<sup>[\[13\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-os2ibm92-13)</sup> Its default and most common value, BRH\_NOTHALFTONED (0), disables halftoning. BRH\_ERRORDIFFUSION (1) selects [error diffusion](https://en.wikipedia.org/wiki/Error_diffusion), whose damping is set by halftoning parameter 1 (cSize1, offset 62) as a percentage — 100 indicating no damping, 0 indicating that errors are not diffused. BRH\_PANDA (2) selects PANDA, the Processing Algorithm for Non-coded Document Acquisition,<sup>[\[52\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-PANDApaper-52)</sup> and BRH\_SUPERCIRCLE (3) selects the Super Circle algorithm;<sup>[\[53\]](http://en.wikipedia.org/wiki/BMP_file_format#cite_note-53)</sup> for both, halftoning parameters 1 and 2 (cSize1/cSize2, offsets 62 and 66, respectively) give the X and Y dimensions, in pixels, of the halftoning pattern used.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=21)\]

1. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-1) ["IANA Considerations"](https://www.rfc-editor.org/rfc/rfc7903#section-5). [*Windows Image Media Types*](https://www.rfc-editor.org/rfc/rfc7903). [IETF](https://en.wikipedia.org/wiki/Internet_Engineering_Task_Force). sec. 5. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.17487/RFC7903](https://doi.org/10.17487%2FRFC7903). [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [7903](https://www.rfc-editor.org/rfc/rfc7903).
2. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-6) [8](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-7) [9](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-8) [10](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-9) [11](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-10) [12](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-11) [13](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-12) [14](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-13) [15](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-14) [16](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-15) [17](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-16) [18](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-17) [19](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-18) [20](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmp_2-19) James D. Murray; William vanRyper (April 1996). "Microsoft Windows Bitmap". [*Encyclopedia of Graphics File Formats*](https://archive.org/details/mac_Graphics_File_Formats_Second_Edition_1996/page/) (Second ed.). [O'Reilly](https://en.wikipedia.org/wiki/O'Reilly_Media). [p. 572](https://archive.org/details/mac_Graphics_File_Formats_Second_Edition_1996/page/). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-56592-161-5](https://en.wikipedia.org/wiki/Special:BookSources/1-56592-161-5). Retrieved 2014-03-07.
3. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-6) [8](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-7) [9](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-8) [10](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-9) [11](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-10) [12](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-11) [13](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-12) [14](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-13) [15](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-14) [16](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-15) [17](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-16) [18](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-17) [19](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2bmp_3-18) James D. Murray; William vanRyper (April 1996). "OS/2 Bitmap". [*Encyclopedia of Graphics File Formats*](https://archive.org/details/mac_Graphics_File_Formats_Second_Edition_1996/page/) (Second ed.). [O'Reilly](https://en.wikipedia.org/wiki/O'Reilly_Media). [p. 630](https://archive.org/details/mac_Graphics_File_Formats_Second_Edition_1996/page/). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-56592-161-5](https://en.wikipedia.org/wiki/Special:BookSources/1-56592-161-5). Retrieved 2014-03-07.
4. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-LoC_4-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-LoC_4-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-LoC_4-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-LoC_4-3) ["Bitmap Image File (BMP), Version 5"](http://www.digitalpreservation.gov/formats/fdd/fdd000189.shtml). *Digital Preservation*. [Library of Congress](https://en.wikipedia.org/wiki/Library_of_Congress). 2014-01-08. Retrieved 2014-03-11.
5. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-5) Julian Smart; Stefan Csomor & Kevin Hock (2006). [*Cross-Platform GUI Programming with Wxwidgets*](https://books.google.com/books?id=CyMsvtgnq0QC&q=bitmap+pixmap+gui&pg=PA265). Prentice Hall. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-13-147381-6](https://en.wikipedia.org/wiki/Special:BookSources/0-13-147381-6).
6. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-v11_6-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-v11_6-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-v11_6-2) ["\[MS-WMF\]: Windows Metafile Format"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/4813e7fd-52d0-4f42-965f-228c8b7488d2). *Open Specifications*. Microsoft. Retrieved 2026-09-13.
7. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win30ref_7-6) Microsoft Corporation (1990). [*Microsoft Windows Programmer's Reference*](https://archive.org/details/bitsavers_microsoftwgrammersReference1990_37374895). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). "Device-Independent Bitmap Functions"; the `BITMAPINFOHEADER`, `BITMAPFILEHEADER`, and `BITMAPCOREHEADER` structures. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-55615-309-0](https://en.wikipedia.org/wiki/Special:BookSources/1-55615-309-0). Retrieved 2026-09-13.
8. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-petzold_8-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-petzold_8-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-petzold_8-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-petzold_8-3) [Petzold, Charles](https://en.wikipedia.org/wiki/Charles_Petzold) (1990). "Bits, Bits, and Metafiles". [*Programming Windows*](https://archive.org/details/bitsavers_microsoftwgrammingWindows2ed1990_91704114) (2nd ed.). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). Retrieved 2026-09-13.
9. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-win20ref_9-0) Microsoft Corporation (1987). [*Microsoft Windows Software Development Kit: Programmer's Reference*](https://archive.org/details/part-no-00475-document-no-050051053-200-102-1087-microsoft-windows-2.0-sdk-progr) (Version 2.0 ed.). Microsoft Corporation. `BITMAP` data structure; `CreateBitmap` and `CreateCompatibleBitmap` functions. Document No. 050051053-200-102-1087. Retrieved 2026-09-13.
10. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bytedibs_10-0) Heller, Martin (December 1990). ["I've Got DIBs"](https://archive.org/details/byte-magazine-1990-12). Beyond DOS: Windows and OS/2. *[BYTE](<https://en.wikipedia.org/wiki/BYTE_(magazine)>)*. pp. 101–104. Retrieved 2026-09-18.
11. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-oldnewthing_11-0) Chen, Raymond (2021-05-25). ["Why are device-independent bitmaps upside-down?"](https://devblogs.microsoft.com/oldnewthing/20210525-00/?p=105250). *The Old New Thing*. Microsoft. Retrieved 2026-09-19.
12. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11_12-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11_12-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11_12-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11_12-3) Microsoft Corporation (1989). [*Microsoft Operating System/2 Programmer's Reference*](https://bitsavers.org/pdf/ibm/pc/os2/OS2_1.x/Microsoft_-_OS2_Programmers_Reference_Volume_2_Version_1.1_1989.pdf) (PDF). Vol. 2 (Version 1.1 ed.). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). `BITMAPINFO` and `BITMAPINFOHEADER` data types. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-55615-221-3](https://en.wikipedia.org/wiki/Special:BookSources/1-55615-221-3). Retrieved 2026-09-13.
13. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-6) [8](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-7) [9](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-8) [10](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-9) [11](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-10) [12](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-11) [13](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-12) [14](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-13) [15](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-14) [16](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-15) [17](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-16) [18](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-17) [19](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ibm92_13-18) IBM Corporation (March 1992). [*OS/2 2.0 Presentation Manager Programming Reference, Volume 3*](https://archive.org/details/os2-2.0-pmref-vol3-1992) (First ed.). [IBM](https://en.wikipedia.org/wiki/IBM). Appendix A ("Data Types") and Appendix D ("Standard Bit-Map Formats"). Order No. S10G-6272-00. Retrieved 2026-09-13.
14. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-AlphaBlending_14-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-AlphaBlending_14-1) ["Alpha Blending (Windows GDI)"](https://learn.microsoft.com/windows/win32/gdi/alpha-blending). *Win32 apps*. Microsoft. "Alpha values per pixel are only supported for 32-bpp BI\_RGB". Retrieved 2026-09-14.
15. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BlendFunction_15-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BlendFunction_15-1) ["BLENDFUNCTION (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-blendfunction). *Win32 apps*. Microsoft. the `AC_SRC_ALPHA` value of the `AlphaFormat` member, and Remarks. Retrieved 2026-09-14.
16. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-6) [8](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-7) [9](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-8) [10](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-9) [11](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-10) [12](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-11) [13](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-12) [14](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-13) [15](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-14) [16](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-15) [17](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBhelp_16-16) ["DIBs and Their Use"](<https://learn.microsoft.com/previous-versions/ms969901(v=msdn.10)>). Microsoft. Retrieved 2026-09-13.
17. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-DIBHeaderTypes_17-0) ["Bitmap Header Types"](https://learn.microsoft.com/windows/win32/gdi/bitmap-header-types). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
18. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPFILEHEADER-msdn_18-0) ["BITMAPFILEHEADER (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-bitmapfileheader). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
19. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPCOREHEADER-msdn_19-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPCOREHEADER-msdn_19-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPCOREHEADER-msdn_19-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPCOREHEADER-msdn_19-3) ["BITMAPCOREHEADER (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-bitmapcoreheader). *Win32 apps*. Microsoft. Retrieved 2026-09-14.
20. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-4) [6](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-5) [7](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-6) [8](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-7) [9](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-8) [10](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFOHEADER-msdn_20-9) ["BITMAPINFOHEADER structure"](<https://learn.microsoft.com/previous-versions/dd183376(v=vs.85)>). Microsoft. `biClrUsed`, `biClrImportant` and `biBitCount` members. Retrieved 2026-09-13.
21. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-BitmapInfoHeader_21-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-BitmapInfoHeader_21-1) ["\[MS-WMF\]: BitmapInfoHeader Object"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/567172fa-b8a2-4d79-86a2-5e21d6659ef3). *Open Specifications*. Microsoft. Retrieved 2026-09-15.
22. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-chriscox_22-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-chriscox_22-1) Cox, Chris (2010-11-15). ["Invalid BMP Format with Alpha channel"](https://forums.adobe.com/message/3272950#3272950). *[Photoshop Windows](https://en.wikipedia.org/wiki/Adobe_Photoshop) forum*. [Adobe](https://en.wikipedia.org/wiki/Adobe_Systems). [Archived](https://web.archive.org/web/20150127132443/https://forums.adobe.com/message/3272950) from the original on 2015-01-27. Retrieved 2016-05-22.
23. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-gimpbmp_23-0) ["Export as BMP"](https://docs.gimp.org/3.2/en/file-bmp-export.html). *GIMP User Manual*. The GIMP Documentation Team. Retrieved 2026-09-16.
24. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-onlyprint_24-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-onlyprint_24-1) ["JPEG and PNG Extensions for Specific Bitmap Functions and Structures"](https://learn.microsoft.com/windows/win32/gdi/jpeg-and-png-extensions-for-specific-bitmap-functions-and-structures). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
25. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-AlphaBitFields_25-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-AlphaBitFields_25-1) ["BITMAPINFOHEADER (Windows CE 5.0)"](<https://learn.microsoft.com/previous-versions/windows/embedded/aa452885(v=msdn.10)>). Microsoft. `BI_ALPHABITFIELDS` in the `biCompression` member. Retrieved 2026-09-13.
26. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV4HEADER-msdn_26-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV4HEADER-msdn_26-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV4HEADER-msdn_26-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV4HEADER-msdn_26-3) ["BITMAPV4HEADER (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-bitmapv4header). *Win32 apps*. Microsoft. `bV4RedMask`, `bV4GreenMask`, `bV4BlueMask` and `bV4AlphaMask` members. Retrieved 2026-09-14.
27. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV5HEADER-msdn_27-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV5HEADER-msdn_27-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV5HEADER-msdn_27-2) [4](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV5HEADER-msdn_27-3) [5](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPV5HEADER-msdn_27-4) ["BITMAPV5HEADER (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-bitmapv5header). *Win32 apps*. Microsoft. Retrieved 2026-09-14.
28. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-LogicalColorSpace_28-0) ["\[MS-WMF\]: LogicalColorSpace Enumeration"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/eb4bbd50-b3ce-4917-895c-be31f214797f). *Open Specifications*. Microsoft. Retrieved 2026-09-15.
29. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-LogicalColorSpaceV5_29-0) ["\[MS-WMF\]: LogicalColorSpaceV5 Enumeration"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/3c289fe1-c42e-42f6-b125-4b5fc49a2b20). *Open Specifications*. Microsoft. Retrieved 2026-09-15.
30. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-WCSStructures_30-0) ["Using Structures in WCS 1.0"](https://learn.microsoft.com/windows/win32/wcs/using-structures-in-wcs-1-0). *Win32 apps*. Microsoft. table "Differences Between V4 and V5 Headers". Retrieved 2026-09-14.
31. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-GamutMappingIntent_31-0) ["\[MS-WMF\]: GamutMappingIntent Enumeration"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/9fec0834-607d-427d-abd5-ab240fb0db38). *Open Specifications*. Microsoft. Retrieved 2026-09-15.
32. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-WCS-RenderingIntents_32-0) ["Rendering Intents"](https://learn.microsoft.com/windows/win32/wcs/rendering-intents). *Win32 apps*. Microsoft. Retrieved 2026-09-16.
33. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-WCSGDIFunctions_33-0) ["Using GDI Functions With WCS"](https://learn.microsoft.com/windows/win32/wcs/using-gdi-functions-with-wcs). *Win32 apps*. Microsoft. table "Bitmap Functions with WCS". Retrieved 2026-09-14.
34. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-BitmapV4Header_34-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-MSWMF-BitmapV4Header_34-1) ["\[MS-WMF\]: BitmapV4Header Object"](https://learn.microsoft.com/openspecs/windows_protocols/ms-wmf/071b0c0d-c2df-4f1c-9828-d03c26002c61). *Open Specifications*. Microsoft. `RedMask`, `GreenMask` and `BlueMask` ("MUST be ignored" unless `BI_BITFIELDS`) vs. `AlphaMask` (no such restriction). Retrieved 2026-09-15.
35. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-StaticSysColors_35-0) ["RGBA Mode and Windows Palette Management"](https://learn.microsoft.com/windows/win32/opengl/rgba-mode-and-windows-palette-management). *Win32 apps*. Microsoft. the `defaultpal` array; "the standard 20 colors in the system palette cannot be changed". Retrieved 2026-09-14.
36. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-BITMAPINFO_36-0) ["BITMAPINFO (wingdi.h)"](https://learn.microsoft.com/windows/win32/api/wingdi/ns-wingdi-bitmapinfo). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
37. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-Image_Stride_37-0) ["Image Stride"](https://learn.microsoft.com/windows/win32/medfound/image-stride). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
38. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-charlap2_38-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-charlap2_38-1) [3](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-charlap2_38-2) Charlap, David (April 1995). ["The BMP File Format, Part 2"](https://jacobfilipp.com/DrDobbs/articles/DDJ/1995/9504/9504c/9504c.htm). *[Dr. Dobb's Journal](https://en.wikipedia.org/wiki/Dr._Dobb's_Journal)*. the sections on row padding, 24-bit pixel encoding, and run-length encoding. Retrieved 2026-09-15.
39. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-GdiplusPixelFormats_39-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-GdiplusPixelFormats_39-1) ["Image Pixel Format Constants (Gdipluspixelformats.h)"](https://learn.microsoft.com/windows/win32/gdiplus/-gdiplus-constant-image-pixel-format-constants). *Win32 apps*. Microsoft. `PixelFormat32bppARGB` and `PixelFormat64bppARGB` members, and Remarks. Retrieved 2026-09-15.
40. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-gimp-bmp-alpha_40-0) ["bmp-load.c"](https://gitlab.gnome.org/GNOME/gimp/-/raw/GIMP_2_10_34/plug-ins/file-bmp/bmp-load.c). *GIMP source code*. [GIMP](https://en.wikipedia.org/wiki/GIMP). function `ReadImage`: reads the alpha mask into `masks[3]` and, if it is nonzero, sets `image_type = GIMP_RGBA_IMAGE`. Retrieved 2026-09-14.
41. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-chrome-bmp-alpha_41-0) ["bmp\_image\_reader.cc"](https://chromium.googlesource.com/chromium/src/+/refs/tags/128.0.6613.84/third_party/blink/renderer/platform/image-decoders/bmp/bmp_image_reader.cc). *Chromium source code*. [Chromium](https://en.wikipedia.org/wiki/Google_Chrome). function `ProcessBitmasks`: "BITMAPV3HEADER+ have an alpha bitmask in the info header... so we respect it at all times". Retrieved 2026-09-14.
42. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-PSformats_42-0) ["BITMAPINFOHEADER Structure (Windows CE)"](<https://learn.microsoft.com/previous-versions/ms959648(v=msdn.10)>). Microsoft. Retrieved 2026-09-13.
43. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-43) ["Types of Bitmaps"](https://learn.microsoft.com/windows/win32/gdiplus/-gdiplus-types-of-bitmaps-about). *Win32 apps*. Microsoft. Retrieved 2026-09-13.
44. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmpcompression_44-0) ["Bitmap Compression"](https://learn.microsoft.com/windows/win32/gdi/bitmap-compression). *Win32 apps*. Microsoft. Retrieved 2026-09-14.
45. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-charlap1_45-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-charlap1_45-1) Charlap, David (March 1995). ["The BMP File Format, Part 1"](https://jacobfilipp.com/DrDobbs/articles/DDJ/1995/9503/9503e/9503e.htm). *[Dr. Dobb's Journal](https://en.wikipedia.org/wiki/Dr._Dobb's_Journal)*. the `size` field of `BITMAPFILEHEADER` "is a count of bytes used for the BITMAPFILEHEADER combined with the subsequent BITMAPHEADER". Retrieved 2026-09-15.
46. [1](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11v3_46-0) [2](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-os2ref11v3_46-1) Microsoft Corporation (1989). [*Microsoft Operating System/2 Programmer's Reference*](https://bitsavers.org/pdf/ibm/pc/os2/OS2_1.x/Microsoft_-_OS2_Programmers_Reference_Volume_3_Version_1.1_1989.pdf) (PDF). Vol. 3 (Version 1.1 ed.). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). Chapter 5, "File Formats," §5.4.1–5.4.2; the `BITMAPFILEHEADER` data type. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-55615-222-1](https://en.wikipedia.org/wiki/Special:BookSources/1-55615-222-1). Retrieved 2026-09-14.
47. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-petzoldos2_47-0) [Petzold, Charles](https://en.wikipedia.org/wiki/Charles_Petzold) (1989). "Bitmaps, Icons, Pointers, and Strings". [*Programming the OS/2 Presentation Manager*](https://bitsavers.org/pdf/ibm/pc/os2/OS2_1.x/Petzold_-_Programming_the_OS2_Presentation_Manager_1989.pdf) (PDF). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [1-55615-170-5](https://en.wikipedia.org/wiki/Special:BookSources/1-55615-170-5). Retrieved 2026-09-14.
48. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-panov95_48-0) Kathleen Panov; Arthur Panov & Larry Salomon Jr. (1995). "Resources". *The Art of OS/2 Warp Programming*. [Wiley](https://en.wikipedia.org/wiki/John_Wiley_&_Sons). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-471-08633-9](https://en.wikipedia.org/wiki/Special:BookSources/0-471-08633-9).
49. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-tabi_49-0) Tabi, Timur (December 1993). ["Using OS/2 2.x bitmap files"](https://www.edm2.com/0107/os2bmp.html). *EDM/2*. Vol. 1, no. 7. the `cbFix` field and its editor's note on variable-length initialization. Retrieved 2026-09-15.
50. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-pal8os2v2-16.bmp_50-0) Summers, Jason (2015-10-30). ["pal8os2v2-16.bmp"](http://entropymine.com/jason/bmpsuite/bmpsuite/q/pal8os2v2-16.bmp). Retrieved 2016-07-06.
51. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-bmpsuite_51-0) Summers, Jason (2015-10-30). ["BMP Suite"](http://entropymine.com/jason/bmpsuite/). Retrieved 2016-07-06.
52. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-PANDApaper_52-0) Yi-Hsin Chen; Frederick C. Mintzer; Keith S. Pennington (January 1987). ["PANDA: Processing Algorithm for Noncoded Document Acquisition"](https://bitsavers.org/pdf/ibm/IBM_Journal_of_Research_and_Development/311/ibmrd3101D.pdf) (PDF). *IBM Journal of Research and Development*. **31** (1): 32–43. Retrieved 2026-09-14.
53. [↑](http://en.wikipedia.org/wiki/BMP_file_format#cite_ref-53) P. Stucki (May 1978). "Halftone Conversion Technique—Super Circle, Symmetric and Asymmetric Dot Placement". *IBM Technical Disclosure Bulletin*. **20** (12): 5320–5322.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=BMP_file_format&action=edit&section=22)\]

- [BMP Suite](http://entropymine.com/jason/bmpsuite/) – a collection of test BMP files covering edge cases and non-standard variants, useful for exercising decoders
