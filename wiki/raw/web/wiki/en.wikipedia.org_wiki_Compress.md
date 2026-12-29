---
source_url: http://en.wikipedia.org/wiki/Compress
ingested: 2026-12-28
kind: web-capture
title: "compress (software)"
sha256: 1f2966502c05f7b1eef2186374594336fff008de148e326126e18ab63276b71a
---
# compress (software)

[Compress](http://en.wikipedia.org/w/index.php?title=Compress&redirect=no))

| compress / uncompress |  | 
|---|---|
| [Original author](https://en.wikipedia.org/wiki/Programmer) | Spencer Thomas | 
| Release | February 1985 | 
| [Operating system](https://en.wikipedia.org/wiki/Operating_system) | [Unix](https://en.wikipedia.org/wiki/Unix), [Unix-like](https://en.wikipedia.org/wiki/Unix-like), [IBM i](https://en.wikipedia.org/wiki/IBM_i) | 
| [Type](https://en.wikipedia.org/wiki/Software_categories#Categorization_approaches) | [Command](<https://en.wikipedia.org/wiki/Command_(computing)>) | 

| compress .Z |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | .Z | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) | application/x-compress | 
| Developed by | Spencer Thomas | 
| Type of format | [data compression](https://en.wikipedia.org/wiki/Data_compression) | 

 is a **compress**[shell](<https://en.wikipedia.org/wiki/Shell_(computing)>) [command](<https://en.wikipedia.org/wiki/Command_(computing)>) for [compressing data](https://en.wikipedia.org/wiki/Data_compression) based on the [LZW](https://en.wikipedia.org/wiki/LZW) algorithm.[\[1\]](http://en.wikipedia.org/wiki/Compress#cite_note-1) is a companion shell command that restores files to their original state (both content and metadata) from a file created with **uncompress**`compress`.

Although once popular, `compress` has fallen out of favor because it uses the patented LZW algorithm. Its use has been replaced by commands such as  and [gzip](https://en.wikipedia.org/wiki/Gzip) that use other algorithms and provide better data compression. Compared to [bzip2](https://en.wikipedia.org/wiki/Bzip2)`gzip` at its fastest setting, `compress` is slightly slower at compression, slightly faster at decompression, and has a significantly lower [compression ratio](https://en.wikipedia.org/wiki/Data_compression_ratio).<sup>[\[2\]](http://en.wikipedia.org/wiki/Compress#cite_note-2)</sup> 1.8 MiB of memory is used to compress the [Hutter Prize](https://en.wikipedia.org/wiki/Hutter_Prize) data, slightly more than `gzip` at its slowest setting.[\[3\]](http://en.wikipedia.org/wiki/Compress#cite_note-3)

`compress` and `uncompress` have maintained a presence on [Unix](https://en.wikipedia.org/wiki/Unix) and [BSD](https://en.wikipedia.org/wiki/BSD) systems and have been ported to [IBM i](https://en.wikipedia.org/wiki/IBM_i).[\[4\]](http://en.wikipedia.org/wiki/Compress#cite_note-4)

`compress` was standardized in X/Open CAE Specification in 1994,<sup>[\[5\]](http://en.wikipedia.org/wiki/Compress#cite_note-5)</sup> and further in The Open Group Base Specifications, Issue 6 and 7.[\[6\]](http://en.wikipedia.org/wiki/Compress#cite_note-6)[Linux Standard Base](https://en.wikipedia.org/wiki/Linux_Standard_Base) does not require `compress`.[\[7\]](http://en.wikipedia.org/wiki/Compress#cite_note-7)

`compress` is often excluded from the default installation of a [Linux distribution](https://en.wikipedia.org/wiki/Linux_distribution) but can be installed from a separate package.[\[8\]](http://en.wikipedia.org/wiki/Compress#cite_note-8)`compress` is available for FreeBSD, OpenBSD, MINIX, Solaris and AIX.

`compress` is allowed for [Point-to-Point Protocol](https://en.wikipedia.org/wiki/Point-to-Point_Protocol) in [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [1977](https://www.rfc-editor.org/rfc/rfc1977) and for [HTTP/1.1](https://en.wikipedia.org/wiki/HTTP/1.1) in [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [9110](https://www.rfc-editor.org/rfc/rfc9110), though it is rarely used in modern deployments as the better deflate/gzip is available.

## Use

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=1>)\]

Files compressed by `compress` are typically named with [extension](https://en.wikipedia.org/wiki/Filename_extension) ".Z" and therefore sometimes called .Z files. The extension derives from the earlier [pack](<https://en.wikipedia.org/wiki/Pack_(compression)>) program which used extension ".z".

Most  implementations support compression by [tar](<https://en.wikipedia.org/wiki/Tar_(file_format)>)[piping](<https://en.wikipedia.org/wiki/Pipe_(Unix)>) data through `compress` when given the `-Z` command line option.

`gunzip` can decompress .Z files.[\[9\]](http://en.wikipedia.org/wiki/Compress#cite_note-9)

## Algorithm

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=2>)\]

The LZW algorithm used in `compress` was patented by [Sperry Research Center](https://en.wikipedia.org/wiki/Sperry_Corporation) in 1983. [Terry Welch](https://en.wikipedia.org/wiki/Terry_Welch) published an IEEE article on the algorithm in 1984,<sup>[\[10\]](http://en.wikipedia.org/wiki/Compress#cite_note-10)</sup> but failed to note that he had applied for a patent on the algorithm. Spencer Thomas of the [University of Utah](https://en.wikipedia.org/wiki/University_of_Utah) took this article and implemented `compress` in 1984, without realizing that a patent was pending on the LZW algorithm. The [GIF](https://en.wikipedia.org/wiki/Graphics_Interchange_Format) image format also incorporated LZW compression in this way, and [Unisys](https://en.wikipedia.org/wiki/Unisys) later claimed royalties on implementations of GIF. Joseph M. Orost led the team and worked with Thomas et al. to create the final (4.0) version of `compress` and published it as free software to the net.sources [USENET](https://en.wikipedia.org/wiki/USENET) group in 1985. [U.S. patent 4,558,302](https://patents.google.com/patent/US4558302) was granted in 1985 – making `compress` unusable without paying royalties to Sperry Research (which later merged into Unisys).

The US LZW patent expired in 2003, so it is now in the public domain in the United States. Today, all LZW patents worldwide are expired (see [Graphics Interchange Format#Unisys and LZW patent enforcement](https://en.wikipedia.org/wiki/Graphics_Interchange_Format#Unisys_and_LZW_patent_enforcement)).

As of [POSIX.1-2024](https://en.wikipedia.org/wiki/POSIX#POSIX.1-2024) `compress` supports the [DEFLATE](https://en.wikipedia.org/wiki/DEFLATE) algorithm used in [gzip](https://en.wikipedia.org/wiki/Gzip).[\[11\]](http://en.wikipedia.org/wiki/Compress#cite_note-11)

## File format

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=3>)\]

The compressed output consists of bit groups. Each bit group consists of codes with fixed amount of bits (9–16). Each group, except the last group, is aligned to the number of bits per code multiplied by 8 and right padded with zeroes. The last group is aligned to 8 bit octets and padded with zeroes. More information can be found at an issue on the *ncompress* GitHub repository.[\[12\]](http://en.wikipedia.org/wiki/Compress#cite_note-12)

Example:

  Suppose the output has ten 9-bit codes, five 10-bit codes, and thirteen 11-bit codes. There are three groups to output containing 90 bits, 50 bits, and 143 bits of data.
  - First group will be 90 bits of data + 54 zero bits of padding in order to be aligned to 72 bits (9 bits × 8).
  - Second group will be 50 bits of data + 30 zero bits of padding in order to be aligned to 80 bits (10 bits × 8).
  - Third group will be 143 bits of data + 1 zero bit of padding in order to be aligned to 8 bits (since this is the last group in the output).

The existence of padding bits is actually a bug, as LZW does not require any alignment. This bug existed for more than 35 years and was in the original UNIX *compress*, *ncompress*, *gzip* and the Windows port. All *application/x-compress* files were created using this bug.

Some `compress` implementations write random bits from uninitialized buffer in paddings. There is no guarantee that the paddings will be zeroes. The decompressor must ignore the values in the paddings for compatibility.

## See also

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=4>)\]

## References

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=5>)\]

1. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-1) Frysinger, Mike. ["ncompress: a public domain project"](https://ncompress.sourceforge.net/). Retrieved 2014-07-30. Compress is a fast, simple LZW file compressor. Compress does not have the highest compression rate, but it is one of the fastest programs to compress data. Compress is the de facto standard in the UNIX community for compressing files.
2. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-2) Gommans, Luc. ["compression - What's the difference between gzip and compress?"](https://unix.stackexchange.com/a/412573). *Unix & Linux Stack Exchange*.
3. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-3) ["Large Text Compression Benchmark"](https://mattmahoney.net/dc/text.html). *mattmahoney.net*. compress 4.3d....
4. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-4) [IBM](https://en.wikipedia.org/wiki/IBM). ["IBM System i Version 7.2 Programming Qshell"](https://www.ibm.com/support/knowledgecenter/ssw_ibm_i_74/rzahz/rzahzpdf.pdf?view=kc) (PDF). *[IBM](https://en.wikipedia.org/wiki/IBM)*. Retrieved 2020-09-05.
5. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-5) [X/Open CAE Specification Commands and Utilities Issue 4, Version 2](https://pubs.opengroup.org/onlinepubs/009656399/toc.pdf) (pdf), 1994, opengroup.org
6. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-6) – Shell and Utilities Reference, [The Single UNIX Specification](https://en.wikipedia.org/wiki/Single_Unix_Specification), Version 3 from [The Open Group](https://en.wikipedia.org/wiki/The_Open_Group)
7. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-7) [Chapter 17. Commands and Utilities](https://refspecs.linuxfoundation.org/LSB_5.0.0/LSB-Core-generic/LSB-Core-generic/command.html) in Linux Standard Base Core Specification 5.0.0, linuxfoundation.org
8. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-8) [ncompress](https://pkgs.org/download/ncompress), pkgs.org
9. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-9) ["GNU Gzip"](https://www.gnu.org/software/gzip/manual/gzip.html). *The GNU Operating System and the Free Software Movement*. 2023-02-05. Retrieved 2024-04-03. gunzip can currently decompress files created by gzip, zip, compress or pack. The detection of the input format is automatic.
10. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-10) [Welch, Terry A.](https://en.wikipedia.org/wiki/Terry_Welch) (1984). ["A technique for high performance data compression"](https://www.cs.duke.edu/courses/spring03/cps296.5/papers/welch_1984_technique_for.pdf) (PDF). *IEEE Computer*. **17** (6): 8–19. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1109/MC.1984.1659158](https://doi.org/10.1109%2FMC.1984.1659158). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [2055321](https://api.semanticscholar.org/CorpusID:2055321).
11. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-11) ["compress"](https://pubs.opengroup.org/onlinepubs/9799919799/utilities/compress.html). opengroup. Retrieved 2 November 2024.
12. [↑](http://en.wikipedia.org/wiki/Compress#cite_ref-12) ["compression with 9 bits don't work · Issue #5 · vapier/ncompress"](https://github.com/vapier/ncompress/issues/5). *GitHub*. Retrieved 2024-09-17.

## External links

\[
[edit](<http://en.wikipedia.org/w/index.php?title=Compress_(software)&action=edit&section=6>)\]

- : compress data – Shell and Utilities Reference, [The Single UNIX Specification](https://en.wikipedia.org/wiki/Single_Unix_Specification), Version 5 from [The Open Group](https://en.wikipedia.org/wiki/The_Open_Group)
-  – [Version 8 Unix](https://en.wikipedia.org/wiki/Version_8_Unix) Programmer's [Manual](https://en.wikipedia.org/wiki/Man_page)
-  – [FreeBSD](https://en.wikipedia.org/wiki/FreeBSD) General Commands [Manual](https://en.wikipedia.org/wiki/Man_page)
-  – [OpenBSD](https://en.wikipedia.org/wiki/OpenBSD) General Commands [Manual](https://en.wikipedia.org/wiki/Man_page)
-  – [Solaris 11.4](<https://en.wikipedia.org/wiki/Solaris_(operating_system)>) User Commands Reference [Manual](https://en.wikipedia.org/wiki/Man_page)
- [ncompress](https://ncompress.sourceforge.net/) - public domain compress/uncompress implementation for POSIX systems
- [compress](https://ibiblio.org/pub/linux/utils/compress/compress.tar.Z) - original Unix compress (in a compress'd archive)
- [compress](https://ibiblio.org/pub/linux/utils/compress/compress.z) - original Unix compress executable (gzip'd)
- [Source Code for compress v4.0](https://ftp.sunet.se/mirror/archive/ftp.sunet.se/pub/usenet/ftp.uu.net/comp.sources.unix/volume2/compress4.0/) (gzip'd sharchives)
- [ZIP File containing a Windows port of the compress utility](https://www.willus.com/archive/unixcmds.zip)
- [source code to the current version of fcompress.c from compress](https://svnweb.freebsd.org/base/head/usr.bin/compress/)
- [bit groups alignment](https://github.com/vapier/ncompress/issues/5) - Explanation of bit groups alignment.
- [lzws](https://github.com/andrew-aladev/lzws) - New library and CLI, implemented without legacy code.
- [ruby-lzws](https://github.com/andrew-aladev/ruby-lzws) - Ruby bindings with streaming support.
