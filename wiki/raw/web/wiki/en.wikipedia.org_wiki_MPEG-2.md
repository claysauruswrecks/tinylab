---
source_url: http://en.wikipedia.org/wiki/MPEG-2
ingested: 2026-12-28
kind: web-capture
title: "MPEG-2"
sha256: 2789affb3e6e2e06741d34e40855c3f55cd7b7720382b917cd164692f1cb675a
---
# MPEG-2

**MPEG-2** (a.k.a. H.222/H.262 as was defined by the [ITU](https://en.wikipedia.org/wiki/ITU)) is a standard for "the generic [coding of moving pictures](https://en.wikipedia.org/wiki/Video_coding_format) and associated audio information".<sup>[\[1\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-1)</sup> It describes a combination of [lossy](https://en.wikipedia.org/wiki/Lossy_compression) [video compression](https://en.wikipedia.org/wiki/Video_compression) and [lossy](https://en.wikipedia.org/wiki/Lossy_compression) [audio data compression](https://en.wikipedia.org/wiki/Audio_data_compression) methods, which permit storage and transmission of movies using currently available storage media and transmission bandwidth. While MPEG-2 is not as efficient as newer standards such as [H.264/AVC](https://en.wikipedia.org/wiki/H.264/AVC) and [H.265/HEVC](https://en.wikipedia.org/wiki/HEVC), backwards compatibility with existing hardware and software means it is still widely used, for example in over-the-air [digital television](https://en.wikipedia.org/wiki/Digital_television) broadcasting and in the [DVD-Video](https://en.wikipedia.org/wiki/DVD-Video) standard.

## Main characteristics

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=1)\]

MPEG-2 is widely used as the format of [digital television](https://en.wikipedia.org/wiki/Digital_television) signals that are broadcast by [terrestrial](https://en.wikipedia.org/wiki/Terrestrial_television) (over-the-air), [cable](https://en.wikipedia.org/wiki/Cable_television), and [direct broadcast satellite](https://en.wikipedia.org/wiki/Direct_broadcast_satellite) [TV](https://en.wikipedia.org/wiki/Television) systems. It also specifies the format of movies and other programs that are distributed on [DVD](https://en.wikipedia.org/wiki/DVD) and similar discs. [TV stations](https://en.wikipedia.org/wiki/TV_stations), [TV receivers](https://en.wikipedia.org/wiki/TV_receiver), DVD players, and other equipment are often designed to this standard. MPEG-2 was the second of several standards developed by the Moving Pictures Expert Group ([MPEG](https://en.wikipedia.org/wiki/MPEG)) and is an international standard (**[ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission) 13818**, titled *Information technology — Generic coding of moving pictures and associated audio information*). Parts 1 and 2 of MPEG-2 were developed in a collaboration with [ITU-T](https://en.wikipedia.org/wiki/ITU-T), and they have a respective catalog number in the ITU-T Recommendation Series.

While MPEG-2 is the core of most digital television and DVD formats, it does not completely specify them. Regional institutions can adapt it to their needs by restricting and augmenting aspects of the standard. See [Video profiles and levels](https://en.wikipedia.org/wiki/H.262/MPEG-2_Part_2#Video_profiles_and_levels).

### Systems

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=2)\]

