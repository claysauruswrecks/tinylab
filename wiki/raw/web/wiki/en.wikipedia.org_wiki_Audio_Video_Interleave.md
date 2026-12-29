---
source_url: http://en.wikipedia.org/wiki/Audio_Video_Interleave
ingested: 2026-12-28
kind: web-capture
title: "Audio Video Interleave"
sha256: 05cfa26e2838d6da98b61a2b17ef0e7cffb871219c8dc1b9cacf557583127311
---
# Audio Video Interleave


| Audio Video Interleave |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | `.avi` | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) |  | 
| [Type code](https://en.wikipedia.org/wiki/Resource_fork#Types) | 'Vfw ' | 
| [Uniform Type Identifier (UTI)](https://en.wikipedia.org/wiki/Uniform_Type_Identifier) | public.avi | 
| Developed by | [Microsoft](https://en.wikipedia.org/wiki/Microsoft) | 
| Initial release | November 10, 1992 | 
| Type of format | [Container format](<https://en.wikipedia.org/wiki/Container_format_(digital)>) | 
| [Container for](https://en.wikipedia.org/wiki/Container_format) | Audio, video | 
| Extended from | [Resource Interchange File Format](https://en.wikipedia.org/wiki/Resource_Interchange_File_Format) | 
| [Open format](https://en.wikipedia.org/wiki/Open_file_format)? | No | 
| [Free format](https://en.wikipedia.org/wiki/Open_standard#Comparison_of_definitions)? | Yes <sup>[\[2\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-2)</sup> | 
| Website | [docs.microsoft.com/windows/win32/directshow/avi-file-format](https://docs.microsoft.com/windows/win32/directshow/avi-file-format) | 

**Audio Video Interleave** (also **Audio Video Interleaved** and known by its initials and [filename extension](https://en.wikipedia.org/wiki/Filename_extension) **AVI**, usually pronounced [/ˌeɪ.viːˈaɪ/](https://en.wikipedia.org/wiki/Help:IPA/English)<sup>[\[3\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-3)</sup>) is a proprietary multimedia [container format](<https://en.wikipedia.org/wiki/Container_format_(computing)>) and [Windows](https://en.wikipedia.org/wiki/Microsoft_Windows) standard<sup>[\[4\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-4)</sup> introduced by [Microsoft](https://en.wikipedia.org/wiki/Microsoft) in November 1992 as part of its [Video for Windows](https://en.wikipedia.org/wiki/Video_for_Windows) software. AVI [files](https://en.wikipedia.org/wiki/Computer_file) can contain both audio and video data in an uncompressed file container that allows synchronous audio-with-video playback.[\[5\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-5)

Like the [DVD video format](https://en.wikipedia.org/wiki/DVD-Video), AVI files support multiple [streaming](https://en.wikipedia.org/wiki/Streaming_media) audio and video, although these features are seldom used. A codec popularly used for AVI is [MPEG-4 ASP](https://en.wikipedia.org/wiki/MPEG-4_ASP), usually encoded by [DivX](https://en.wikipedia.org/wiki/DivX) or [Xvid](https://en.wikipedia.org/wiki/Xvid), although many other codecs can also be contained in an AVI file.[\[6\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-6)[\[7\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-7)

Many AVI files use the file format extensions developed by the [Matrox](https://en.wikipedia.org/wiki/Matrox) OpenDML group in February 1996.<sup>[\[8\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-8)</sup> These files are supported by Microsoft, and are unofficially called **AVI 2.0**.[\[9\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-9)<sup>\[*[failed verification](https://en.wikipedia.org/wiki/Wikipedia:Verifiability)*\]</sup> In 2010 the [US government](https://en.wikipedia.org/wiki/Federal_government_of_the_United_States)'s [National Archives and Records Administration](https://en.wikipedia.org/wiki/National_Archives_and_Records_Administration) defined AVI as the official wrapper for preserving [digital video](https://en.wikipedia.org/wiki/Digital_video).[\[10\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-10)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=1)\]

Publishers faced a predicament regarding how they should distribute videos on [CD-ROMs](https://en.wikipedia.org/wiki/CD-ROM). Thirty seconds of video displayed in [24-bit color](https://en.wikipedia.org/wiki/24-bit_color) and at thirty [frames per second](https://en.wikipedia.org/wiki/Frame_rate) and [Super VGA](https://en.wikipedia.org/wiki/Super_VGA) resolutions could take up 680 [megabytes](https://en.wikipedia.org/wiki/Megabyte) of space—the storage capacity of most CD-ROMs in 1992. [Lossily compressing](https://en.wikipedia.org/wiki/Lossy_compression) the videos would save a lot of space, but not without degrading the quality of the videos. Publishers who were more concerned about video quality instead were searching for an ideal compression algorithm that would compress the video files while still preserving the quality.[\[11\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Raskin-1992-11)

Microsoft recognized the problem and sought to develop a standard that would [losslessly compress](https://en.wikipedia.org/wiki/Lossless_compression) the video files. They also recognized that because of the hardware requirements for playing the videos in uncompressed quality, which at the time were demanding, it needed to allow users of low-end computers to play the videos in compressed quality. They developed and published the Audio Video Interleave format on November 10, 1992, as part of their Video for Windows, and included support for [codecs](https://en.wikipedia.org/wiki/Codec) to satisfy those users.[\[11\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Raskin-1992-11)[\[12\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-12)[\[13\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Quain-1993-13)

## Format

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=2)\]

AVI is a subformat of the [Resource Interchange File Format](<https://en.wikipedia.org/wiki/RIFF_(File_format)>) (RIFF), which divides a file's data into blocks, or "chunks". Each chunk is identified by a [FourCC](https://en.wikipedia.org/wiki/FourCC) tag.[\[14\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Gloe-2014-14)

An AVI file takes the form of a RIFF header, which is then divided into two mandatory chunks and one optional chunk. The first chunk is identified by the "hdrl" tag, which stores the information required by the codec to decompress the AVI file for viewing. The second sub-chunk is identified by the "movi" tag, containing the actual audio and visual data that make up the AVI video. The third optional chunk is identified by the "idx1" tag, which indexes the [offsets](<https://en.wikipedia.org/wiki/Offset_(computer_science)>) of the data chunks within the file.[\[14\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Gloe-2014-14)

By way of the RIFF format, the audio and visual data contained in the "movi" chunk can be encoded or decoded by software called a [codec](https://en.wikipedia.org/wiki/Codec), which is an abbreviation for (en)coder/decoder. Upon creation of the file, the codec translates between raw data and the (compressed) data format used inside the chunk. An AVI file may carry audio and visual data inside the chunks in virtually any compression scheme, including Full Frame (Uncompressed), [Indeo](https://en.wikipedia.org/wiki/Indeo), [run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding), and [Microsoft Video 1](https://en.wikipedia.org/wiki/Microsoft_Video_1).[\[13\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Quain-1993-13)

Some programs, like [VLC](https://en.wikipedia.org/wiki/VLC_media_player), complain when the "idx1" index sub-chunk is not found, as it is required for efficient moving among timestamps. They offer to "fix" the file by building an index temporarily or permanently.[\[15\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-15)<sup>\[*[better source needed](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Questionable_sources)* \]</sup>

## Metadata

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=3)\]

As a derivative of the [Resource Interchange File Format](https://en.wikipedia.org/wiki/Resource_Interchange_File_Format) (RIFF), AVI files are commonly tagged with [metadata](https://en.wikipedia.org/wiki/Metadata) in the INFO chunk. In addition, AVI files can embed [Extensible Metadata Platform](https://en.wikipedia.org/wiki/Extensible_Metadata_Platform).<sup>[\[16\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-16)</sup> By design, any RIFF file can legally include additional chunks of data, each identified by a four-character code;<sup>[\[14\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-Gloe-2014-14)</sup> software which does not understand that particular code should skip the chunk. As such, it is theoretically possible to expand any RIFF file format, including AVI, to support almost any conceivable metadata. Some of the limitations of AVI in modern use relate to a lack of standardization in this metadata (see Limitations below).

## Limitations

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=4)\]

Since its introduction in the early 90s, new computer video techniques have been introduced which the original AVI specification did not anticipate.

- The original AVI specification does not provide a standardized way to encode [aspect ratio](<https://en.wikipedia.org/wiki/Aspect_ratio_(image)>) information, although the later OpenDML (AVI 2.0) specification does. Consequently, older players may not select the right aspect ratio automatically (though it may be possible to do so manually).<sup>[\[17\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-17)</sup>
- There are several competing approaches to including a [time code](https://en.wikipedia.org/wiki/Time_code) in AVI files, which affects usability of the format in film and television post-production, although it is widely used.<sup>[\[18\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-18)</sup> For WAV audio files, [Broadcast Wave](https://en.wikipedia.org/wiki/Broadcast_Wave_Format) (BWF) extensions were designed to standardize post-production metadata, but an equivalent for AVI files has not emerged. Some parties are known to write BWF chunks into AVI for metadata.<sup>[\[19\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-19)</sup>
- AVI was not intended to contain video using any compression technique that requires access to future video frame data beyond the current frame ([B-frame](https://en.wikipedia.org/wiki/B-frame)). Approaches exist to support modern video compression techniques (such as [MPEG-4](https://en.wikipedia.org/wiki/MPEG-4)) that rely on this function, although this is beyond the intent of the original specification and may cause problems with playback software which does not anticipate this use.<sup>[\[20\]](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_note-20)</sup>
- AVI cannot contain some specific types of [variable bitrate](https://en.wikipedia.org/wiki/Variable_bitrate) (VBR) data reliably (such as [MP3](https://en.wikipedia.org/wiki/MP3) audio at sample rates below 32 kHz).
- Overhead for AVI files at the resolutions and frame rates normally used to encode standard definition feature films is about 5 MB per hour of video, the significance of which varies with the application.
- AVI files cannot contain attachments such as fonts and subtitles. Consequently, subtitles must be distributed in a separate file or hardcoded into the video stream.

More recent container formats (such as [Matroska](https://en.wikipedia.org/wiki/Matroska), [Ogg](https://en.wikipedia.org/wiki/Ogg) and [MP4](https://en.wikipedia.org/wiki/MP4)) solve all these problems, although software is freely available to both create and correctly replay AVI files which use the techniques described here.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=5)\]

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=6)\]

1. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-1) Fleischman, Eric (June 1998). [*WAVE and AVI Codec Registries*](https://www.rfc-editor.org/rfc/rfc2361). [IETF](https://en.wikipedia.org/wiki/IETF). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.17487/RFC2361](https://doi.org/10.17487%2FRFC2361). [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [2361](https://www.rfc-editor.org/rfc/rfc2361). Retrieved December 6, 2009.
2. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-2) [*AVI (Audio Video Interleaved) File Format*](https://www.loc.gov/preservation/digital/formats/fdd/fdd000059.shtml) (Full draft). Sustainability of Digital Formats. Washington, D.C.: Library of Congress. March 9, 2016. Retrieved December 13, 2021.
3. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-3) Cudnik, Brian (2009). [*Lunar Meteoroid Impacts and How to Observe Them*](https://books.google.com/books?id=Aos6JtSx3-8C&pg=PA154). [Springer](https://en.wikipedia.org/wiki/Springer_Nature). p. 154. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-4419-0324-2](https://en.wikipedia.org/wiki/Special:BookSources/978-1-4419-0324-2). Retrieved September 19, 2021.
4. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-4) Gavin, Brady (September 12, 2018). ["What Is an AVI File (and How Do I Open One)?"](https://www.howtogeek.com/365627/what-is-an-avi-file-and-how-do-i-open-one/). *How-To Geek*. Retrieved September 19, 2021.
5. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-5) ["CyberLink Support Center"](https://www.cyberlink.com/support-center/faq/content?id=1429). *www.cyberlink.com*. Retrieved April 17, 2025.
6. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-6) [What is audio video interleave (AVI)?](https://www.lenovo.com/ca/en/glossary/audio-video-interleave/)
7. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-7) ["AVI: Audio Video Interleave"](https://www.videoexpertsgroup.com/glossary/avi). *www.videoexpertsgroup.com*. Retrieved April 17, 2025.
8. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-8) ["AVI File Format with OpenDML Extensions, Version 1.02"](https://www.loc.gov/preservation/digital/formats/fdd/fdd000442.shtml). *www.loc.gov*. March 9, 2016. Retrieved September 1, 2019.
9. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-9) stevewhims. ["AVI RIFF File Reference - Windows applications"](https://docs.microsoft.com/en-us/windows/win32/directshow/avi-riff-file-reference). *docs.microsoft.com*. Retrieved September 1, 2019.
10. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-10) ["Video Digital Product Options"](https://web.archive.org/web/20190506092445/https://www.archives.gov/preservation/products/definitions/video-opt.html). *archives.gov*. Archived from [the original](https://www.archives.gov/preservation/products/definitions/video-opt.html) on May 6, 2019. Retrieved September 1, 2019.
11. [1](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Raskin-1992_11-0) [2](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Raskin-1992_11-1) Raskin, Robin (December 22, 1992). ["27 Good Reasons To Buy A CD-ROM Player"](https://books.google.com/books?id=v9TVJ_G_sk8C&pg=PA345). *[PC Magazine](https://en.wikipedia.org/wiki/PC_Magazine)*. Vol. 11, no. 22. pp. 345–346. Retrieved September 19, 2021.
12. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-12) Damore, Kelley; Corcoran, Cate (November 9, 1992). ["Microsoft, vendors team up to air Video for Windows"](https://books.google.com/books?id=KlEEAAAAMBAJ&pg=PA3). *[InfoWorld](https://en.wikipedia.org/wiki/InfoWorld)*. Vol. 14, no. 45. p. 3. Retrieved September 19, 2021.
13. [1](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Quain-1993_13-0) [2](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Quain-1993_13-1) Quain, John R. (January 12, 1993). ["Microsoft Goes Hollywood With Video for Windows"](https://books.google.com/books?id=LIyy_CtozLcC&pg=PA39). *[PC Magazine](https://en.wikipedia.org/wiki/PC_Magazine)*. Vol. 12, no. 1. p. 39. Retrieved September 19, 2021.
14. [1](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Gloe-2014_14-0) [2](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Gloe-2014_14-1) [3](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-Gloe-2014_14-2) Gloe, Thomas (April 16, 2014). ["Forensic analysis of video file formats § AVI Container format"](https://doi.org/10.1016%2Fj.diin.2014.03.009). *Digital Investigation*. **11** (1). [Elsevier](https://en.wikipedia.org/wiki/Elsevier). [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.diin.2014.03.009](https://doi.org/10.1016%2Fj.diin.2014.03.009). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1742-2876](https://search.worldcat.org/issn/1742-2876).
15. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-15) ["WindowsFAQ-1.1.x"](https://wiki.videolan.org/WindowsFAQ-1.1.x#Can_I_fix_those_broken_AVI_files_permanently.3F). *VideoLAN Wiki*.
16. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-16) Altheide, Cory; Carley, Harvan (2011). [*Digital Forensics with Open Source Tools*](https://books.google.com/books?id=J8h8VWUmDuYC&pg=PA190). [Syngress](https://en.wikipedia.org/wiki/Syngress). p. 190. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-59749-586-8](https://en.wikipedia.org/wiki/Special:BookSources/978-1-59749-586-8). Retrieved September 19, 2021.
17. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-17) ["Determining the Shape of Pixels and Frames"](https://web.archive.org/web/20080113222043/http://www.microsoft.com/windows/windowsmedia/howto/articles/PixelFrames.aspx). *[Microsoft.com](https://en.wikipedia.org/wiki/Microsoft.com)*. May 2003. Archived from [the original](http://www.microsoft.com/windows/windowsmedia/howto/articles/PixelFrames.aspx) on January 13, 2008.
18. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-18) Rhodes, Phil (December 12, 2014). ["AVI and Timecode"](https://lists.ffmpeg.org/pipermail/ffmpeg-user/2014-December/024588.html). *FFmpeg-user* (Mailing list).
19. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-19) ["AVI MetaEdit - Technical Metadata"](https://mediaarea.net/AVIMetaEdit/tech_view_help). *mediaarea.net*.
20. [↑](http://en.wikipedia.org/wiki/Audio_Video_Interleave#cite_ref-20) ["Using B-frames"](https://www.avidemux.org/admWiki/doku.php?id=using:b-frames). *Avidemux*.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=Audio_Video_Interleave&action=edit&section=7)\]