MPEG-2 Part 1 (ISO/IEC 13818-1 and ITU-T Rec. H.222.0[\[2\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-H.222.0-2)<sup>[\[3\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-3)</sup>), titled *Systems*, defines two distinct, but related, [container formats](https://en.wikipedia.org/wiki/Digital_container_format). One is the *transport stream*, a data packet format designed to transmit one data packet in four [ATM](https://en.wikipedia.org/wiki/Asynchronous_Transfer_Mode) data packets for streaming digital video and audio over fixed or mobile transmission mediums, where the beginning and the end of the stream may not be identified, such as [radio frequency](https://en.wikipedia.org/wiki/Radio_frequency), [cable](https://en.wikipedia.org/wiki/Electrical_cable) and linear recording mediums, examples of which include [ATSC](https://en.wikipedia.org/wiki/ATSC)/[DVB](https://en.wikipedia.org/wiki/Digital_Video_Broadcasting)/[ISDB](https://en.wikipedia.org/wiki/ISDB)/[SBTVD](https://en.wikipedia.org/wiki/SBTVD) broadcasting, and [HDV](https://en.wikipedia.org/wiki/HDV) recording on tape. The other is the *program stream*, an extended version of the [MPEG-1](https://en.wikipedia.org/wiki/MPEG-1#Part_1:_Systems) container format with less overhead than *transport stream*. *Program stream* is designed for random access storage mediums such as [hard disk drives](https://en.wikipedia.org/wiki/Hard_disk_drive), [optical discs](https://en.wikipedia.org/wiki/Optical_disc) and [flash memory](https://en.wikipedia.org/wiki/Flash_memory).

*Transport stream* file formats include [M2TS](https://en.wikipedia.org/wiki/M2TS), which is used on [Blu-ray](https://en.wikipedia.org/wiki/Blu-ray) discs, [AVCHD](https://en.wikipedia.org/wiki/AVCHD) on re-writable DVDs and [HDV](https://en.wikipedia.org/wiki/HDV) on [compact flash](https://en.wikipedia.org/wiki/Compact_flash) cards. *Program stream* files include [VOB](https://en.wikipedia.org/wiki/VOB) on [DVDs](https://en.wikipedia.org/wiki/DVD) and [Enhanced VOB](https://en.wikipedia.org/wiki/Enhanced_VOB) on the short lived [HD DVD](https://en.wikipedia.org/wiki/HD_DVD). The standard MPEG-2 *transport stream* contains packets of 188 bytes. M2TS prepends each packet with 4 bytes containing a 2-bit copy permission indicator and 30-bit timestamp.

[ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization) authorized the "[SMPTE](https://en.wikipedia.org/wiki/SMPTE) Registration Authority, LLC" as the registration authority for MPEG-2 format identifiers. The registration descriptor of MPEG-2 transport is provided by ISO/IEC 13818-1 in order to enable users of the standard to unambiguously carry data when its format is not necessarily a recognized international standard. This provision will permit the MPEG-2 transport standard to carry all types of data while providing for a method of unambiguous identification of the characteristics of the underlying private data.[\[4\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-4)

### Video

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=3)\]

MPEG-2 Part 2 (ISO/IEC 13818-2 and ITU-T Rec. H.262), titled *Video*, is similar to the previous [MPEG-1 Part 2](https://en.wikipedia.org/wiki/MPEG-1#Part_2:_Video) standard, but adds support for [interlaced video](https://en.wikipedia.org/wiki/Interlaced_video), the format used by analog broadcast TV systems. MPEG-2 video is not optimized for low [bit rates](https://en.wikipedia.org/wiki/Bit_rate), especially less than 1 Mbit/s at [standard-definition](https://en.wikipedia.org/wiki/Standard-definition) resolutions. All standards-compliant MPEG-2 Video decoders are fully capable of playing back MPEG-1 Video streams conforming to the constrained parameters bitstream (CPB) limits.

With some enhancements, MPEG-2 Video and Systems are also used in some [HDTV](https://en.wikipedia.org/wiki/High-definition_television) transmission systems, and is the standard format for over-the-air [ATSC](https://en.wikipedia.org/wiki/ATSC) digital television.[\[5\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-5)

### Audio

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=4)\]

MPEG-2 introduces new audio encoding methods compared to MPEG-1:[\[6\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-audio-6)

#### MPEG-2 Part 3

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=5)\]

MPEG-2 Part 3 (ISO/IEC 13818-3), titled *Audio*, enhances [MPEG-1](https://en.wikipedia.org/wiki/MPEG-1)'s audio by allowing the coding of audio programs with more than two [channels](https://en.wikipedia.org/wiki/Surround_sound), up to 5.1 multichannel. This method is backwards-compatible with MPEG-1, allowing MPEG-1 audio decoders to decode the two main stereo components of the presentation.<sup>[\[7\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-2-layer-1-2-7)</sup> This extension is called [MPEG Multichannel](https://en.wikipedia.org/wiki/MPEG_Multichannel) or MPEG-2 BC (backwards-compatible).[\[8\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-audio-faq-bc-8)[\[9\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-bc-9)[\[10\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-iso13818-7-2006-pdf-10)[\[11\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-iso13818-7-2004-pdf-11)

MPEG-2 Part 3 also defines additional bit rates and sampling rates for MPEG-1 Audio Layers I, II, and III.<sup>[\[12\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-12)</sup> This extension is known as MPEG-2 LSF (low sampling frequencies), since the new sampling rates are one-half multiples (16, 22.05 and 24 kHz) of the sampling rates defined in MPEG-1 (32, 44.1 and 48 kHz).

#### MPEG-2 Part 7

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=6)\]

MPEG-2 Part 7 (ISO/IEC 13818-7), titled *Advanced Audio Coding (AAC)* specifies a rather different, non-backwards-compatible audio format.<sup>[\[10\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-iso13818-7-2006-pdf-10)</sup> This format is most commonly called Advanced Audio Coding (AAC), but was originally called MPEG-2 NBC (non-backwards-compatible).[\[8\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-audio-faq-bc-8)[\[9\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-bc-9)[\[13\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-audio-florence-13)

AAC is more efficient than the previous MPEG audio standards, and is in some ways less complicated than its predecessor, [MPEG-1 Part 3 Audio Layer 3](https://en.wikipedia.org/wiki/MPEG-1#Layer_III), in that it does not have the hybrid [filter bank](https://en.wikipedia.org/wiki/Filter_bank). It supports from 1 to 48 channels at sampling rates of 8 to 96 kHz, with multichannel, multilingual, and multiprogram capabilities.[\[6\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpeg-audio-6)

AAC is also defined in [MPEG-4 Part 3](https://en.wikipedia.org/wiki/MPEG-4_Part_3).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

## MPEG-2 Parts

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=7)\]

MPEG-2 standards are published as "Parts". Each part covers a certain aspect of the whole specification.

| MPEG-2 Parts \[14\] \[15\] |  |  |  |  |  |  |  | 
|---|---|---|---|---|---|---|---|
| Part | Number | First public release date (first edition) | Latest public release date (last edition) | Latest amendment | Identical ITU-T Rec. | Title | Description | 
|---|---|---|---|---|---|---|---|
| Part 1 | [ISO/IEC 13818-1](https://www.iso.org/standard/91403.html) | 1996 | 2025 |  | [H.222.0](http://www.itu.int/rec/T-REC-H.222.0) | Systems | Synchronization and multiplexing of video and audio. See [MPEG transport stream](https://en.wikipedia.org/wiki/MPEG_transport_stream) and [MPEG program stream](https://en.wikipedia.org/wiki/MPEG_program_stream). | 
| [Part 2](https://en.wikipedia.org/wiki/MPEG-2_Part_2) | [ISO/IEC 13818-2](https://www.iso.org/standard/61152.html) | 1996 | 2013 |  | [H.262](http://www.itu.int/rec/T-REC-H.262) | Video | [Video coding format](https://en.wikipedia.org/wiki/Video_coding_format) for interlaced and non-interlaced video signals | 
| [Part 3](https://en.wikipedia.org/wiki/MPEG-2_Part_3) | [ISO/IEC 13818-3](https://www.iso.org/standard/26797.html) | 1995 | 1998 |  |  | Audio | [Audio coding format](https://en.wikipedia.org/wiki/Audio_coding_format) for perceptual coding of audio signals. A multichannel-enabled extension and extension of bit rates and sample rates for MPEG-1 Audio Layer I, II and III. Backwards-compatible (BC) audio (backwards-compatible with MPEG-1). | 
| Part 4 | [ISO/IEC 13818-4](https://www.iso.org/standard/40092.html) | 1998 | 2004 | 2009 <sup>[\[16\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-16)</sup> |  | Conformance testing |  | 
| Part 5 | [ISO/IEC TR 13818-5](https://www.iso.org/standard/39486.html) | 1997 | 2005 |  |  | Software simulation |  | 
| Part 6 | [ISO/IEC 13818-6](https://www.iso.org/standard/25039.html) | 1998 | 1998 | 2001 <sup>[\[17\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-17)</sup> |  | Extensions for DSM-CC | [DSM-CC](https://en.wikipedia.org/wiki/DSM_CC) (digital storage media command and control)<sup>[\[18\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-18)</sup><sup>[\[19\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-19)</sup> | 
| [Part 7](https://en.wikipedia.org/wiki/MPEG-2_Part_7) | [ISO/IEC 13818-7](https://www.iso.org/standard/43345.html) | 1997 | 2006 | 2007 <sup>[\[20\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-20)</sup> |  | Advanced Audio Coding (AAC) | [Advanced Audio Coding](https://en.wikipedia.org/wiki/Advanced_Audio_Coding) (AAC). Non-backwards-compatible (NBC) audio (not backwards-compatible with MPEG-1). | 
| Part 8 | Withdrawn |  |  |  |  |  | 10-bit video extension. Primary application was studio video, allowing artifact-free processing without giving up compression. Work began in 1995, but was terminated in 2007 because of insufficient industry interest. <sup>[\[21\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-21)</sup><sup>[\[22\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-22)</sup> | 
| Part 9 | [ISO/IEC 13818-9](https://www.iso.org/standard/25434.html) | 1996 | 1996 |  |  | Extension for real time interface for systems decoders |  | 
| Part 10 | [ISO/IEC 13818-10](https://www.iso.org/standard/27044.html) | 1999 | 1999 |  |  | Conformance extensions for Digital Storage Media Command and Control (DSM-CC) |  | 
| Part 11 | [ISO/IEC 13818-11](https://www.iso.org/standard/37680.html) | 2004 | 2004 |  |  | IPMP on MPEG-2 systems | Intellectual Property Management and Protection (IPMP). <sup>[\[23\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-23)</sup><sup>[\[24\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-24)</sup> XML IPMP messages are also defined in ISO/IEC 23001-3.<sup>[\[25\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-25)</sup> | 

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=8)\]

MPEG-2 evolved out of the shortcomings of MPEG-1.

MPEG-1's known weaknesses:

- An audio compression system limited to two channels (stereo)
- No standardized support for interlaced video with poor compression when used for interlaced video
- Only one standardized "profile", constrained parameters bitstream (CBP), which was unsuited for higher resolution video. MPEG-1 could support 4K video but there was no easy way to encode video for higher resolutions, and identify hardware capable of supporting it, as the limitations of such hardware were not defined.
- Support for only one [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling), 4:2:0

Sakae Okubo of [NTT](https://en.wikipedia.org/wiki/Nippon_Telegraph_and_Telephone) was  the [ITU-T](https://en.wikipedia.org/wiki/ITU-T) coordinator for developing the [H.262/MPEG-2 Part 2](https://en.wikipedia.org/wiki/H.262/MPEG-2_Part_2) video coding standard and the requirements chairman in [MPEG](https://en.wikipedia.org/wiki/MPEG) for the MPEG-2 set of standards.<sup>[\[26\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-26)</sup> The majority of patents underlying MPEG-2 technology are owned by three companies: [Sony](https://en.wikipedia.org/wiki/Sony) (311 patents), [Thomson](https://en.wikipedia.org/wiki/Technicolor_SA) (198 patents) and [Mitsubishi Electric](https://en.wikipedia.org/wiki/Mitsubishi_Electric) (119 patents).[\[27\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpegla-27)[Hyundai Electronics](https://en.wikipedia.org/wiki/Hyundai_Electronics) (now [SK Hynix](https://en.wikipedia.org/wiki/SK_Hynix)) developed the first MPEG-2 SAVI (System/Audio/Video) decoder in 1995.[\[28\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-hynix90s-28)

## Filename extensions

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=9)\]

`.mpg`, `.mpeg`, and `.m2v` are some of a number of filename extensions used for MPEG-2 audio and video file formats. `.mpg` and particularly `.mpeg` are also used for MPEG-1 formats.

File extension **[MP3](https://en.wikipedia.org/wiki/MP3)** (formally **MPEG-1 Audio Layer III** or **MPEG-2 Audio Layer III**) is a [coding format](https://en.wikipedia.org/wiki/Audio_coding_format) for [digital audio](https://en.wikipedia.org/wiki/Digital_audio) developed largely by the [Fraunhofer Society](https://en.wikipedia.org/wiki/Fraunhofer_Society) in Germany, with support from other digital scientists in the United States and elsewhere.

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=10)\]

### DVD-Video

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=11)\]

The [DVD-Video](https://en.wikipedia.org/wiki/DVD-Video) standard uses MPEG-2 video, but imposes some restrictions:

- Allowed Dimensions
  - 720 × 480, 704 × 480, 352 × 480, 352 × 240 pixel (NTSC)
  - 720 × 576, 702 × 576, 352 × 576, 352 × 288 pixel (PAL)
- Allowed [Aspect ratios](<https://en.wikipedia.org/wiki/Aspect_ratio_(image)>) (Display AR)
  - 4:3 (for [letterboxed](https://en.wikipedia.org/wiki/Letterboxed) widescreen and non-widescreen frames)
  - 16:9 (for [anamorphic widescreen](https://en.wikipedia.org/wiki/Anamorphic_widescreen)<sup>[\[dvdaspect 1\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-29)</sup>)

1. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-29) 1.85:1 and 2.35:1, among others, are often listed as valid DVD aspect ratios, but are wider film aspects with letterbox style padding to create a 16:9 image

- Allowed frame rates
  - 29.97 interlaced frame/s (NTSC)
  - 23.976 progressive frame/s (for NTSC 2:3 pull-down to 29.97<sup>[\[dvdrates 1\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-30)</sup>)
  - 25 interlaced frame/s (PAL)

1. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-30) By using a pattern of REPEAT\_FIRST\_FIELD flags on the headers of encoded pictures, pictures can be displayed for either two or three fields and almost any picture display rate (minimum 2⁄3 of the frame rate) can be achieved. This is most often used to display 23.976 (approximately film rate) video on NTSC. See [telecine](https://en.wikipedia.org/wiki/Telecine) for more information on how this works.

- Audio + video bitrate
  - Video peak 9.8 Mbit/s
  - Total peak 10.08 Mbit/s
  - Minimum 300 kbit/s
- [YUV 4:2:0](https://en.wikipedia.org/wiki/Chroma_subsampling)
- Additional subtitles possible
- [Closed captioning](https://en.wikipedia.org/wiki/Closed_captioning#DVDs_and_Blu-ray_Discs) (NTSC only)
- Audio
  - [Linear Pulse Code Modulation](https://en.wikipedia.org/wiki/LPCM) (LPCM): 48 kHz or 96 kHz; 16- or 24-bit; up to six channels (not all combinations possible due to bitrate constraints)
  - MPEG Layer 2 (MP2): 48 kHz, up to 5.1 channels (required in PAL players only)
  - [Dolby Digital](https://en.wikipedia.org/wiki/Dolby_Digital) (DD, also known as AC-3): 48 kHz, 32–448 kbit/s, up to 5.1 channels
  - [Digital Theater Systems](https://en.wikipedia.org/wiki/Digital_Theater_Systems) (DTS): 754 kbit/s or 1510 kbit/s (not required for DVD player compliance)
  - NTSC DVDs must contain at least one LPCM or Dolby Digital audio track.
  - PAL DVDs must contain at least one MPEG Layer 2, LPCM, or Dolby Digital audio track.
  - Players are not required to play back audio with more than two channels, but must be able to [downmix](https://en.wikipedia.org/wiki/Downmixing) multichannel audio to two channels.
- GOP structure (Group Of Pictures)
  - Sequence header must be present at the beginning of every GOP
  - Maximum frames per GOP: 18 (NTSC) / 15 (PAL), i.e. 0.6 seconds both
  - Closed GOP required for multi-angle DVDs

### HDV

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=12)\]

HDV is a format for recording and playback of high-definition MPEG-2 video on a DV cassette tape.

### MOD and TOD

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=13)\]

MOD and TOD are recording formats for use in consumer digital file-based camcorders.

### XDCAM

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=14)\]

XDCAM is a professional file-based video recording format.

### DVB

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=15)\]

Application-specific restrictions on MPEG-2 video in the [DVB](https://en.wikipedia.org/wiki/Digital_Video_Broadcasting) standard:

Allowed resolutions for [SDTV](https://en.wikipedia.org/wiki/SDTV):

- 720, 704, 544, 528, 480 or 352 × 480 pixel, 24/1.001, 24, 30/1.001 or 30 frame/s
- 352 × 240 pixel, 24/1.001, 24, 30/1.001 or 30 frame/s
- 720, 702, 544, 528, 480 or 352 × 576 pixel, 25 frame/s
- 352 × 288 pixel, 25 frame/s

For HDTV:

- 720 x 576 x 50 frame/s progressive (576p50)
- 1280 x 720 x 25 or 50 frame/s progressive (720p50/720p50)
- 1440 or 1920 x 1080 x 25 frame/s progressive (1080p25 = film mode)
- 1440 or 1920 x 1080 x 25 frame/s interlace (1080i50)

### ATSC

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=16)\]

The ATSC A/53 standard used in the United States, uses MPEG-2 video at the Main Profile @ High Level (MP@HL), with additional restrictions such as the maximum bitrate of 19.39 Mbit/s for broadcast television and 38.8 Mbit/s for cable television, 4:2:0 [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling) format, and mandatory colorimetry information.

ATSC allows the following video resolutions, aspect ratios, and frame/field rates:

- 1920 × 1080 pixel (16:9, square pixels), at 30p, 29.97p, 24p, 23.976p, 60i, 59.94i.
- 1280 × 720 pixel (16:9, square pixels), at 60p, 59.94p, 30p, 29.97p, 24p, or 23.976p
- 704 × 480 pixel (4:3 or 16:9, non-square pixels), at 60p, 59.94p, 30p, 29.97p, 24p, 23.976p, 60i, or 59.94i
- 640 × 480 pixel (4:3, square pixels), at 60p, 59.94p, 30p, 29.97p, 24p, 23.976p, 60i, or 59.94i

ATSC standard A/63 defines additional resolutions and aspect rates for 50 Hz (PAL) signal.

The ATSC specification and MPEG-2 allow the use of progressive frames, even within an interlaced video sequence. For example, a station that transmits 1080i60 video sequence can use a coding method where those 60 fields are coded with 24 progressive frames and metadata instructs the decoder to interlace them and perform 3:2 pulldown before display. This allows broadcasters to switch between 60 Hz interlaced (news, soap operas) and 24 Hz progressive (prime-time) content without ending the MPEG-2 sequence and introducing several seconds of delay as the TV switches formats. This is the reason why 1080p30 and 1080p24 sequences allowed by the ATSC specification are not used in practice.

The 1080-line formats are encoded with 1920 × 1088 pixel luma matrices and 960 × 540 chroma matrices, but the last 8 lines are discarded by the MPEG-2 decoding and display process.

ATSC A/72 is the newest revision of ATSC standards for digital television, which allows the use of H.264/AVC video coding format and 1080p60 signal.

MPEG-2 audio was a contender for the ATSC standard during the [DTV](https://en.wikipedia.org/wiki/Digital_Television) "[Grand Alliance](<https://en.wikipedia.org/wiki/Grand_Alliance_(HDTV)>)" shootout, but lost out to [Dolby AC-3](https://en.wikipedia.org/wiki/Dolby_AC-3).

### ISDB-T

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=17)\]

Technical features of MPEG-2 in ATSC are also valid for [ISDB-T](https://en.wikipedia.org/wiki/ISDB-T), except that in the main TS has aggregated a second program for mobile devices compressed in [MPEG-4](https://en.wikipedia.org/wiki/MPEG-4) H.264 AVC for video and [AAC](https://en.wikipedia.org/wiki/Advanced_Audio_Coding)-LC for audio, mainly known as [1seg](https://en.wikipedia.org/wiki/1seg).

### Blu-ray

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=18)\]

MPEG-2 is one of the three supported video coding formats supported by Blu-ray Disc. Early Blu-ray releases typically used MPEG-2 video, but recent releases are almost always in  [H.264](https://en.wikipedia.org/wiki/H.264/MPEG-4_AVC) or occasionally [VC-1](https://en.wikipedia.org/wiki/VC-1). Only MPEG-2 video (MPEG-2 part 2) is supported, Blu-ray does not support MPEG-2 audio (parts 3 and 7). Additionally, the container format used on Blu-ray discs is an MPEG-2 transport stream, regardless of which audio and video codecs are used.

## Patent pool

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=19)\]

As of January 3, 2024, MPEG-2 [patents](https://en.wikipedia.org/wiki/Patent) have [expired](https://en.wikipedia.org/wiki/Term_of_patent) worldwide, with the exception of only Malaysia, where the last patent is expected to expire in 2035.<sup>[\[29\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-31)</sup> The last US patent expired on February 23, 2018.[\[30\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-PatentList-32)[\[31\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-33)

[MPEG LA](https://en.wikipedia.org/wiki/MPEG_LA), a private patent licensing organization, had acquired rights from over 20 corporations and one university to license a [patent pool](https://en.wikipedia.org/wiki/Patent_pool) of approximately 640 worldwide patents, which it claimed were "essential" to use of MPEG-2 technology. The patent holders included [Sony](https://en.wikipedia.org/wiki/Sony), [Mitsubishi Electric](https://en.wikipedia.org/wiki/Mitsubishi_Electric), [Fujitsu](https://en.wikipedia.org/wiki/Fujitsu), [Panasonic](https://en.wikipedia.org/wiki/Panasonic), [Scientific Atlanta](https://en.wikipedia.org/wiki/Scientific_Atlanta), [Columbia University](https://en.wikipedia.org/wiki/Columbia_University), [Philips](https://en.wikipedia.org/wiki/Philips), [General Instrument](https://en.wikipedia.org/wiki/General_Instrument), [Canon](https://en.wikipedia.org/wiki/Canon_Inc.), [Hitachi](https://en.wikipedia.org/wiki/Hitachi), [JVC Kenwood](https://en.wikipedia.org/wiki/JVC_Kenwood), [LG Electronics](https://en.wikipedia.org/wiki/LG_Electronics), [NTT](https://en.wikipedia.org/wiki/Nippon_Telegraph_and_Telephone), [Samsung](https://en.wikipedia.org/wiki/Samsung), [Sanyo](https://en.wikipedia.org/wiki/Sanyo), [Sharp](https://en.wikipedia.org/wiki/Sharp_Corporation) and [Toshiba](https://en.wikipedia.org/wiki/Toshiba).[\[32\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-34)<sup>[\[33\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-35)</sup> Where [Software patentability](https://en.wikipedia.org/wiki/Software_patent) is upheld and patents have not expired (only Malaysia), the use of MPEG-2 requires the payment of licensing fees to the patent holders. Other patents were licensed by Audio MPEG, Inc.<sup>[\[34\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-36)</sup> The development of the standard itself took less time than the patent negotiations.<sup>[\[35\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-37)</sup> Patent pooling between essential and peripheral patent holders in the MPEG-2 pool was the subject of a study by the University of Wisconsin.[\[36\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-38)

According to the MPEG-2 licensing agreement **any** use of MPEG-2 technology in countries with active patents (Malaysia) is subject to [royalties](https://en.wikipedia.org/wiki/Royalties).<sup>[\[37\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolLicense-39)</sup> MPEG-2 encoders and decoders are subject to $0.35 per unit.<sup>[\[37\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolLicense-39)</sup> Also, any packaged medium (DVDs/Data Streams) is subject to licence fees according to length of recording/broadcast. The royalties were previously priced higher but were lowered at several points, most recently on January 1, 2018.<sup>[\[37\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolLicense-39)</sup> 
An earlier criticism of the MPEG-2 patent pool was that even though the number of patents had decreased from 1,048 to 416 by June 2013 the license fee had not decreased with the expiration rate of MPEG-2 patents.[\[38\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolMay2013Business-40)[\[39\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolJanuary2013Forbes-41)[\[40\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-MPEG2PatentPoolJanuary2013FoxNews-42)

### Patent holders

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=20)\]

The following organizations have held patents for MPEG-2, as listed at [MPEG LA](https://en.wikipedia.org/wiki/MPEG_LA). See also [List of United States MPEG-2 patents](https://en.wikipedia.org/wiki/List_of_United_States_MPEG-2_patents).

| Organization | Patents <sup>[\[27\]](http://en.wikipedia.org/wiki/MPEG-2#cite_note-mpegla-27)</sup> | 
|---|---|
| [Sony](https://en.wikipedia.org/wiki/Sony) | 311 | 
| [Thomson](https://en.wikipedia.org/wiki/Technicolor_Group) Licensing | 198 | 
| [Mitsubishi Electric](https://en.wikipedia.org/wiki/Mitsubishi_Electric) | 119 | 
| [Philips](https://en.wikipedia.org/wiki/Philips) | 99 | 
| [GE](https://en.wikipedia.org/wiki/General_Electric) Technology Development, Inc. | 75 | 
| [Panasonic Corporation](https://en.wikipedia.org/wiki/Panasonic_Corporation) | 55 | 
| CIF Licensing, LLC | 44 | 
| [JVC Kenwood](https://en.wikipedia.org/wiki/JVC_Kenwood) | 39 | 
| [Samsung Electronics](https://en.wikipedia.org/wiki/Samsung_Electronics) | 38 | 
| Alcatel Lucent (including Multimedia Patent Trust) | 33 | 
| Cisco Technology, Inc. | 13 | 
| [Toshiba Corporation](https://en.wikipedia.org/wiki/Toshiba_Corporation) | 9 | 
| [Columbia University](https://en.wikipedia.org/wiki/Columbia_University) | 9 | 
| [LG Electronics](https://en.wikipedia.org/wiki/LG_Electronics) | 8 | 
| [Hitachi](https://en.wikipedia.org/wiki/Hitachi) | 7 | 
| [Orange S.A.](https://en.wikipedia.org/wiki/Orange_S.A.) | 7 | 
| [Fujitsu](https://en.wikipedia.org/wiki/Fujitsu) | 6 | 
| [Robert Bosch GmbH](https://en.wikipedia.org/wiki/Robert_Bosch_GmbH) | 5 | 
| [General Instrument](https://en.wikipedia.org/wiki/General_Instrument) | 4 | 
| [British Telecommunications](https://en.wikipedia.org/wiki/British_Telecommunications) | 3 | 
| [Canon Inc.](https://en.wikipedia.org/wiki/Canon_Inc.) | 2 | 
| [KDDI Corporation](https://en.wikipedia.org/wiki/KDDI_Corporation) | 2 | 
| [Nippon Telegraph and Telephone](https://en.wikipedia.org/wiki/Nippon_Telegraph_and_Telephone) (NTT) | 2 | 
| ARRIS Technology, Inc. | 2 | 
| [Sanyo Electric](https://en.wikipedia.org/wiki/Sanyo_Electric) | 1 | 
| [Sharp Corporation](https://en.wikipedia.org/wiki/Sharp_Corporation) | 1 | 
| [Hewlett-Packard](https://en.wikipedia.org/wiki/Hewlett-Packard) Enterprise Company | 1 | 

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=21)\]

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=22)\]

1. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-1) ["ISO/IEC 13818-1:2000 - Information technology -- Generic coding of moving pictures and associated audio information: Systems"](http://www.iso.org/iso/en/CatalogueDetailPage.CatalogueDetail?CSNUMBER=31537). *www.iso.org*. [Archived](https://web.archive.org/web/20070520030715/http://www.iso.org/iso/en/CatalogueDetailPage.CatalogueDetail?CSNUMBER=31537) from the original on 20 May 2007. Retrieved 4 May 2018.
2. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-H.222.0_2-0) ITU-T. ["H.222.0 : Information technology - Generic coding of moving pictures and associated audio information: Systems"](http://www.itu.int/rec/T-REC-H.222.0). [Archived](https://web.archive.org/web/20120903192809/http://www.itu.int/rec/T-REC-H.222.0) from the original on 2012-09-03. Retrieved 2010-06-03.
3. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-3) ITU-T (May 2006). ["H.222.0 Summary"](https://web.archive.org/web/20110519041216/http://www.itu.int/dms_pubrec/itu-t/rec/h/T-REC-H.222.0-200605-I!!SUM-HTM-E.htm). Archived from [the original](http://www.itu.int/dms_pubrec/itu-t/rec/h/T-REC-H.222.0-200605-I!!SUM-HTM-E.htm) on 2011-05-19. Retrieved 2010-06-03.
4. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-4) [SMPTE Registration Authority, LLC - registration authority for MPEG-2 format identifiers](http://smpte-ra.org/mpegreg/mpeg.html) [Archived](https://web.archive.org/web/20100128120057/http://www.smpte-ra.org/mpegreg/mpeg.html) 2010-01-28 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) Retrieved on 2009-07-06
5. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-5) ["MPEG Standards- Know what video format to choose"](https://www.captioningstar.com/blog/mpeg-standards-know-what-video-format-to-choose-mpeg-2-or-mpeg-4/,%20https://www.captioningstar.com/blog/mpeg-standards-know-what-video-format-to-choose-mpeg-2-or-mpeg-4/). 2022-07-21. Retrieved 2024-06-28.
6. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-audio_6-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-audio_6-1) D. Thom, H. Purnhagen, and the MPEG Audio Subgroup (October 1998). ["MPEG Audio FAQ Version 9 - MPEG Audio"](http://mpeg.chiariglione.org/faq/audio.htm). [Archived](https://web.archive.org/web/20110807233226/http://mpeg.chiariglione.org/faq/audio.htm) from the original on 2011-08-07. Retrieved 2009-10-31.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
7. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-2-layer-1-2_7-0) Werner Oomen; Leon van de Kerkhof. ["MPEG-2 Audio Layer I/II"](http://mpeg.chiariglione.org/technologies/mpeg-2/mp02-aud/index.htm). chiariglione.org. [Archived](https://web.archive.org/web/20100430183150/http://mpeg.chiariglione.org/technologies/mpeg-2/mp02-aud/index.htm) from the original on 2010-04-30. Retrieved 2009-12-29.
8. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-audio-faq-bc_8-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-audio-faq-bc_8-1) ISO (October 1998). ["MPEG Audio FAQ Version 9 - MPEG-1 and MPEG-2 BC"](http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm). ISO. [Archived](https://web.archive.org/web/20100218081343/http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm) from the original on 2010-02-18. Retrieved 2009-10-28.
9. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-bc_9-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-bc_9-1) MPEG.ORG. ["AAC"](https://web.archive.org/web/20070831110756/http://www.mpeg.org/MPEG/audio/aac.html). Archived from [the original](http://www.mpeg.org/MPEG/audio/aac.html) on 2007-08-31. Retrieved 2009-10-28.
10. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-iso13818-7-2006-pdf_10-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-iso13818-7-2006-pdf_10-1) ISO (2006-01-15), [*ISO/IEC 13818-7, Fourth edition, Part 7 - Advanced Audio Coding (AAC)*](http://webstore.iec.ch/preview/info_isoiec13818-7%7Bed4.0%7Den.pdf) (PDF), [archived](https://web.archive.org/web/20090306055335/http://webstore.iec.ch/preview/info_isoiec13818-7%7Bed4.0%7Den.pdf) (PDF) from the original on 2009-03-06, retrieved 2009-10-28
11. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-iso13818-7-2004-pdf_11-0) ISO (2004-10-15), [*ISO/IEC 13818-7, Third edition, Part 7 - Advanced Audio Coding (AAC)*](https://web.archive.org/web/20110713115817/http://jongyeob.com/moniwiki/pds/upload/13818-7.pdf) (PDF), archived from [the original](http://jongyeob.com/moniwiki/pds/upload/13818-7.pdf) (PDF) on 2011-07-13, retrieved 2009-10-19
12. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-12) Predrag Supurovic, [MPEG Audio Frame Header](https://www.datavoyage.com/mpgscript/mpeghdr.htm), Retrieved on 2009-07-11
13. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpeg-audio-florence_13-0) ISO (March 1996). ["Florence Press Release"](https://web.archive.org/web/20100408061828/http://mpeg.chiariglione.org/meetings/firenze/prfloren.htm). ISO. Archived from [the original](http://mpeg.chiariglione.org/meetings/firenze/prfloren.htm) on 2010-04-08. Retrieved 2009-10-28.
14. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-14) MPEG. ["MPEG standards"](http://mpeg.chiariglione.org/standards). chiariglione.org. [Archived](https://web.archive.org/web/20140721125033/http://mpeg.chiariglione.org/standards) from the original on 2014-07-21. Retrieved 2014-07-24.
15. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-jtc1-sc29_15-0) ISO. ["ISO/IEC JTC 1/SC 29 - Coding of audio, picture, multimedia and hypermedia information"](https://www.iso.org/committee/45316/x/catalogue/). [Archived](https://web.archive.org/web/20170830193514/https://www.iso.org/committee/45316/x/catalogue/) from the original on 2017-08-30. Retrieved 2017-08-30.
16. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-16) ISO. ["ISO/IEC 13818-4:2004/Amd 3:2009, Level for 1080@50p/60p conformance testing"](https://www.iso.org/standard/51747.html). [Archived](https://web.archive.org/web/20170830191737/https://www.iso.org/standard/51747.html) from the original on 2017-08-30. Retrieved 2017-08-30.
17. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-17) ISO. ["ISO/IEC 13818-6:1998/Amd 3:2001, Transport buffer model in support of synchronized user-to-network download protocol"](https://www.iso.org/standard/34609.html). [Archived](https://web.archive.org/web/20170830195029/https://www.iso.org/standard/34609.html) from the original on 2017-08-30. Retrieved 2017-08-30.
18. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-18) MPEG (1997-02-21). ["DSM-CC FAQ Version 1.0"](http://mpeg.chiariglione.org/faq/mp2-dsm/mp2-dsm.htm). MPEG. [Archived](https://web.archive.org/web/20100511044831/http://mpeg.chiariglione.org/faq/mp2-dsm/mp2-dsm.htm) from the original on 2010-05-11. Retrieved 2010-08-01.
19. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-19) IEEE (1996). ["An Introduction to Digital Storage Media - Command and Control (DSM-CC)"](http://mpeg.chiariglione.org/technologies/mpeg-2/mp02-dsm/dsmcc/dsmcc.htm). MPEG. [Archived](https://web.archive.org/web/20100520160717/http://mpeg.chiariglione.org/technologies/mpeg-2/mp02-dsm/dsmcc/dsmcc.htm) from the original on 2010-05-20. Retrieved 2010-08-01.
20. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-20) ISO. ["ISO/IEC 13818-7:2006/Amd 1:2007, Transport of MPEG Surround in AAC"](https://www.iso.org/standard/45507.html). [Archived](https://web.archive.org/web/20170830195122/https://www.iso.org/standard/45507.html) from the original on 2017-08-30. Retrieved 2017-08-30.
21. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-21) chiariglione.org (2010-02-04). ["Riding the Media Bits, The development of MPEG-2 - Part A"](https://web.archive.org/web/20111101083247/http://ride.chiariglione.org/MP2_development_part_A.php). Archived from [the original](http://ride.chiariglione.org/MP2_development_part_A.php) on 2011-11-01. Retrieved 2010-02-09.
22. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-22) Van der Meer, Jan (2014). [*Fundamentals and Evolution of MPEG-2 Systems: Paving the MPEG Road*](https://books.google.com/books?id=vwUrAwAAQBAJ&q=%22mpeg-2+part+8%22&pg=PT49). John Wiley & Sons. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [9781118875940](https://en.wikipedia.org/wiki/Special:BookSources/9781118875940).
23. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-23) ["MPEG Intellectual Property Management and Protection"](http://mpeg.chiariglione.org/technologies/general/mp-drm/index.htm). MPEG. April 2009. [Archived](https://web.archive.org/web/20100430183145/http://mpeg.chiariglione.org/technologies/general/mp-drm/index.htm) from the original on 2010-04-30. Retrieved 2010-08-01.
24. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-24) [*IPMP in MPEG – W3C DRM workshop 22/23 January 2001*](http://www.w3.org/2000/12/drm-ws/pp/mpeg-koenen.ppt) (PPT), [archived](https://web.archive.org/web/20120716224215/http://www.w3.org/2000/12/drm-ws/pp/mpeg-koenen.ppt) from the original on 16 July 2012, retrieved 2010-08-01
25. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-25) ISO. ["ISO/IEC 23001-3:2008, Information technology -- MPEG systems technologies -- Part 3: XML IPMP messages"](https://www.iso.org/standard/46387.html). [Archived](https://web.archive.org/web/20170830193639/https://www.iso.org/standard/46387.html) from the original on 2017-08-30. Retrieved 2009-10-29.
26. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-26) ["Sakae Okubo"](http://www.itu.int/ITU-T/worksem/hnhs/cvs/hnhs_0604_s7p0_sokubo_cv.doc). [ITU](https://en.wikipedia.org/wiki/ITU). [Archived](https://web.archive.org/web/20050302032129/http://www.itu.int/ITU-T/worksem/hnhs/cvs/hnhs_0604_s7p0_sokubo_cv.doc) from the original on 2005-03-02. Retrieved 2017-01-27.
27. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpegla_27-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-mpegla_27-1) ["MPEG-2 Patent List"](https://web.archive.org/web/20210308110701/https://www.mpegla.com/wp-content/uploads/m2-att1.pdf) (PDF). *[MPEG LA](https://en.wikipedia.org/wiki/MPEG_LA)*. Archived from [the original](https://www.mpegla.com/wp-content/uploads/m2-att1.pdf) (PDF) on 8 March 2021. Retrieved 7 July 2019.
28. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-hynix90s_28-0) ["History: 1990s"](https://web.archive.org/web/20210205032928/https://www.skhynix.com/eng/about/history1990.jsp). *[SK Hynix](https://en.wikipedia.org/wiki/SK_Hynix)*. Archived from [the original](https://www.skhynix.com/eng/about/history1990.jsp) on 5 February 2021. Retrieved 6 July 2019.
29. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-31) ["3 Malaysia MPEG-2 Patents left"](https://bryanquigley.com/pages/mpeg2-patent-tracker.html). *Bryan Quigley*. 2024-01-03.
30. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-PatentList_32-0) ["MPEG-2 Attachment 1"](https://www.mpegla.com/wp-content/uploads/m2-att1.pdf) (PDF). *MPEG LA*. [Archived](https://web.archive.org/web/20190529164140/https://www.mpegla.com/wp-content/uploads/m2-att1.pdf) (PDF) from the original on 29 May 2019. Retrieved 29 May 2019.
31. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-33) Richard Chirgwin (15 February 2018). ["Waddawewant? Free video codecs! When dowe .. oh, look, the last MPEG-2 patent expired!"](https://www.theregister.com/2018/02/15/world_farewells_the_last_mpeg2_patent/). *The Register*. [Archived](https://web.archive.org/web/20180215143836/https://www.theregister.co.uk/2018/02/15/world_farewells_the_last_mpeg2_patent/) from the original on 15 February 2018.
32. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-34) ["MPEG-2 Patent Portfolio License Program"](https://www.mpegla.com/programs/mpeg-2/). *MPEG LA*. [Archived](https://web.archive.org/web/20190529164538/https://www.mpegla.com/programs/mpeg-2/) from the original on 29 May 2019. Retrieved 29 May 2019.
33. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-35) ["audioMPEG.com - - - US Patents"](http://www.audiompeg.com/us_patents.asp). 18 March 2004. Retrieved 4 May 2018.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))
34. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-36) ["Sisvel - We protect ideas - Home"](http://www.audiompeg.com/).`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service))
35. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-37) ["Audio/Video - GNU Project - Free-Software Foundation"](https://audio-video.gnu.org/audio/#TO2005). [Archived](http://archive.wikiwix.com/cache/20121224160712/http://audio-video.gnu.org/audio/#CALG) from the original on 2012-12-24.
36. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-38) Quint, Dan; Amit Gandhi. ["Economics of Patent Pools When Some (but not all) Patents are Essential"](https://web.archive.org/web/20100710024425/http://siepr.stanford.edu/publicationsprofile/163). *Working Paper*. Archived from [the original](http://siepr.stanford.edu/publicationsprofile/163) on 2010-07-10. Retrieved 2009-10-11.
37. [1](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolLicense_39-0) [2](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolLicense_39-1) [3](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolLicense_39-2) ["MPEG-2 License Agreement"](https://www.mpegla.com/programs/mpeg-2/license-agreement/). MPEG LA. [Archived](https://web.archive.org/web/20190529164747/https://www.mpegla.com/programs/mpeg-2/license-agreement/) from the original on 29 May 2019. Retrieved 29 May 2019.
38. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolMay2013Business_40-0) ["Patent Pools May Create Anticompetitive Effects, New Report Finds"](http://www.businesswire.com/news/home/20130509005972/en/Patent-Pools-Create-Anticompetitive-Effects-Report-Finds). [Business Wire](https://en.wikipedia.org/wiki/Business_Wire). 2013-05-09. [Archived](https://web.archive.org/web/20140820224617/http://www.businesswire.com/news/home/20130509005972/en/Patent-Pools-Create-Anticompetitive-Effects-Report-Finds) from the original on 2014-08-20. Retrieved 2013-06-06.
39. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolJanuary2013Forbes_41-0) Bret Swanson (2013-04-30). ["MPEG-LA Shows Need to Rebuild IP Foundations"](https://www.forbes.com/sites/bretswanson/2013/04/30/mpeg-la-shows-need-to-rebuild-ip-foundations/). *[Forbes](https://en.wikipedia.org/wiki/Forbes)*. [Archived](https://web.archive.org/web/20130430144859/http://www.forbes.com/sites/bretswanson/2013/04/30/mpeg-la-shows-need-to-rebuild-ip-foundations/) from the original on 2013-04-30. Retrieved 2013-05-19.
40. [↑](http://en.wikipedia.org/wiki/MPEG-2#cite_ref-MPEG2PatentPoolJanuary2013FoxNews_42-0) Steve Forbes (2013-03-18). ["America's patent system is all wrong for today's high-tech world"](https://www.foxnews.com/opinion/americas-patent-system-is-all-wrong-for-todays-high-tech-world/). [Fox News Channel](https://en.wikipedia.org/wiki/Fox_News_Channel). [Archived](https://web.archive.org/web/20130616102104/http://www.foxnews.com/opinion/2013/03/18/america-patent-system-is-all-wrong-for-todays-high-tech-world/) from the original on 2013-06-16. Retrieved 2013-06-05.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-2&action=edit&section=23)\]

- [A Beginners Guide for MPEG-2 Standard](https://web.archive.org/web/20130605084043/http://www.iem.thm.de/telekom-labor/zinke/mk/mpeg2beg/beginnzi.htm)
- [MPEG-2 Overview](https://web.archive.org/web/20071023065124/http://erg.abdn.ac.uk/research/future-net/digital-video/mpeg2.html) (figures are lost)
- [MPEG-2 video compression](https://www.bbc.co.uk/rd/pubs/papers/paper_14/paper_14.shtml) [Archived](https://web.archive.org/web/20060902044211/http://www.bbc.co.uk/rd/pubs/papers/paper_14/paper_14.shtml) 2006-09-02 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [MIT 6.344](http://web.mit.edu/afs/athena/course/6/6.344/www/Video/teaching_MIT6344.html) [Archived](https://web.archive.org/web/20051105014305/http://web.mit.edu/afs/athena/course/6/6.344/www/Video/teaching_MIT6344.html) 2005-11-05 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) - Slides from lectures on video compression at MIT.
- [A Discrete Cosine Transform tutorial](http://www.egr.msu.edu/waves/people/Ali_files/DCT_TR802.pdf) [Archived](https://web.archive.org/web/20080528022050/http://www.egr.msu.edu/waves/people/Ali_files/DCT_TR802.pdf) 2008-05-28 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [IPTV MPEG and Quality of Experience Testing](https://web.archive.org/web/20080309044041/http://www.shenick.com/pdfs/Testing_MPEG_IPTV_VOD_QOE.pdf)
- [OpenIPMP: Open Source DRM Project for MPEG-2](https://sourceforge.net/projects/openipmp/)
- [ISO/IEC 13818](http://www.iso.org/iso/en/CatalogueDetailPage.CatalogueDetail?CSNUMBER=31537) - MPEG-2 at the ISO Store
- [MPEG](https://web.archive.org/web/20111206012523/http://mpeg.chiariglione.org/mpeg_books.php) - A list of MPEG reference books
- [Recommended Practice: Guide to the Use of the ATSC Digital Television Standard, including Corrigendum No. 1](https://www.atsc.org/wp-content/uploads/2015/03/a_54a_with_corr_1.pdf)
