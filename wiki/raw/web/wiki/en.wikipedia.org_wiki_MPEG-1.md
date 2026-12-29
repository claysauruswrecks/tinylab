---
source_url: http://en.wikipedia.org/wiki/MPEG-1
ingested: 2026-12-28
kind: web-capture
title: "MPEG-1"
sha256: 39c1d4c92d4a44c4b1107e854f651eeb646e01375269fe62963ac3cf8d419fc3
---
# MPEG-1

| Moving Picture Experts Group Phase 1 (MPEG-1) |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | .mpeg, .mpg, .mpe, .mp1, .mp2, .mp3, .m1v, .m1a, .m2a, .m2v, .mpa. | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) | audio/mpeg, video/mpeg | 
| Developed by | [MPEG](https://en.wikipedia.org/wiki/MPEG) (part of [ISO/IEC JTC 1](https://en.wikipedia.org/wiki/ISO/IEC_JTC_1)) | 
| Initial release | 6 December 1991 <sup>[\[1\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-11172-draft-cite-1)</sup> | 
| [Latest release](https://en.wikipedia.org/wiki/Software_release_life_cycle) | ISO/IEC TR 11172-5:1998 October 1998 | 
| Type of format | audio, video, container | 
| Extended from | [JPEG](https://en.wikipedia.org/wiki/JPEG), [H.261](https://en.wikipedia.org/wiki/H.261) | 
| Extended to | [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) | 
| [Standard](https://en.wikipedia.org/wiki/International_standard) | [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission) 11172 | 
| [Open format](https://en.wikipedia.org/wiki/Open_file_format)? | Yes | 
| [Free format](https://en.wikipedia.org/wiki/Open_standard#Comparison_of_definitions)? | Yes | 

**MPEG-1** is a [standard](https://en.wikipedia.org/wiki/Technical_standard) for [lossy](https://en.wikipedia.org/wiki/Lossy) compression of [video](https://en.wikipedia.org/wiki/Video) and [audio](https://en.wikipedia.org/wiki/Audio_frequency). It is designed to compress [VHS](https://en.wikipedia.org/wiki/VHS)-quality raw digital video and CD audio down to about 1.5 Mbit/s (26:1 and 6:1 compression ratios respectively)<sup>[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)</sup> without excessive quality loss, making [video CDs](https://en.wikipedia.org/wiki/Video_CD), digital [cable](https://en.wikipedia.org/wiki/Cable_television)/[satellite](https://en.wikipedia.org/wiki/Satellite_television) TV and [digital audio broadcasting](https://en.wikipedia.org/wiki/Digital_audio_broadcasting) (DAB) practical.[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)[\[4\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-kurihama89-4)

MPEG-1 has become a widely compatible lossy audio/video format, and is used in a large number of products and technologies. Perhaps the best-known part of the MPEG-1 standard is the first version of the [MP3](https://en.wikipedia.org/wiki/MP3) audio format it introduced.

The MPEG-1 standard is published as **[ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission) 11172**, titled *Information technology—Coding of moving pictures and associated audio for digital storage media at up to about 1.5 Mbit/s*.

The standard consists of the following five *Parts*:[\[5\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-jtc1-sc29-5)[\[6\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-part1-6)[\[7\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-achievemnts-7)[\[8\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-terms-of-reference-8)[\[9\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-standards-9)

1. Systems (defining a format for [storage and synchronization of video, audio, and other data together](https://en.wikipedia.org/wiki/Muxing) in a single file—later dubbed the [MPEG program stream](https://en.wikipedia.org/wiki/MPEG_program_stream) to distinguish it from the [MPEG transport stream](https://en.wikipedia.org/wiki/MPEG_transport_stream) format introduced as an alternative in [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2)).
2. Video (compressed video content)
3. Audio (compressed audio content), including [MP3](https://en.wikipedia.org/wiki/MP3) and [MP2](https://en.wikipedia.org/wiki/MPEG-1_Audio_Layer_II)
4. Conformance testing (testing the correctness of implementations of the standard)
5. Reference software (example software showing how to encode and decode according to the standard)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=1)\]

The predecessor of MPEG-1 for video coding was the [H.261](https://en.wikipedia.org/wiki/H.261) standard produced by the [CCITT](https://en.wikipedia.org/wiki/CCITT) (now known as the [ITU-T](https://en.wikipedia.org/wiki/ITU-T)). The basic architecture established in H.261 was the [motion-compensated](https://en.wikipedia.org/wiki/Motion_compensation) [DCT](https://en.wikipedia.org/wiki/Discrete_cosine_transform) hybrid video coding structure.[\[10\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Lea-10)<sup>[\[11\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-ITU-11)</sup> It uses [macroblocks](https://en.wikipedia.org/wiki/Macroblocks) of size 16×16 with block-based [motion estimation](https://en.wikipedia.org/wiki/Motion_estimation) in the encoder and [motion compensation](https://en.wikipedia.org/wiki/Motion_compensation) using encoder-selected [motion vectors](https://en.wikipedia.org/wiki/Motion_vector) in the decoder, with residual difference coding using a [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) (DCT) of size 8×8, scalar [quantization](<https://en.wikipedia.org/wiki/Quantization_(signal_processing)>), and variable-length codes (like [Huffman codes](https://en.wikipedia.org/wiki/Huffman_code)) for [entropy coding](https://en.wikipedia.org/wiki/Entropy_coding).<sup>[\[12\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Ghanbari-12)</sup> H.261 was the first practical video coding standard, and all of its described design elements were also used in MPEG-1.[\[13\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-history-13)

Modeled on the successful collaborative approach and the compression technologies developed by the [Joint Photographic Experts Group](https://en.wikipedia.org/wiki/Joint_Photographic_Experts_Group) and [CCITT](https://en.wikipedia.org/wiki/CCITT)'s Experts Group on Telephony (creators of the [JPEG](https://en.wikipedia.org/wiki/JPEG) image compression standard and the H.261 standard for [video conferencing](https://en.wikipedia.org/wiki/Video_conferencing) respectively), the [Moving Picture Experts Group](https://en.wikipedia.org/wiki/Moving_Picture_Experts_Group) (MPEG) working group was established in January 1988, by the initiative of [Hiroshi Yasuda](https://en.wikipedia.org/wiki/Hiroshi_Yasuda) ([Nippon Telegraph and Telephone](https://en.wikipedia.org/wiki/Nippon_Telegraph_and_Telephone)) and [Leonardo Chiariglione](https://en.wikipedia.org/wiki/Leonardo_Chiariglione) ([CSELT](https://en.wikipedia.org/wiki/CSELT)).<sup>[\[14\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-14)</sup> MPEG was formed to address the need for [standard](https://en.wikipedia.org/wiki/Technical_standard) video and audio formats, and to build on H.261 to get better quality through the use of somewhat more complex encoding methods (e.g., supporting higher precision for motion vectors).[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)[\[15\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-deadlink-15)[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

Development of the MPEG-1 standard began in May 1988. Fourteen video and fourteen [audio codec](https://en.wikipedia.org/wiki/Audio_codec) proposals were submitted by individual companies and institutions for evaluation. The codecs were extensively tested for [computational complexity](https://en.wikipedia.org/wiki/Computational_complexity_theory) and [subjective](https://en.wikipedia.org/wiki/Subjectivity) (human perceived) quality, at data rates of 1.5 Mbit/s. This specific bitrate was chosen for transmission over [T-1](https://en.wikipedia.org/wiki/Digital_Signal_1)/[E-1](https://en.wikipedia.org/wiki/E-carrier) lines and as the approximate data rate of [audio CDs](<https://en.wikipedia.org/wiki/Red_Book_(audio_CD_standard)>).<sup>[\[17\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-opensource-17)</sup> The codecs that excelled in this testing were utilized as the basis for the standard and refined further, with additional features and other improvements being incorporated in the process.[\[18\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-santa_clara90-18)

After 20 meetings of the full group in various cities around the world, and 4½ years of development and testing, the final standard (for parts 1–3) was approved in early November 1992 and published a few months later.<sup>[\[19\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_meetings-19)</sup> The reported completion date of the MPEG-1 standard varies greatly: a largely complete draft standard was produced in September 1990, and from that point on, only minor changes were introduced.<sup>[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)</sup> The draft standard was publicly available for purchase.<sup>[\[20\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faq_draft-20)</sup> The standard was finished with the 6 November 1992 meeting.<sup>[\[21\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-21)</sup> The Berkeley Plateau Multimedia Research Group developed an MPEG-1 decoder in November 1992.<sup>[\[22\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-22)</sup> In July 1990, before the first draft of the MPEG-1 standard had even been written, work began on a second standard, [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2),<sup>[\[23\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_achievements-23)</sup> intended to extend MPEG-1 technology to provide full broadcast-quality video (as per [CCIR 601](https://en.wikipedia.org/wiki/CCIR_601)) at high bitrates (3–15 Mbit/s) and support for [interlaced](https://en.wikipedia.org/wiki/Interlaced) video.<sup>[\[24\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-london92-24)</sup> Due in part to the similarity between the two codecs, the MPEG-2 standard includes full backwards compatibility with MPEG-1 video, so any MPEG-2 decoder can play MPEG-1 videos.[\[25\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-sydney93-25)

Notably, the MPEG-1 standard very strictly defines the [bitstream](https://en.wikipedia.org/wiki/Bitstream), and decoder function, but does not define how MPEG-1 encoding is to be performed, although a reference implementation is provided in ISO/IEC-11172-5.<sup>[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)</sup> This means that MPEG-1 [coding efficiency](https://en.wikipedia.org/wiki/Data_compression) can drastically vary depending on the encoder used, and generally means that newer encoders perform significantly better than their predecessors.<sup>[\[26\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs2-26)</sup> The first three parts (Systems, Video and Audio) of ISO/IEC 11172 were published in August 1993.[\[27\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-27)

| MPEG-1 Parts \[9\] \[28\] |  |  |  |  |  | 
|---|---|---|---|---|---|
| Part | Number | First public release date (first edition) | latest correction | Title | Description | 
|---|---|---|---|---|---|
| Part 1 | [ISO/IEC 11172-1](https://www.iso.org/standard/19180.html) [Archived](https://web.archive.org/web/20170830194543/https://www.iso.org/standard/19180.html) 2017-08-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) | 1993 | 1999 <sup>[\[29\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-29)</sup> | Systems |  | 
| Part 2 | [ISO/IEC 11172-2](https://www.iso.org/standard/22411.html) [Archived](https://web.archive.org/web/20170830194202/https://www.iso.org/standard/22411.html) 2017-08-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) | 1993 | 2006 <sup>[\[30\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-30)</sup> | Video |  | 
| Part 3 | [ISO/IEC 11172-3](https://www.iso.org/standard/22412.html) [Archived](https://web.archive.org/web/20170515194520/https://www.iso.org/standard/22412.html) 2017-05-15 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) | 1993 | 1996 <sup>[\[31\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-31)</sup> | Audio |  | 
| Part 4 | [ISO/IEC 11172-4](https://www.iso.org/standard/22691.html) [Archived](https://web.archive.org/web/20170830191730/https://www.iso.org/standard/22691.html) 2017-08-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) | 1995 | 2007 <sup>[\[32\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-32)</sup> | Compliance testing |  | 
| Part 5 | [ISO/IEC TR 11172-5](https://www.iso.org/standard/25029.html) [Archived](https://web.archive.org/web/20170830193748/https://www.iso.org/standard/25029.html) 2017-08-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) | 1998 | 2007 <sup>[\[33\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-33)</sup> | Software simulation |  | 

## Patents

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=2)\]

Due to its age, MPEG-1 is no longer covered by any essential patents and can thus be used without obtaining a licence or paying any fees.[\[34\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-video_resolution-34)[\[35\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-snazzizone-35)[\[36\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-36)[\[37\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-37)<sup>[\[38\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-38)</sup> The ISO patent database lists one patent for ISO 11172, US 4,472,747, which expired in 2003.<sup>[\[39\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-39)</sup> The near-complete draft of the MPEG-1 standard was publicly available as ISO CD 11172<sup>[\[20\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faq_draft-20)</sup> by December 6, 1991.<sup>[\[1\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-11172-draft-cite-1)</sup> Neither the July 2008 Kuro5hin article "Patent Status of MPEG-1, H.261 and MPEG-2",<sup>[\[40\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-40)</sup> nor an August 2008 thread on the gstreamer-devel<sup>[\[41\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-41)</sup> mailing list were able to list a single unexpired MPEG-1 Video and MPEG-1 Audio Layer I/II patent. A May 2009 discussion on the whatwg mailing list mentioned US 5,214,678 patent as possibly covering MPEG-1 Audio Layer II.<sup>[\[42\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-42)</sup> Filed in 1990 and published in 1993, this patent is now expired.[\[43\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-43)

A full MPEG-1 decoder and encoder, with "Layer III audio", could not be implemented royalty free since there were companies that required patent fees for implementations of MPEG-1 Audio Layer III, as discussed in the [MP3](https://en.wikipedia.org/wiki/MP3) article. All patents in the world connected to MP3 expired 30 December 2017, which makes this format totally free for use.<sup>[\[44\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-44)</sup> On 23 April 2017, [Fraunhofer IIS](https://en.wikipedia.org/wiki/Fraunhofer_IIS) stopped charging for Technicolor's MP3 licensing program for certain MP3 related patents and software.[\[45\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-45)

### Former patent holders

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=3)\]

The following corporations filed declarations with ISO saying they held patents for the MPEG-1 Video (ISO/IEC-11172-2) format, although all such patents have since expired.[\[46\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-46)

## Applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=4)\]

- Most popular [software](https://en.wikipedia.org/wiki/Software) for video playback includes MPEG-1 decoding, in addition to any other supported formats.
- The popularity of [MP3](https://en.wikipedia.org/wiki/MP3) audio has established a massive [installed base](https://en.wikipedia.org/wiki/Installed_base) of hardware that can play back MPEG-1 Audio (all three layers).
- "Virtually all [digital audio devices](https://en.wikipedia.org/wiki/Digital_audio_players)" can play back MPEG-1 Audio.<sup>[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)</sup> Many millions have been sold to-date.
- Before [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) became widespread, many digital satellite/cable TV services used MPEG-1 exclusively.<sup>[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)</sup><sup>[\[26\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs2-26)</sup>
- The widespread popularity of MPEG-2 with broadcasters means MPEG-1 is playable by most digital cable and satellite [set-top boxes](https://en.wikipedia.org/wiki/Set-top_box), and digital disc and tape players, due to backwards compatibility.
- MPEG-1 was used for full-screen video on [Green Book](<https://en.wikipedia.org/wiki/Green_Book_(CD-interactive_standard)>) [CD-i](https://en.wikipedia.org/wiki/CD-i)<sup>[\[48\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-48)</sup>, and on [Video CD](https://en.wikipedia.org/wiki/Video_CD) (VCD).
- The [Super Video CD](https://en.wikipedia.org/wiki/Super_Video_CD) standard, based on VCD, uses MPEG-1 audio exclusively, as well as MPEG-2 video.
- The [DVD-Video](https://en.wikipedia.org/wiki/DVD-Video) format uses MPEG-2 video primarily, but MPEG-1 support is explicitly defined in the standard.
- The DVD-Video standard originally required MPEG-1 Audio Layer II for PAL countries, but was changed to allow AC-3/[Dolby Digital](https://en.wikipedia.org/wiki/Dolby_Digital)-only discs. MPEG-1 Audio Layer II is still allowed on DVDs, although newer extensions to the format, like [MPEG Multichannel](https://en.wikipedia.org/wiki/MPEG_Multichannel), are rarely supported.
- Most DVD players also support Video CD and [MP3 CD](https://en.wikipedia.org/wiki/MP3_CD) playback, which use MPEG-1.
- The international [Digital Video Broadcasting](https://en.wikipedia.org/wiki/Digital_Video_Broadcasting) (DVB) standard primarily uses MPEG-1 Audio Layer II, and MPEG-2 video.
- The international [Digital Audio Broadcasting](https://en.wikipedia.org/wiki/Digital_Audio_Broadcasting) (DAB) standard uses MPEG-1 Audio Layer II exclusively, due to its especially high quality, modest decoder performance requirements, and tolerance of errors.
- The [Digital Compact Cassette](https://en.wikipedia.org/wiki/Digital_Compact_Cassette) uses PASC (Precision Adaptive Sub-band Coding) to encode its audio. PASC is an early version of MPEG-1 Audio Layer I with a fixed bit rate of 384 kilobits per second.

## Part 1: Systems

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=5)\]

Part 1 of the MPEG-1 standard covers *systems*, and is defined in ISO/IEC-11172-1.

MPEG-1 Systems specifies the logical layout and methods used to store the encoded audio, video, and other data into a standard bitstream, and to maintain synchronization between the different contents. This [file format](https://en.wikipedia.org/wiki/File_format) is specifically designed for storage on media, and transmission over [communication channels](https://en.wikipedia.org/wiki/Communication_channel), that are considered relatively reliable. Only limited error protection is defined by the standard, and small errors in the bitstream may cause noticeable defects.

This structure was later named an [MPEG program stream](https://en.wikipedia.org/wiki/MPEG_program_stream): "The MPEG-1 Systems design is essentially identical to the MPEG-2 Program Stream structure."<sup>[\[49\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_systems-49)</sup> This terminology is more popular, precise (differentiates it from an [MPEG transport stream](https://en.wikipedia.org/wiki/MPEG_transport_stream)) and will be used here.

### Elementary streams, packets, and clock references

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=6)\]

- Elementary Streams (ES) are the raw bitstreams of MPEG-1 audio and video encoded data (output from an encoder). These files can be distributed on their own, such as is the case with MP3 files.
- Packetized Elementary Streams (PES) are elementary streams [packetized](<https://en.wikipedia.org/wiki/Packet_(information_technology)>) into packets of variable lengths, i.e., divided ES into independent chunks where [cyclic redundancy check](https://en.wikipedia.org/wiki/Cyclic_redundancy_check) (CRC) [checksum](https://en.wikipedia.org/wiki/Checksum) was added to each packet for error detection.
- System Clock Reference (SCR) is a timing value stored in a 33-bit header of each PES, at a frequency/precision of 90 kHz, with an extra 9-bit extension that stores additional timing data with a precision of 27 MHz.<sup>[\[50\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-pack_header-50)</sup><sup>[\[51\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-tutorial_stc-51)</sup> These are inserted by the encoder, derived from the system time clock (STC). Simultaneously encoded audio and video streams will not have identical SCR values, however, due to buffering, encoding, jitter, and other delay.

### Program streams

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=7)\]

[Program Streams](https://en.wikipedia.org/wiki/MPEG_program_stream) (PS) are concerned with combining multiple packetized elementary streams (usually just one audio and video PES) into a single stream, ensuring simultaneous delivery, and maintaining synchronization. The PS structure is known as a [multiplex](https://en.wikipedia.org/wiki/Multiplexing), or a [container format](<https://en.wikipedia.org/wiki/Container_format_(digital)>).

Presentation time stamps (PTS) exist in PS to correct the inevitable disparity between audio and video SCR values (time-base correction). 90 kHz PTS values in the PS header tell the decoder which video SCR values match which audio SCR values.<sup>[\[50\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-pack_header-50)</sup> PTS determines when to display a portion of an MPEG program, and is also used by the decoder to determine when data can be discarded from the [buffer](https://en.wikipedia.org/wiki/Data_buffer).<sup>[\[52\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-tutorial_pts-52)</sup> Either video or audio will be delayed by the decoder until the corresponding segment of the other arrives and can be decoded.

PTS handling can be problematic. Decoders must accept multiple *program streams* that have been concatenated (joined  sequentially). This causes PTS values in the middle of the video to reset to zero, which then begin incrementing again. Such PTS wraparound disparities can cause timing issues that must be specially handled by the decoder.

Decoding Time Stamps (DTS), additionally, are required because of B-frames. With B-frames in the video stream, adjacent frames have to be encoded and decoded out-of-order (re-ordered frames). DTS is quite similar to PTS, but instead of just handling sequential frames, it contains the proper time-stamps to tell the decoder when to decode and display the next B-frame (types of frames explained below), ahead of its anchor (P- or I-) frame. Without B-frames in the video, PTS and DTS values are identical.[\[53\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-tutorial_dts-53)

### Multiplexing

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=8)\]

To generate the PS, the multiplexer will interleave the (two or more) packetized elementary streams. This is done so the packets of the simultaneous streams can be transferred over the same [channel](https://en.wikipedia.org/wiki/Communication_channel) and are guaranteed to both arrive at the decoder at precisely the same time. This is a case of [time-division multiplexing](https://en.wikipedia.org/wiki/Time-division_multiplexing).

Determining how much data from each stream should be in each interleaved segment (the size of the interleave) is complicated, yet an important requirement. Improper interleaving will result in buffer underflows or overflows, as the receiver gets more of one stream than it can store (e.g. audio), before it gets enough data to decode the other simultaneous stream (e.g. video). The MPEG [Video Buffering Verifier](https://en.wikipedia.org/wiki/Video_Buffering_Verifier) (VBV) assists in determining if a multiplexed PS can be decoded by a device with a specified data throughput rate and buffer size.<sup>[\[54\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-tutorial_vbv-54)</sup> This offers feedback to the multiplexer and the encoder, so that they can change the multiplex size or adjust bitrates as needed for compliance.

## Part 2: Video

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=9)\]

Part 2 of the MPEG-1 standard covers video and is defined in ISO/IEC-11172-2. The design was heavily influenced by [H.261](https://en.wikipedia.org/wiki/H.261).

MPEG-1 Video exploits perceptual compression methods to significantly reduce the data rate required by a video stream. It reduces or completely discards information in certain frequencies and areas of the picture that the human eye has limited ability to fully perceive. It also exploits temporal (over time) and spatial (across a picture) redundancy common in video to achieve better data compression than would be possible otherwise. (See: [Video compression](https://en.wikipedia.org/wiki/Video_compression))

### Color space

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=10)\]

Before encoding video to MPEG-1, the color-space is transformed to [Y′CbCr](https://en.wikipedia.org/wiki/Y′CbCr) (Y′=Luma, Cb=Chroma Blue, Cr=Chroma Red). [Luma](<https://en.wikipedia.org/wiki/Luma_(video)>) (brightness, resolution) is stored separately from [chroma](https://en.wikipedia.org/wiki/Chrominance) (color, hue, phase) and even further separated into red and blue components.

The chroma is also subsampled to [4:2:0](https://en.wikipedia.org/wiki/4:2:0), meaning it is reduced to half resolution vertically and half resolution horizontally, i.e., to just one quarter the number of samples used for the luma component of the video.<sup>[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)</sup> This use of higher resolution for some color components is similar in concept to the [Bayer pattern filter](https://en.wikipedia.org/wiki/Bayer_filter) that is commonly used for the image capturing sensor in digital color cameras. Because the human eye is much more sensitive to small changes in brightness (the Y component) than in color (the Cr and Cb components), [chroma subsampling](https://en.wikipedia.org/wiki/Chroma_subsampling) is a very effective way to reduce the amount of video data that needs to be compressed. However, on videos with fine detail (high [spatial complexity](https://en.wikipedia.org/wiki/Spatial_frequency#Visual_perception)) this can manifest as chroma [aliasing](https://en.wikipedia.org/wiki/Aliasing) artifacts. Compared to other digital [compression artifacts](https://en.wikipedia.org/wiki/Compression_artifact), this issue seems to very rarely be a source of annoyance. Because of the subsampling, Y′CbCr 4:2:0 video is ordinarily stored using even dimensions ([divisible](https://en.wikipedia.org/wiki/Divisible) by 2 horizontally and vertically).

Y′CbCr color is often informally called [YUV](https://en.wikipedia.org/wiki/YUV) to simplify the notation, although that term more properly applies to a somewhat different color format. Similarly, the terms [luminance](https://en.wikipedia.org/wiki/Luminance) and [chrominance](https://en.wikipedia.org/wiki/Chrominance) are often used instead of the (more accurate) terms luma and chroma.

### Resolution/bitrate

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=11)\]

MPEG-1 supports resolutions up to 4095×4095 (12 bits), and bit rates up to 100 Mbit/s.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

MPEG-1 videos are most commonly seen using [Source Input Format](https://en.wikipedia.org/wiki/Source_Input_Format) (SIF) resolution: 352×240, 352×288, or 320×240. These relatively low resolutions, combined with a bitrate less than 1.5 Mbit/s, make up what is known as a [constrained parameters bitstream](https://en.wikipedia.org/wiki/Constrained_parameters_bitstream?action=edit&redlink=1) (CPB), later renamed the "Low Level" (LL) profile in MPEG-2. This is the minimum video specifications any [decoder](https://en.wikipedia.org/wiki/Codec) should be able to handle, to be considered MPEG-1 [compliant](https://en.wiktionary.org/wiki/compliant). This was selected to provide a good balance between quality and performance, allowing the use of reasonably inexpensive hardware of the time.[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

### Frame/picture/block types

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=12)\]

MPEG-1 has several frame/picture types that serve different purposes. The most important, yet simplest, is **I-frame**.

#### I-frames

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=13)\]

"I-frame" is an abbreviation for "[Intra-frame](https://en.wiktionary.org/wiki/I-frame)", so-called because they can be decoded independently of any other frames. They may also be known as I-pictures, or keyframes due to their somewhat similar function to the [key frames](https://en.wikipedia.org/wiki/Key_frame) used in animation. I-frames can be considered effectively identical to baseline [JPEG](https://en.wikipedia.org/wiki/JPEG) images.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

High-speed seeking through an MPEG-1 video is only possible to the nearest I-frame. When cutting a video it is not possible to start playback of a segment of video before the first I-frame in the segment (at least not without computationally intensive re-encoding). For this reason, I-frame-only MPEG videos are used in editing applications.

I-frame only compression is very fast, but produces very large file sizes: a factor of 3× (or more) larger than normally encoded MPEG-1 video, depending on how temporally complex a specific video is.<sup>[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)</sup> I-frame only MPEG-1 video is very similar to [MJPEG](https://en.wikipedia.org/wiki/MJPEG) video. So much so that very high-speed and theoretically lossless (in reality, there are rounding errors) conversion can be made from one format to the other, provided a couple of restrictions (color space and quantization matrix) are followed in the creation of the bitstream.[\[55\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-smith_transcoding-55)

The length between I-frames is known as the [group of pictures](https://en.wikipedia.org/wiki/Group_of_pictures) (GOP) size. MPEG-1 most commonly uses a GOP size of 15–18. i.e. 1 I-frame for every 14-17 non-I-frames (some combination of P- and B- frames). With more intelligent encoders, GOP size is dynamically chosen, up to some pre-selected maximum limit.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

Limits are placed on the maximum number of frames between I-frames due to decoding complexing, decoder buffer size, recovery time after data errors, seeking ability, and accumulation of IDCT errors in low-precision implementations most common in hardware decoders (See: [IEEE](https://en.wikipedia.org/wiki/IEEE)-1180).

#### P-frames

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=14)\]

"P-frame" is an abbreviation for "Predicted-frame". They may also be called forward-predicted frames or [inter-frames](https://en.wiktionary.org/wiki/inter-) (B-frames are also inter-frames).

P-frames exist to improve compression by exploiting the [temporal](https://en.wiktionary.org/wiki/temporal) (over time) [redundancy](https://en.wiktionary.org/wiki/redundancy) in a video. P-frames store only the *difference* in image from the frame (either an I-frame or P-frame) immediately preceding it (this reference frame is also called the *[anchor](https://en.wiktionary.org/wiki/anchor) frame*).

The difference between a P-frame and its anchor frame is calculated using *motion vectors* on each *macroblock* of the frame (see below). Such motion vector data will be embedded in the P-frame for use by the decoder.

A P-frame can contain any number of intra-coded blocks (DCT and Quantized), in addition to any forward-predicted blocks (Motion Vectors).[\[56\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-hp_transcoding-56)

If a video drastically changes from one frame to the next (such as a [cut](<https://en.wikipedia.org/wiki/Cut_(transition)>)), it is more efficient to encode it as an I-frame.

#### B-frames

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=15)\]

"B-frame" stands for "bidirectional-frame" or "bipredictive frame". They may also be known as backwards-predicted frames or B-pictures. B-frames are quite similar to P-frames, except they can make predictions using both the previous and future frames (i.e. two anchor frames).

It is therefore necessary for the player to first decode the next I- or P- anchor frame sequentially after the B-frame, before the B-frame can be decoded and displayed. This means decoding B-frames requires larger [data buffers](https://en.wikipedia.org/wiki/Data_buffer) and causes an increased delay on both decoding and during encoding. This also necessitates the decoding time stamps (DTS) feature in the container/system stream (see above). As such, B-frames have long been subject of much controversy, they are often avoided in videos, and are sometimes not fully supported by hardware decoders.

No other frames are predicted from a B-frame. Because of this, a very low bitrate B-frame can be inserted, where needed, to help control the bitrate. If this was done with a P-frame, future P-frames would be predicted from it and would lower the quality of the entire sequence. However, similarly, the future P-frame must still encode all the changes between it and the previous I- or P- anchor frame. B-frames can also be beneficial in videos where the background behind an object is being revealed over several frames, or in fading transitions, such as scene changes.[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)

A B-frame can contain any number of intra-coded blocks and forward-predicted blocks, in addition to backwards-predicted, or bidirectionally predicted blocks.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)[\[56\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-hp_transcoding-56)

#### D-frames

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=16)\]

MPEG-1 has a unique frame type not found in later video standards. "D-frames" or DC-pictures are independently coded images (intra-frames) that have been encoded using DC transform coefficients only (AC coefficients are removed when encoding D-frames—see DCT below) and hence are very low quality. D-frames are never referenced by I-, P- or B- frames. D-frames are only used for fast previews of video, for instance when seeking through a video at high speed.[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)

Given moderately higher-performance decoding equipment, fast preview can be accomplished by decoding I-frames instead of D-frames. This provides higher quality previews, since I-frames contain AC coefficients as well as DC coefficients. If the encoder can assume that rapid I-frame decoding capability is available in decoders, it can save bits by not sending D-frames (thus improving compression of the video content). For this reason, D-frames are seldom actually used in MPEG-1 video encoding, and the D-frame feature has not been included in any later video coding standards.

### Macroblocks

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=17)\]

MPEG-1 operates on video in a series of 8×8 blocks for quantization. However, to reduce the bit rate needed for motion vectors and because chroma (color) is subsampled by a factor of 4, each pair of (red and blue) chroma blocks corresponds to 4 different luma blocks. That is, for 4 luma blocks of size 8x8, there is one Cb block of 8x8 and one Cr block of 8x8. This set of 6 blocks, with a picture resolution of 16×16, is processed together and called a *macroblock*.

All of these 8x8 blocks are independently put through DCT and quantization.

A macroblock is the smallest independent unit of (color) video. Motion vectors (see below) operate solely at the macroblock level.

If the height or width of the video are not exact [multiples](https://en.wiktionary.org/wiki/multiple) of 16, full rows and full columns of macroblocks must still be encoded and decoded to fill out the picture (though the extra decoded pixels are not displayed).

### Motion vectors

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=18)\]

To decrease the amount of temporal redundancy in a video, only blocks that change are updated, (up to the maximum GOP size). This is known as conditional replenishment. However, this is not very effective by itself. Movement of the objects, and/or the camera may result in large portions of the frame needing to be updated, even though only the position of the previously encoded objects has changed. Through motion estimation, the encoder can compensate for this movement and remove a large amount of redundant information.

The encoder compares the current frame with adjacent parts of the video from the anchor frame (previous I- or P- frame) in a diamond pattern, up to a (encoder-specific) predefined [radius](https://en.wikipedia.org/wiki/Radius) limit from the area of the current macroblock. If a match is found, only the direction and distance (i.e. the [*vector*](https://en.wiktionary.org/wiki/vector) of the *motion*) from the previous video area to the current macroblock need to be encoded into the inter-frame (P- or B- frame). The reverse of this process, performed by the decoder to reconstruct the picture, is called [motion compensation](https://en.wikipedia.org/wiki/Motion_compensation).

A predicted macroblock rarely matches the current picture perfectly, however. The differences between the estimated matching area, and the real frame/macroblock is called the prediction error. The larger the amount of prediction error, the more data must be additionally encoded in the frame. For efficient video compression, it is very important that the encoder is capable of effectively and precisely performing motion estimation.

Motion vectors record the *distance* between two areas on screen based on the number of pixels (also called pels). MPEG-1 video uses a motion vector (MV) precision of one half of one pixel, or half-pel. The finer the precision of the MVs, the more accurate the match is likely to be, and the more efficient the compression. There are trade-offs to higher precision, however. Finer MV precision results in using a larger amount of data to represent the MV, as larger numbers must be stored in the frame for every single MV, increased coding complexity as increasing levels of interpolation on the macroblock are required for both the encoder and decoder, and [diminishing returns](https://en.wiktionary.org/wiki/law%20of%20diminishing%20returns) (minimal gains) with higher precision MVs. Half-pel precision was chosen as the ideal trade-off for that point in time. (See: [qpel](https://en.wikipedia.org/wiki/Qpel))

Because neighboring macroblocks are likely to have very similar motion vectors, this redundant information can be compressed quite effectively by being stored [DPCM](https://en.wikipedia.org/wiki/Pulse-code_modulation)-encoded. Only the (smaller) amount of difference between the MVs for each macroblock needs to be stored in the final bitstream.

P-frames have one motion vector per macroblock, relative to the previous anchor frame. B-frames, however, can use two motion vectors; one from the previous anchor frame, and one from the future anchor frame.[\[56\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-hp_transcoding-56)

Partial macroblocks, and black borders/bars encoded into the video that do not fall exactly on a macroblock boundary, cause havoc with motion prediction. The block padding/border information prevents the macroblock from closely matching with any other area of the video, and so, significantly larger prediction error information must be encoded for every one of the several dozen partial macroblocks along the screen border. DCT encoding and quantization (see below) also isn't nearly as effective when there is large/sharp picture contrast in a block.

An even more serious problem exists with macroblocks that contain significant, random, *edge noise*, where the picture transitions to (typically) black. All the above problems also apply to edge noise. In addition, the added randomness is simply impossible to compress significantly. All of these effects will lower the quality (or increase the bitrate) of the video substantially.

### DCT

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=19)\]

Each 8×8 block is encoded by first applying a *forward* [discrete cosine transform](https://en.wikipedia.org/wiki/Discrete_cosine_transform) (FDCT) and then a quantization process. The FDCT process (by itself) is theoretically lossless, and can be reversed by applying an *Inverse* DCT ([IDCT](https://en.wikipedia.org/wiki/IDCT)) to reproduce the original values (in the absence of any quantization and rounding errors). In reality, there are some (sometimes large) rounding errors introduced both by quantization in the encoder (as described in the next section) and by IDCT approximation error in the decoder. The minimum allowed accuracy of a decoder IDCT approximation is defined by ISO/IEC 23002-1. (Prior to 2006, it was specified by [IEEE 1180](https://en.wikipedia.org/wiki/IEEE_1180?action=edit&redlink=1)-1990.)

The FDCT process converts the 8×8 block of uncompressed pixel values (brightness or color difference values) into an 8×8 indexed array of *frequency coefficient* values. One of these is the (statistically high in variance) "DC coefficient", which represents the average value of the entire 8×8 block. The other 63 coefficients are the statistically smaller "AC coefficients", which have positive or negative values each representing sinusoidal deviations from the flat block value represented by the DC coefficient.

An example of an encoded 8×8 FDCT block:

Since the DC coefficient value is statistically correlated from one block to the next, it is compressed using [DPCM](https://en.wikipedia.org/wiki/Pulse-code_modulation) encoding. Only the (smaller) amount of difference between each DC value and the value of the DC coefficient in the block to its left needs to be represented in the final bitstream.

Additionally, the frequency conversion performed by applying the DCT provides a statistical decorrelation function to efficiently concentrate the signal into fewer high-amplitude values prior to applying quantization (see below).

### Quantization

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=20)\]

[Quantization](<https://en.wikipedia.org/wiki/Quantization_(image_processing)>) is, essentially, the process of reducing the accuracy of a signal, by dividing it by some larger step size and rounding to an integer value (i.e. finding the nearest multiple, and discarding the remainder).

The frame-level quantizer is a number from 0 to 31 (although encoders will usually omit/disable some of the extreme values) which determines how much information will be removed from a given frame. The frame-level quantizer is typically either dynamically selected by the encoder to maintain a certain user-specified bitrate, or (much less commonly) directly specified by the user.

A "quantization matrix" is a string of 64 numbers (ranging from 0 to 255) which tells the encoder how relatively important or unimportant each piece of visual information is. Each number in the matrix corresponds to a certain frequency component of the video image.

An example quantization matrix:

Quantization is performed by taking each of the 64 *frequency* values of the DCT block, dividing them by the frame-level quantizer, then dividing them by their corresponding values in the quantization matrix. Finally, the result is rounded down. This significantly reduces, or completely eliminates, the information in some frequency components of the picture. Typically, high frequency information is less visually important, and so high frequencies are much more *strongly quantized* (drastically reduced). MPEG-1 actually uses two separate quantization matrices, one for intra-blocks (I-blocks) and one for inter-block (P- and B- blocks) so quantization of different block types can be done independently, and so, more effectively.[\[3\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-Didier_MPEG-3)

This quantization process usually reduces a significant number of the *AC coefficients* to zero, (known as [sparse](https://en.wiktionary.org/wiki/sparse) data) which can then be more efficiently compressed by entropy coding (lossless compression) in the next step.

An example quantized DCT block:

Quantization eliminates a large amount of data, and is the main lossy processing step in MPEG-1 video encoding. This is also the primary source of most MPEG-1 video [compression artifacts](https://en.wikipedia.org/wiki/Compression_artifacts), like [blockiness](https://en.wikipedia.org/wiki/Blockiness), [color banding](https://en.wikipedia.org/wiki/Color_banding), [noise](https://en.wikipedia.org/wiki/Noise), [ringing](<https://en.wikipedia.org/wiki/Ringing_(signal)>), [discoloration](https://en.wikipedia.org/wiki/Discoloration?action=edit&redlink=1), etc. This happens when video is encoded with an insufficient bitrate, and the encoder is therefore forced to use high frame-level quantizers (*strong quantization*) through much of the video.

### Entropy coding

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=21)\]

Several steps in the encoding of MPEG-1 video are lossless, meaning they will be reversed upon decoding, to produce exactly the same (original) values. Since these lossless data compression steps don't add noise into, or otherwise change the contents (unlike quantization), it is sometimes referred to as [noiseless coding](https://en.wikipedia.org/wiki/Source_coding_theorem).<sup>[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)</sup> Since lossless compression aims to remove as much redundancy as possible, it is known as [entropy coding](https://en.wikipedia.org/wiki/Entropy_coding) in the field of [information theory](https://en.wikipedia.org/wiki/Information_theory).

The coefficients of quantized DCT blocks tend to zero towards the bottom-right. Maximum compression can be achieved by a zig-zag scanning of the DCT block starting from the top left and using Run-length encoding techniques.

The DC coefficients and motion vectors are [DPCM](https://en.wikipedia.org/wiki/Pulse-code_modulation)-encoded.

[Run-length encoding](https://en.wikipedia.org/wiki/Run-length_encoding) (RLE) is a simple method of compressing repetition. A sequential string of characters, no matter how long, can be replaced with a few bytes, noting the value that repeats, and how many times. For example, if someone were to say "five nines", you would know they mean the number: 99999.

RLE is particularly effective after quantization, as a significant number of the AC coefficients are now zero (called [sparse](https://en.wiktionary.org/wiki/sparse) data), and can be represented with just a couple of bytes. This is stored in a special 2-[dimensional](https://en.wikipedia.org/wiki/Dimensional) Huffman table that codes the run-length and the run-ending character.

[Huffman Coding](https://en.wikipedia.org/wiki/Huffman_Coding) is a very popular and relatively simple method of entropy coding, and used in MPEG-1 video to reduce the data size. The data is analyzed to find strings that repeat often. Those strings are then put into a special table, with the most frequently repeating data assigned the shortest code. This keeps the data as small as possible with this form of compression.<sup>[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)</sup> Once the table is constructed, those strings in the data are replaced with their (much smaller) codes, which reference the appropriate entry in the table. The decoder simply reverses this process to produce the original data.

This is the final step in the video encoding process, so the result of [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding) is known as the MPEG-1 video "bitstream."

### GOP configurations for specific applications

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=22)\]

I-frames store complete frame info within the frame and are therefore suited for random access. P-frames provide compression using motion vectors relative to the previous frame ( I or P ). B-frames provide maximum compression but require the previous as well as next frame for computation. Therefore, processing of B-frames requires more buffer on the decoded side. A configuration of the [Group of Pictures](https://en.wikipedia.org/wiki/Group_of_Pictures) (GOP) should be selected based on these factors. I-frame only sequences give least compression, but are useful for random access, FF/FR and editability. I- and P-frame sequences give moderate compression but add a certain degree of random access, FF/FR functionality. I-, P- and B-frame sequences give very high compression but also increase the coding/decoding delay significantly. Such configurations are therefore not suited for video-telephony or video-conferencing applications.

The typical data rate of an I-frame is 1 bit per pixel while that of a P-frame is 0.1 bit per pixel and for a B-frame, 0.015 bit per pixel.[\[57\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-57)

## Part 3: Audio

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=23)\]

Part 3 of the MPEG-1 standard covers audio and is defined in ISO/IEC-11172-3.

MPEG-1 Audio utilizes [psychoacoustics](https://en.wikipedia.org/wiki/Psychoacoustic) to significantly reduce the data rate required by an audio stream. It reduces or completely discards certain parts of the audio that it deduces that the human ear can't *hear*, either because they are in frequencies where the ear has limited sensitivity, or are *[masked](https://en.wikipedia.org/wiki/Auditory_masking)* by other (typically louder) sounds.[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)

Channel encoding modes:

- Mono
- Joint stereo – [intensity encoded](https://en.wikipedia.org/wiki/Joint_encoding#Intensity_stereo_coding)
- Joint stereo – [M/S encoded](https://en.wikipedia.org/wiki/Joint_encoding#M/S_stereo_coding) (Layer III only)
- Stereo
- Dual (two [uncorrelated](https://en.wiktionary.org/wiki/correlated) mono channels)

- 32000 Hz
- 44100 Hz
- 48000 Hz

- Layer I: 32, 64, 96, 128, 160, 192, 224, 256, 288, 320, 352, 384, 416 and 448 kbit/s<sup>[\[59\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-59)</sup>
- Layer II: 32, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256, 320 and 384 kbit/s
- Layer III: 32, 40, 48, 56, 64, 80, 96, 112, 128, 160, 192, 224, 256 and 320 kbit/s

MPEG-1 Audio is divided into 3 layers. Each higher layer is more computationally complex, and generally more efficient at lower bitrates than the previous.<sup>[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)</sup> The layers are semi backwards compatible as higher layers reuse technologies implemented by the lower layers. A "full" Layer II decoder can also play Layer I audio, but *not* Layer III audio, although not all higher level players are "full".[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)

### Layer I

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=24)\]

MPEG-1 Audio Layer I is a simplified version of MPEG-1 Audio Layer II.<sup>[\[18\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-santa_clara90-18)</sup> Layer I uses a smaller 384-sample frame size for very low delay, and finer resolution.<sup>[\[26\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs2-26)</sup> This is advantageous for applications like teleconferencing, studio editing, etc. It has lower complexity than Layer II to facilitate [real-time](https://en.wikipedia.org/wiki/Real-time_computing) encoding on the hardware available c. 1990.[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)

Layer I saw limited adoption in its time, and most notably was used on [Philips](https://en.wikipedia.org/wiki/Philips)' [defunct](https://en.wiktionary.org/wiki/defunct) [Digital Compact Cassette](https://en.wikipedia.org/wiki/Digital_Compact_Cassette) at a bitrate of 384 kbit/s.<sup>[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)</sup> With the substantial performance improvements in digital processing since its introduction, Layer I quickly became unnecessary and obsolete.

Layer I audio files typically use the extension ".mp1" or sometimes ".m1a".

### Layer II

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=25)\]

MPEG-1 Audio Layer II (the first version of MP2, often informally called MUSICAM)<sup>[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)</sup> is a [lossy](https://en.wikipedia.org/wiki/Lossy) audio format designed to provide high quality at about 192 kbit/s for stereo sound.<sup>[\[60\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-60)</sup> Decoding MP2 audio is [computationally simple](https://en.wikipedia.org/wiki/Computational_complexity_theory) relative to MP3, [AAC](https://en.wikipedia.org/wiki/Advanced_Audio_Coding), etc.

#### History/MUSICAM

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=26)\]

MPEG-1 Audio Layer II was derived from the MUSICAM (*Masking pattern adapted Universal Subband Integrated Coding And Multiplexing*) audio codec, developed by [Centre commun d'études de télévision et télécommunications](https://en.wikipedia.org/wiki/Centre_commun_d'études_de_télévision_et_télécommunications) (CCETT), [Philips](https://en.wikipedia.org/wiki/Philips), and [Institut für Rundfunktechnik](https://en.wikipedia.org/wiki/Institut_für_Rundfunktechnik) (IRT/CNET)[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)[\[18\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-santa_clara90-18)<sup>[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)</sup> as part of the [EUREKA 147](https://en.wikipedia.org/wiki/EUREKA_147) pan-European inter-governmental research and development initiative for the development of digital audio broadcasting.

Most key features of MPEG-1 Audio were directly inherited from MUSICAM, including the filter bank, time-domain processing, audio frame sizes, etc. However, improvements were made, and the actual MUSICAM algorithm was not used in the final MPEG-1 Audio Layer II standard. The widespread usage of the term MUSICAM to refer to Layer II is entirely incorrect and discouraged for both technical and legal reasons.[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)

#### Technical details

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=27)\]

MP2 is a time-domain encoder. It uses a low-delay 32 sub-band [polyphased](https://en.wikipedia.org/wiki/Polyphase_quadrature_filter) [filter bank](https://en.wikipedia.org/wiki/Filter_bank) for time-frequency mapping; having overlapping ranges (i.e. polyphased) to prevent aliasing.<sup>[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)</sup> The psychoacoustic model is based on the principles of [auditory masking](https://en.wikipedia.org/wiki/Auditory_masking), [simultaneous masking](https://en.wikipedia.org/wiki/Simultaneous_masking) effects, and the [absolute threshold of hearing](https://en.wikipedia.org/wiki/Absolute_threshold_of_hearing) (ATH). The size of a Layer II frame is fixed at 1152-samples (coefficients).

[Time domain](https://en.wikipedia.org/wiki/Time_domain) refers to how analysis and quantization is performed on short, discrete samples/chunks of the audio waveform. This offers low delay as only a small number of samples are analyzed before encoding, as opposed to [frequency domain](https://en.wikipedia.org/wiki/Frequency_domain) encoding (like MP3) which must analyze many times more samples before it can decide how to transform and output encoded audio. This also offers higher performance on complex, random and [transient](<https://en.wikipedia.org/wiki/Transient_(acoustics)>) impulses (such as percussive instruments, and applause), offering avoidance of artifacts like pre-echo.

The 32 sub-band filter bank returns 32 [amplitude](https://en.wikipedia.org/wiki/Amplitude) [coefficients](https://en.wiktionary.org/wiki/coefficient), one for each equal-sized frequency band/segment of the audio, which is about 700 Hz wide (depending on the audio's sampling frequency). The encoder then utilizes the psychoacoustic model to determine which sub-bands contain audio information that is less important, and so, where quantization will be inaudible, or at least much less noticeable.[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)

The psychoacoustic model is applied using a 1024-point [fast Fourier transform](https://en.wikipedia.org/wiki/Fast_Fourier_transform) (FFT). Of the 1152 samples per frame, 64 samples at the top and bottom of the frequency range are ignored for this analysis. They are presumably not significant enough to change the result. The psychoacoustic model uses an empirically determined masking model to determine which sub-bands contribute more to the [masking threshold](https://en.wikipedia.org/wiki/Masking_threshold), and how much quantization noise each can contain without being perceived. Any sounds below the [absolute threshold of hearing](https://en.wikipedia.org/wiki/Absolute_threshold_of_hearing) (ATH) are completely discarded. The available bits are then assigned to each sub-band accordingly.[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)

Typically, sub-bands are less important if they contain quieter sounds (smaller coefficient) than a neighboring (i.e. similar frequency) sub-band with louder sounds (larger coefficient). Also, "noise" components typically have a more significant masking effect than "tonal" components.[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)

Less significant sub-bands are reduced in accuracy by quantization. This basically involves compressing the frequency range (amplitude of the coefficient), i.e. raising the noise floor. Then computing an amplification factor, for the decoder to use to re-expand each sub-band to the proper frequency range.[\[63\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-smith_transcoding_survey-63)[\[64\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-twolame_psycho-64)

Layer II can also optionally use [intensity stereo](https://en.wikipedia.org/wiki/Joint_stereo#Intensity_stereo_coding) coding, a form of joint stereo. This means that the frequencies above 6 kHz of both channels are combined/down-mixed into one single (mono) channel, but the "side channel" information on the relative intensity (volume, amplitude) of each channel is preserved and encoded into the bitstream separately. On playback, the single channel is played through left and right speakers, with the intensity information applied to each channel to give the illusion of stereo sound.[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)<sup>[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)</sup> This perceptual trick is known as "stereo irrelevancy". This can allow further reduction of the audio bitrate without much perceivable loss of fidelity, but is generally not used with higher bitrates as it does not provide very high quality (transparent) audio.[\[47\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg1_audio-47)[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)[\[65\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-65)[\[66\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-joint_stereo_spatial-66)

#### Quality

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=28)\]

Subjective audio testing by experts, in the most critical conditions ever implemented, has shown MP2 to offer [transparent](<https://en.wikipedia.org/wiki/Transparency_(data_compression)>) audio compression at 256 kbit/s for 16-bit 44.1 kHz [CD audio](<https://en.wikipedia.org/wiki/Red_Book_(audio_CD_standard)>) using the earliest reference implementation (more recent encoders should presumably perform even better).[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)<sup>[\[67\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-67)</sup> That (approximately) 1:6 compression ratio for CD audio is particularly impressive because it is quite close to the estimated upper limit of perceptual [entropy](<https://en.wikipedia.org/wiki/Entropy_(information_theory)>), at just over 1:8.[\[68\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-68)<sup>[\[69\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-69)</sup> Achieving much higher compression is simply not possible without discarding some perceptible information.

MP2 remains a favoured lossy audio coding standard due to its particularly high audio coding performances on important audio material such as castanet, symphonic orchestra, male and female voices and particularly complex and high energy transients (impulses) like percussive sounds: triangle, glockenspiel and audience applause.<sup>[\[26\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs2-26)</sup> More recent testing has shown that [MPEG Multichannel](https://en.wikipedia.org/wiki/MPEG_Multichannel) (based on MP2), despite being compromised by an inferior matrixed mode (for the sake of backwards compatibility)[\[2\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_faqs1-2)<sup>[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)</sup> rates just slightly lower than much more recent audio codecs, such as [Dolby Digital](https://en.wikipedia.org/wiki/Dolby_Digital) (AC-3) and [Advanced Audio Coding](https://en.wikipedia.org/wiki/Advanced_Audio_Coding) (AAC) (mostly within the margin of error—and substantially superior in some cases, such as audience applause).[\[70\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-70)<sup>[\[71\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-ebu_surround_test_2007-71)</sup> This is one reason that MP2 audio continues to be used extensively. The MPEG-2 AAC Stereo verification tests reached a vastly different conclusion, however, showing AAC to provide superior performance to MP2 at half the bitrate.<sup>[\[72\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-stereo_aac_tests-72)</sup> The reason for this disparity with both earlier and later tests is not clear, but strangely, a sample of applause is notably absent from the latter test.

Layer II audio files typically use the extension ".mp2" or sometimes ".m2a".

### Layer III

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=29)\]

MPEG-1 Audio Layer III (the first version of [MP3](https://en.wikipedia.org/wiki/MP3)) is a [lossy](https://en.wikipedia.org/wiki/Lossy) audio format designed to provide acceptable quality at about 64 kbit/s for monaural audio over single-channel ([BRI](https://en.wikipedia.org/wiki/Basic_rate_interface)) [ISDN](https://en.wikipedia.org/wiki/ISDN) links, and 128 kbit/s for stereo sound.

#### History/ASPEC

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=30)\]

MPEG-1 Audio Layer III was derived from the *Adaptive Spectral Perceptual Entropy Coding* (ASPEC) codec developed by Fraunhofer as part of the [EUREKA 147](https://en.wikipedia.org/wiki/EUREKA_147) pan-European inter-governmental research and development initiative for the development of digital audio broadcasting. ASPEC was adapted to fit in with the Layer II model (frame size, filter bank, FFT, etc.), to become Layer III.[\[18\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-santa_clara90-18)

ASPEC was itself based on *Multiple adaptive Spectral audio Coding* (MSC) by [E. F. Schroeder](https://en.wikipedia.org/wiki/E._F._Schroeder?action=edit&redlink=1), *Optimum Coding in the Frequency domain* (OCF) the [doctoral thesis](https://en.wikipedia.org/wiki/Doctoral_thesis) by [Karlheinz Brandenburg](https://en.wikipedia.org/wiki/Karlheinz_Brandenburg) at the [University of Erlangen-Nuremberg](https://en.wikipedia.org/wiki/University_of_Erlangen-Nuremberg), *Perceptual Transform Coding* (PXFM) by [J. D. Johnston](https://en.wikipedia.org/wiki/J._D._Johnston?action=edit&redlink=1) at [AT&T](https://en.wikipedia.org/wiki/AT&T_Corporation) [Bell Labs](https://en.wikipedia.org/wiki/Bell_Labs), and *Transform coding of audio signals* by [Y. Mahieux](https://en.wikipedia.org/wiki/Y._Mahieux?action=edit&redlink=1) and [J. Petit](https://en.wikipedia.org/wiki/J._Petit?action=edit&redlink=1) at [Institut für Rundfunktechnik](https://en.wikipedia.org/wiki/Institut_für_Rundfunktechnik) (IRT/CNET).[\[73\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-perceptual_coding-73)

#### Technical details

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=31)\]

MP3 is a frequency-domain audio [transform encoder](https://en.wikipedia.org/wiki/Transform_coding). Even though it utilizes some of the lower layer functions, MP3 is quite different from MP2.

MP3 works on 1152 samples like MP2, but needs to take multiple frames for analysis before frequency-domain (MDCT) processing and quantization can be effective. It outputs a variable number of samples, using a bit buffer to enable this variable bitrate (VBR) encoding while maintaining 1152 sample  size output frames. This causes a significantly longer delay before output, which has caused MP3 to be considered unsuitable for studio applications where editing or other processing needs to take place.[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)

MP3 does not benefit from the 32 sub-band polyphased filter bank, instead just using an 18-point MDCT transformation on each output to split the data into 576 frequency components, and processing it in the frequency domain.<sup>[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)</sup> This extra [granularity](https://en.wiktionary.org/wiki/granularity) allows MP3 to have a much finer psychoacoustic model, and more carefully apply appropriate quantization to each band, providing much better low-bitrate performance.

Frequency-domain processing imposes some limitations as well, causing a factor of 12 or 36 × worse temporal resolution than Layer II. This causes quantization artifacts, due to transient sounds like percussive events and other high-frequency events that spread over a larger window. This results in audible smearing and [pre-echo](https://en.wikipedia.org/wiki/Pre-echo).<sup>[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)</sup> MP3 uses pre-echo detection routines, and VBR encoding, which allows it to temporarily increase the bitrate during difficult passages, in an attempt to reduce this effect. It is also able to switch between the normal 36 sample quantization window, and instead using 3× short 12 sample windows instead, to reduce the temporal (time) length of quantization artifacts.<sup>[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)</sup> And yet in choosing a fairly small window size to make MP3's temporal response adequate enough to avoid the most serious artifacts, MP3 becomes much less efficient in frequency domain compression of stationary, tonal components.

Being forced to use a *hybrid* time domain (filter bank) /frequency domain (MDCT) model to fit in with Layer II simply wastes processing time and compromises quality by introducing aliasing artifacts. MP3 has an aliasing cancellation stage specifically to mask this problem, but which instead produces frequency domain energy which must be encoded in the audio. This is pushed to the top of the frequency range, where most people have limited hearing, in hopes the distortion it causes will be less audible.

Layer II's 1024 point FFT doesn't entirely cover all samples, and would omit several entire MP3 sub-bands, where quantization factors must be determined. MP3 instead uses two passes of FFT analysis for spectral estimation, to calculate the global and individual masking thresholds. This allows it to cover all 1152 samples. Of the two, it utilizes the global masking threshold level from the more critical pass, with the most difficult audio.

In addition to Layer II's intensity encoded joint stereo, MP3 can use middle/side (mid/side, m/s, MS, matrixed) joint stereo. With mid/side stereo, certain frequency ranges of both channels are merged into a single (middle, mid, L+R) mono channel, while the sound difference between the left and right channels is stored as a separate (side, L-R) channel. Unlike intensity stereo, this process does not discard any audio information. When combined with quantization, however, it can exaggerate artifacts.

If the difference between the left and right channels is small, the side channel will be small, which will offer as much as a 50% bitrate savings, and associated quality improvement. If the difference between left and right is large, standard (discrete, left/right) stereo encoding may be preferred, as mid/side joint stereo will not provide any benefits. An MP3 encoder can switch between m/s stereo and full stereo on a frame-by-frame basis.[\[61\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-telos_audio-61)[\[66\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-joint_stereo_spatial-66)[\[74\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-lame_ms-74)

Unlike Layers I and II, MP3 uses variable-length [Huffman coding](https://en.wikipedia.org/wiki/Huffman_coding) (after perceptual) to further reduce the bitrate, without any further quality loss.[\[58\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_audio_faq-58)[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)

#### Quality

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=32)\]

MP3's more fine-grained and selective quantization does prove notably superior to MP2 at lower-bitrates. It is able to provide nearly equivalent audio quality to Layer II, at a 15% lower bitrate (approximately).[\[71\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-ebu_surround_test_2007-71)<sup>[\[72\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-stereo_aac_tests-72)</sup> 128 kbit/s is considered the "sweet spot" for MP3; meaning it provides generally acceptable quality stereo sound on most music, and there are [diminishing](https://en.wikipedia.org/wiki/Diminishing_returns) quality improvements from increasing the bitrate further. MP3 is also regarded as exhibiting artifacts that are less annoying than Layer II, when both are used at bitrates that are too low to possibly provide faithful reproduction.

Layer III audio files use the extension ".mp3".

### MPEG-2 audio extensions

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=33)\]

The [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) standard includes several extensions to MPEG-1 Audio.<sup>[\[62\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-audio_tutorial-62)</sup> These are known as MPEG-2 BC – backwards compatible with MPEG-1 Audio.[\[75\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-audio-faq-bc-75)[\[76\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-audio-76)[\[77\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg-bc-77)<sup>[\[78\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-iso13818-7-2006-pdf-78)</sup> MPEG-2 Audio is defined in ISO/IEC 13818-3.

- [MPEG Multichannel](https://en.wikipedia.org/wiki/MPEG_Multichannel) – Backward compatible 5.1-channel [surround sound](https://en.wikipedia.org/wiki/Surround_sound).<sup>[\[25\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-sydney93-25)</sup>
- [Sampling rates](https://en.wikipedia.org/wiki/Sampling_rate): 16000, 22050, and 24000 Hz
- [Bitrates](https://en.wikipedia.org/wiki/Bitrate): 8, 16, 24, 32, 40, 48, 56, 64, 80, 96, 112, 128, 144 and 160 kbit/s

These sampling rates are exactly half that of those originally defined for MPEG-1 Audio. They were introduced to maintain higher quality sound when encoding audio at lower-bitrates.<sup>[\[25\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-sydney93-25)</sup> The even-lower bitrates were introduced because tests showed that MPEG-1 Audio could provide higher quality than any existing (c. 1994) very low bitrate (i.e. [speech](https://en.wikipedia.org/wiki/Speech_coding)) audio codecs.[\[79\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-singapore94-79)

## Part 4: Conformance testing

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=34)\]

Part 4 of the MPEG-1 standard covers conformance testing, and is defined in ISO/IEC-11172-4.

Conformance: Procedures for testing conformance.

Provides two sets of guidelines and reference bitstreams for testing the conformance of MPEG-1 audio and video decoders, as well as the bitstreams produced by an encoder.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)[\[23\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_achievements-23)

## Part 5: Reference software

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=35)\]

Part 5 of the MPEG-1 standard includes reference software, and is defined in ISO/IEC TR 11172–5.

Simulation: Reference software.

[C](<https://en.wikipedia.org/wiki/C_(programming_language)>) reference code for encoding and decoding of audio and video, as well as multiplexing and demultiplexing.[\[16\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-bmrc_mpeg2_faq-16)[\[23\]](http://en.wikipedia.org/wiki/MPEG-1#cite_note-mpeg_achievements-23)

This includes the *ISO Dist10* audio encoder code, which [LAME](https://en.wikipedia.org/wiki/LAME) and [TooLAME](https://en.wikipedia.org/wiki/TooLAME) were originally based upon.

## File extension

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=36)\]

.mpg is one of a number of file extensions for MPEG-1 or [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) audio and video compression. MPEG-1 Part 2 video is rare nowadays, and this extension typically refers to an [MPEG program stream](https://en.wikipedia.org/wiki/MPEG_program_stream) (defined in MPEG-1 and MPEG-2) or [MPEG transport stream](https://en.wikipedia.org/wiki/MPEG_transport_stream) (defined in MPEG-2). Other suffixes such as .m2ts also exist specifying the precise container, in this case MPEG-2 TS, but this has little relevance to MPEG-1 media.

.mp3 is the most common extension for files containing [MP3](https://en.wikipedia.org/wiki/MP3) audio (typically MPEG-1 Audio, sometimes MPEG-2 Audio). An MP3 file is typically an uncontained stream of raw audio; the conventional way to tag MP3 files is by writing data to "garbage" segments of each frame, which preserve the media information but are discarded by the player. This is similar in many respects to how raw .AAC files are tagged (but this is less supported nowadays, e.g. [iTunes](https://en.wikipedia.org/wiki/ITunes)).

Note that although it would apply, .mpg does not normally append raw [AAC](https://en.wikipedia.org/wiki/Advanced_Audio_Coding) or AAC in [MPEG-2 Part 7 Containers](https://en.wikipedia.org/wiki/Advanced_Audio_Coding#Container_formats). The .aac extension normally denotes these audio files.

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=37)\]

- [MPEG](https://en.wikipedia.org/wiki/MPEG) The Moving Picture Experts Group, developers of the MPEG-1 standard
- [MP3](https://en.wikipedia.org/wiki/MP3) Additional less technical details about MPEG-1 Audio Layer III
- [MPEG Multichannel](https://en.wikipedia.org/wiki/MPEG_Multichannel) Backwards compatible 5.1 channel [surround sound](https://en.wikipedia.org/wiki/Surround_sound) extension to MPEG-1 Audio Layer II
- [MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) The direct successor to the MPEG-1 standard.
- [ISO/IEC JTC 1/SC 29](https://en.wikipedia.org/wiki/ISO/IEC_JTC_1/SC_29)

- Implementations

- [Libavcodec](https://en.wikipedia.org/wiki/Libavcodec) includes MPEG-1/2 video/audio encoders and decoders
- [Mjpegtools](https://mjpeg.sourceforge.net/) [Archived](https://web.archive.org/web/20080420143808/http://mjpeg.sourceforge.net/) 2008-04-20 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) MPEG-1/2 video/audio encoders
- [TooLAME](https://en.wikipedia.org/wiki/TooLAME) A high quality MPEG-1 Audio Layer II encoder.
- [LAME](https://en.wikipedia.org/wiki/LAME) A high quality MP3 audio encoder.
- [Musepack](https://en.wikipedia.org/wiki/Musepack) A format originally based on MPEG-1 Audio Layer II, but now incompatible.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=38)\]

1. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-11172-draft-cite_1-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-11172-draft-cite_1-1) Patel K, Smith BC, Rowe LA (1993-09-01). ["Performance of a software MPEG video decoder"](https://dl.acm.org/doi/10.1145/166266.166274). *Proceedings of the first ACM international conference on Multimedia - MULTIMEDIA '93*. ACM Multimedia. New York City: Association for Computing Machinery. pp. 75–82. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1145/166266.166274](https://doi.org/10.1145%2F166266.166274). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-89791-596-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-89791-596-0). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [3773268](https://api.semanticscholar.org/CorpusID:3773268). [Archived](https://web.archive.org/web/20211215125939/https://dl.acm.org/doi/10.1145/166266.166274) from the original on 2021-12-15. Retrieved 2021-12-15. Reference 3 in the paper is to Committee Draft of Standard ISO/IEC 11172, December 6, 1991.
2. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs1_2-5) Adler, Mark; Popp, Harald; Hjerde, Morten (November 9, 1996), [*MPEG-FAQ: multimedia compression \[1/9\]*](http://www.faqs.org/faqs/mpeg-faq/part1/), faqs.org, [archived](https://web.archive.org/web/20170104010328/http://www.faqs.org/faqs/mpeg-faq/part1/) from the original on January 4, 2017, retrieved 2016-11-11
3. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-5) [7](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-6) [8](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Didier_MPEG_3-7) Le Gall, Didier (April 1991), [*MPEG: a video compression standard for multimedia applications*](http://www.cis.temple.edu/~vasilis/Courses/CIS750/Papers/mpeg_6.pdf) (PDF), [Communications of the ACM](https://en.wikipedia.org/wiki/Communications_of_the_ACM), [archived](https://web.archive.org/web/20170127093505/https://cis.temple.edu/~vasilis/Courses/CIS750/Papers/mpeg_6.pdf) (PDF) from the original on 2017-01-27, retrieved 2016-11-11
4. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-kurihama89_4-0) Chiariglione, Leonardo (October 21, 1989), [*Kurihama 89 press release*](https://web.archive.org/web/20100805102339/http://mpeg.chiariglione.org/meetings/kurihama89/kurihama_press.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings/kurihama89/kurihama_press.htm) on August 5, 2010, retrieved 2008-04-09
5. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-jtc1-sc29_5-0) ISO/IEC JTC 1/SC 29 (2009-10-30). ["Programme of Work — Allocated to SC 29/WG 11, MPEG-1 (Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s)"](https://web.archive.org/web/20131231054907/http://kikaku.itscj.ipsj.or.jp/sc29/29w42911.htm). Archived from [the original](http://kikaku.itscj.ipsj.or.jp/sc29/29w42911.htm) on 2013-12-31. Retrieved 2009-11-10.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: numeric names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_numeric_names:_authors_list))
6. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-part1_6-0) ISO. ["ISO/IEC 11172-1:1993 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 1: Systems"](http://www.iso.org/iso/iso_catalogue/catalogue_tc/catalogue_detail.htm?csnumber=19180). [Archived](https://web.archive.org/web/20161112150930/http://www.iso.org/iso/iso_catalogue/catalogue_tc/catalogue_detail.htm?csnumber=19180) from the original on 2016-11-12. Retrieved 2016-11-11.
7. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-achievemnts_7-0) MPEG. ["About MPEG – Achievements"](https://web.archive.org/web/20080708183405/http://mpeg.chiariglione.org/achievements.htm). chiariglione.org. Archived from [the original](http://mpeg.chiariglione.org/achievements.htm) on 2008-07-08. Retrieved 2009-10-31.
8. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-terms-of-reference_8-0) MPEG. ["Terms of Reference"](https://web.archive.org/web/20100221015538/http://mpeg.chiariglione.org/terms_of_reference.htm). chiariglione.org. Archived from [the original](http://mpeg.chiariglione.org/terms_of_reference.htm) on 2010-02-21. Retrieved 2009-10-31.
9. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-standards_9-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-standards_9-1) MPEG. ["MPEG standards – Full list of standards developed or under development"](https://web.archive.org/web/20100420192552/http://mpeg.chiariglione.org/standards.htm). chiariglione.org. Archived from [the original](http://mpeg.chiariglione.org/standards.htm) on 2010-04-20. Retrieved 2009-10-31.
10. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Lea_10-0) Lea, William (1994). [*Video on demand: Research Paper 94/68*](https://web.archive.org/web/20190920082623/https://researchbriefings.parliament.uk/ResearchBriefing/Summary/RP94-68). [House of Commons Library](https://en.wikipedia.org/wiki/House_of_Commons_Library). Archived from [the original](https://researchbriefings.parliament.uk/ResearchBriefing/Summary/RP94-68) on 20 September 2019. Retrieved 20 September 2019.
11. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-ITU_11-0) ["History of Video Compression"](https://www.itu.int/wftp3/av-arch/jvt-site/2002_07_Klagenfurt/JVT-D068.doc). *[ITU-T](https://en.wikipedia.org/wiki/ITU-T)*. Joint Video Team (JVT) of ISO/IEC MPEG & ITU-T VCEG (ISO/IEC JTC1/SC29/WG11 and ITU-T SG16 Q.6). July 2002. pp. 11, 24–9, 33, 40–1, 53–6. [Archived](https://web.archive.org/web/20210308172051/https://www.itu.int/wftp3/av-arch/jvt-site/2002_07_Klagenfurt/JVT-D068.doc) from the original on 8 March 2021. Retrieved 3 November 2019.
12. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-Ghanbari_12-0) Ghanbari, Mohammed (2003). [*Standard Codecs: Image Compression to Advanced Video Coding*](https://books.google.com/books?id=7XuU8T3ooOAC&pg=PA1). [Institution of Engineering and Technology](https://en.wikipedia.org/wiki/Institution_of_Engineering_and_Technology). pp. 1–2. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-85296-710-2](https://en.wikipedia.org/wiki/Special:BookSources/978-0-85296-710-2).
13. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-history_13-0) ["The History of Video File Formats Infographic"](http://www.real.com/resources/digital-video-file-formats/). *[RealNetworks](https://en.wikipedia.org/wiki/RealNetworks)*. 22 April 2012. [Archived](https://web.archive.org/web/20180629022057/http://www.real.com/resources/digital-video-file-formats/) from the original on 29 June 2018. Retrieved 5 August 2019.
14. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-14) Hans Geog Musmann, [*Genesis of the MP3 Audio Coding Standard*](https://web.archive.org/web/20120117173334/http://users.ipfw.edu/reddpv01/mp3Genesis.pdf) (PDF), archived from [the original](http://users.ipfw.edu/reddpv01/mp3Genesis.pdf) (PDF) on 2012-01-17, retrieved 2011-07-26
15. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq-deadlink_15-0) Fogg, Chad (April 2, 1996), [*MPEG-2 FAQ*](https://web.archive.org/web/20000829033706/http://bmrc.berkeley.edu/research/mpeg/faq/mpeg2-v38/faq_v38.html), [University of California, Berkeley](https://en.wikipedia.org/wiki/University_of_California,_Berkeley), archived from [the original](http://bmrc.berkeley.edu/research/mpeg/faq/mpeg2-v38/faq_v38.html) on August 29, 2000, retrieved 2008-04-09
16. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-5) [7](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-6) [8](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-7) [9](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-8) [10](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-9) [11](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-10) [12](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-bmrc_mpeg2_faq_16-11) Fogg, Chad (April 2, 1996), [*MPEG-2 FAQ (archived website)*](https://web.archive.org/web/20080616113041/http://bmrc.berkeley.edu/research/mpeg/faq/mpeg2-v38/faq_v38.html), [University of California, Berkeley](https://en.wikipedia.org/wiki/University_of_California,_Berkeley), archived from [the original](http://bmrc.berkeley.edu/research/mpeg/faq/mpeg2-v38/faq_v38.html) on 2008-06-16, retrieved 2016-11-11
17. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-opensource_17-0) Chiariglione, Leonardo (March 2001), [*Open source in MPEG*](https://web.archive.org/web/20110725162125/http://leonardo.chiariglione.org/publications/linux/linux00.htm), [Linux Journal](https://en.wikipedia.org/wiki/Linux_Journal), archived from [the original](http://leonardo.chiariglione.org/publications/linux/linux00.htm) on 2011-07-25, retrieved 2008-04-09
18. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-santa_clara90_18-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-santa_clara90_18-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-santa_clara90_18-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-santa_clara90_18-3) Chiariglione, Leonardo; Le Gall, Didier; Musmann, Hans-Georg; Simon, Allen (September 1990), [*Press Release – Status report of ISO MPEG*](https://web.archive.org/web/20100214044029/http://mpeg.chiariglione.org/meetings/santa_clara90/santa_clara_press.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings/santa_clara90/santa_clara_press.htm) on 2010-02-14, retrieved 2008-04-09
19. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_meetings_19-0) [*Meetings*](https://web.archive.org/web/20100210155305/http://mpeg.chiariglione.org/meetings.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings.htm) on 2010-02-10, retrieved 2008-04-09
20. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faq_draft_20-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faq_draft_20-1) ["The MPEG-FAQ, Version 3.1"](https://web.archive.org/web/20090723213246/http://bmrc.berkeley.edu/research/mpeg/software/Old/mpegfa31.txt). Archived from [the original](http://bmrc.berkeley.edu/research/mpeg/software/Old/mpegfa31.txt) on 2009-07-23. Retrieved 2008-10-12. Q. Well, then how do I get the documents, like the MPEG I draft? A. MPEG is a draft ISO standard. It's \[*[sic](https://en.wikipedia.org/wiki/Sic)*\] exact name is ISO CD 11172. \[...\] You may order it from your national standards body (e.g. ANSI in the USA) or buy it from companies like OMNICOM \[...\]
21. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-21) ["MPEG Press Release"](https://web.archive.org/web/20100812034709/http://mpeg.chiariglione.org/meetings/london/london_press.htm) (Press release). ISO/IEC JTC1/SC29/WG11. 6 November 1992. Archived from [the original](http://mpeg.chiariglione.org/meetings/london/london_press.htm) on 12 August 2010. Retrieved 7 May 2018.
22. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-22) ["Abstract Page #101"](https://web.archive.org/web/20081006133233/http://bmrc.berkeley.edu/research/publications/1992/101/101.html). Archived from [the original](http://bmrc.berkeley.edu/research/publications/1992/101/101.html) on 2008-10-06. Retrieved 2008-07-13. ["BMRC"](https://web.archive.org/web/20080612140755/http://bmrc.berkeley.edu/frame/research/mpeg). Archived from [the original](http://bmrc.berkeley.edu/frame/research/mpeg/) on 2008-06-12. Retrieved 2008-07-13. A Continuous Media Player, Lawrence A. Rowe and Brian C. Smith, Proc. 3rd Int. Workshop on Network and OS Support for Digital Audio and Video, San Diego CA (November 1992)<sup>\[*[dead link](https://en.wikipedia.org/wiki/Wikipedia:Link_rot)*\]</sup>
23. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_achievements_23-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_achievements_23-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_achievements_23-2) [*Achievements*](https://web.archive.org/web/20080708183405/http://mpeg.chiariglione.org/achievements.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/achievements.htm) on 2008-07-08, retrieved 2008-04-03
24. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-london92_24-0) Chiariglione, Leonardo (November 6, 1992), [*MPEG Press Release, London, 6 November 1992*](https://web.archive.org/web/20100812034709/http://mpeg.chiariglione.org/meetings/london/london_press.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings/london/london_press.htm) on 12 August 2010, retrieved 2008-04-09
25. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-sydney93_25-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-sydney93_25-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-sydney93_25-2) Wallace, Greg (April 2, 1993), [*Press Release*](https://web.archive.org/web/20100806161942/http://mpeg.chiariglione.org/meetings/sydney93/sydney_press.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings/sydney93/sydney_press.htm) on August 6, 2010, retrieved 2008-04-09
26. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs2_26-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs2_26-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs2_26-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_faqs2_26-3) Popp, Harald; Hjerde, Morten (November 9, 1996), [*MPEG-FAQ: multimedia compression \[2/9\]*](http://www.faqs.org/faqs/mpeg-faq/part2/), faqs.org, [archived](https://web.archive.org/web/20170104010344/http://www.faqs.org/faqs/mpeg-faq/part2/) from the original on January 4, 2017, retrieved 2016-11-11
27. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-27) ["INTERNATIONAL ORGANISATION FOR STANDARDISATION ORGANISATION INTERNATIONALE DE NORMALISATION ISO"](https://web.archive.org/web/20100726103705/http://mpeg.chiariglione.org/meetings/paris94/paris_press.htm). 26 July 2010. Archived from [the original](http://mpeg.chiariglione.org/meetings/paris94/paris_press.htm) on 26 July 2010. Retrieved 7 May 2018.
28. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-jtc1-sc29_mpeg1_28-0) ISO/IEC JTC 1/SC 29 (2010-07-17). ["MPEG-1 (Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s)"](https://web.archive.org/web/20131231054907/http://kikaku.itscj.ipsj.or.jp/sc29/29w42911.htm). Archived from [the original](http://kikaku.itscj.ipsj.or.jp/sc29/29w42911.htm#MPEG-1) on 2013-12-31. Retrieved 2010-07-18.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: numeric names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_numeric_names:_authors_list))
29. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-29) ISO. ["ISO/IEC 11172-1:1993 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 1: Systems"](https://www.iso.org/standard/19180.html). [Archived](https://web.archive.org/web/20170830194543/https://www.iso.org/standard/19180.html) from the original on 2017-08-30. Retrieved 2016-11-11.
30. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-30) ISO. ["ISO/IEC 11172-2:1993 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 2: Video"](https://www.iso.org/standard/22411.html). [Archived](https://web.archive.org/web/20170830194202/https://www.iso.org/standard/22411.html) from the original on 2017-08-30. Retrieved 2016-11-11.
31. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-31) ISO. ["ISO/IEC 11172-3:1993 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 3: Audio"](https://www.iso.org/standard/22412.html). [Archived](https://web.archive.org/web/20170515194520/https://www.iso.org/standard/22412.html) from the original on 2017-05-15. Retrieved 2016-11-11.
32. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-32) ISO. ["ISO/IEC 11172-4:1995 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 4: Compliance testing"](https://www.iso.org/standard/22691.html). [Archived](https://web.archive.org/web/20170830191730/https://www.iso.org/standard/22691.html) from the original on 2017-08-30. Retrieved 2016-11-11.
33. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-33) ISO. ["ISO/IEC TR 11172-5:1998 – Information technology – Coding of moving pictures and associated audio for digital storage media at up to about 1,5 Mbit/s – Part 5: Software simulation"](https://www.iso.org/standard/25029.html). [Archived](https://web.archive.org/web/20170830193748/https://www.iso.org/standard/25029.html) from the original on 2017-08-30. Retrieved 2016-11-11.
34. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-video_resolution_34-0) Ozer, Jan (October 12, 2001), [*Choosing the Optimal Video Resolution: The MPEG-2 Player Market*](https://web.archive.org/web/20110607222623/http://www.extremetech.com/article2/0,1697,1153916,00.asp), [extremetech.com](https://en.wikipedia.org/wiki/Extremetech.com), archived from [the original](http://www.extremetech.com/article2/0,1697,1153916,00.asp) on June 7, 2011, retrieved 2016-11-11
35. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-snazzizone_35-0) [*Comparison between MPEG 1 & 2*](https://web.archive.org/web/20120210224333/http://www.snazzizone.com/TP09.html), archived from the original on 2012-02-10, retrieved 2016-11-11
36. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-36) [*MPEG 1 And 2 Compared*](https://web.archive.org/web/20051214085309/http://213.130.34.82/resources/technical/mpegcompared/index.htm), Pure Motion Ltd., 2003, archived from [the original](http://213.130.34.82/resources/technical/mpegcompared/index.htm) on 2005-12-14, retrieved 2008-04-09
37. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-37) Dave Singer (2007-11-09). ["homework\] summary of the video (and audio) codec discussion"](http://lists.w3.org/Archives/Public/public-html/2007Nov/0153.html). [Archived](https://web.archive.org/web/20161221201242/https://lists.w3.org/Archives/Public/public-html/2007Nov/0153.html) from the original on December 21, 2016. Retrieved November 11, 2016.
38. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-38) ["MPEG-1 Video Coding (H.261)"](https://web.archive.org/web/20170111080151/http://www.digitalpreservation.gov/formats/fdd/fdd000035.shtml). [Library of Congress](https://en.wikipedia.org/wiki/Library_of_Congress#Digitization), Digital Preservation. October 21, 2014. Archived from [the original](http://www.digitalpreservation.gov/formats/fdd/fdd000035.shtml) on January 11, 2017. Retrieved 2016-11-11.
39. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-39) ["ISO Standards and Patents"](http://www.iso.org/iso/standards_development/patents). [Archived](https://web.archive.org/web/20161115010724/http://www.iso.org/iso/standards_development/patents) from the original on 2016-11-15. Retrieved 2016-11-11. Search for 11172
40. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-40) ["archive.ph"](https://web.archive.org/web/20080916215441/http://www.kuro5hin.org/story/2008/7/18/232618/312). *archive.ph*. Archived from the original on 2008-09-16. Retrieved 2023-01-21.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: bot: original URL status unknown ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_bot:_original_URL_status_unknown))
41. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-41) ["\[gst-devel\] Can a MPEG-1 with Audio Layers 1&2 plugin be in plugins-good (patentwise)?"](https://sourceforge.net/mailarchive/message.php?msg_id=20163106). [SourceForge.net](https://en.wikipedia.org/wiki/SourceForge.net). 2008-08-23. [Archived](https://web.archive.org/web/20140202170602/http://sourceforge.net/mailarchive/message.php?msg_id=20163106) from the original on 2014-02-02. Retrieved 2016-11-11.
42. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-42) ["\[whatwg\] MPEG-1 subset proposal for HTML5 video codec"](https://web.archive.org/web/20110719183135/http://lists.whatwg.org/pipermail/whatwg-whatwg.org/2009-May/020015.html). *lists.whatwg.org*. Archived from [the original](https://lists.whatwg.org/pipermail/whatwg-whatwg.org/2009-May/020015.html) on 19 July 2011. Retrieved 11 January 2022.
43. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-43) ["Digital transmission system using subband coding of a digital signal"](https://patents.google.com/patent/US5214678). *[Google Patents](https://en.wikipedia.org/wiki/Google_Patents)*.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: deprecated archival service ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_deprecated_archival_service)) Filed: May 31, 1990, Granted May 25, 1993, Expires May 31, 2010?
44. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-44) ["MP3 (MPEG Layer III Audio Encoding)"](https://www.loc.gov/preservation/digital/formats/fdd/fdd000012.shtml). *www.loc.gov*. 2023-04-21. [Archived](https://web.archive.org/web/20170814015755/https://www.loc.gov/preservation/digital/formats/fdd/fdd000012.shtml) from the original on 2017-08-14. Retrieved 2023-09-24.
45. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-45) ["mp3"](https://www.iis.fraunhofer.de/en/ff/amm/prod/audiocodec/audiocodecs/mp3.html). *Fraunhofer Institute for Integrated Circuits IIS*. [Archived](https://web.archive.org/web/20180322183101/https://www.iis.fraunhofer.de/en/ff/amm/prod/audiocodec/audiocodecs/mp3.html) from the original on 22 March 2018. Retrieved 7 May 2018.
46. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-46) ["ISO Standards and Patents"](https://www.iso.org/iso-standards-and-patents.html). *ISO*. [Archived](https://web.archive.org/web/20190524164015/https://www.iso.org/iso-standards-and-patents.html) from the original on 24 May 2019. Retrieved 10 July 2019.
47. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-5) [7](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_audio_47-6) Grill, B.; Quackenbush, S. (October 2005), [*MPEG-1 Audio*](https://web.archive.org/web/20100430190803/http://mpeg.chiariglione.org/technologies/mpeg-1/mp01-aud/index.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/technologies/mpeg-1/mp01-aud/index.htm) on 2010-04-30
48. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-48) ["Compact Disc Interactive Full Functional Specification"](https://www.icdia.co.uk/docs/cdi_may94_r2.pdf#page=627) (PDF). *The New International CD-i Association*. May 1994. Retrieved 15 September 2026.
49. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg1_systems_49-0) Chiariglione, Leonardo, [*MPEG-1 Systems*](https://web.archive.org/web/20161112204902/http://mpeg.chiariglione.org/faq/mp1-sys/mp1-sys.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/faq/mp1-sys/mp1-sys.htm) on 2016-11-12, retrieved 2016-11-11
50. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-pack_header_50-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-pack_header_50-1) [*Pack Header*](https://dvd.sourceforge.net/dvdinfo/packhdr.html), [archived](https://web.archive.org/web/20161027171334/http://dvd.sourceforge.net/dvdinfo/packhdr.html) from the original on 2016-10-27, retrieved 2016-11-11
51. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-tutorial_stc_51-0) Fimoff, Mark; Bretl, Wayne E. (December 1, 1999), [*MPEG2 Tutorial*](http://www.bretl.com/mpeghtml/STC.HTM), [archived](https://web.archive.org/web/20161112144128/http://www.bretl.com/mpeghtml/STC.HTM) from the original on November 12, 2016, retrieved 2016-11-11
52. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-tutorial_pts_52-0) Fimoff, Mark; Bretl, Wayne E. (December 1, 1999), [*MPEG2 Tutorial*](http://www.bretl.com/mpeghtml/PTS.HTM), [archived](https://web.archive.org/web/20161105163559/http://www.bretl.com/mpeghtml/PTS.HTM) from the original on November 5, 2016, retrieved 2016-11-11
53. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-tutorial_dts_53-0) Fimoff, Mark; Bretl, Wayne E. (December 1, 1999), [*MPEG2 Tutorial*](http://www.bretl.com/mpeghtml/DTS.HTM), [archived](https://web.archive.org/web/20161105163603/http://www.bretl.com/mpeghtml/DTS.HTM) from the original on November 5, 2016, retrieved 2016-11-11
54. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-tutorial_vbv_54-0) Fimoff, Mark; Bretl, Wayne E. (December 1, 1999), [*MPEG2 Tutorial*](http://www.bretl.com/mpeghtml/VBV.HTM), [archived](https://web.archive.org/web/20161112144717/http://www.bretl.com/mpeghtml/VBV.HTM) from the original on November 12, 2016, retrieved 2016-11-11
55. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-smith_transcoding_55-0) Acharya, Soam; Smith, Brian (1998), [*Compressed Domain Transcoding of MPEG*](http://citeseer.ist.psu.edu/acharya98compressed.html), [Cornell University](https://en.wikipedia.org/wiki/Cornell_University), [IEEE Computer Society](https://en.wikipedia.org/wiki/IEEE_Computer_Society), [IEEE](https://en.wikipedia.org/wiki/IEEE) International Conference on Multimedia Computing and Systems, p. 3, [archived](http://archive.wikiwix.com/cache/20110223164151/http://citeseer.ist.psu.edu/acharya98compressed.html) from the original on 2011-02-23, retrieved 2016-11-11`{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
:  CS1 maint: miscellaneous url ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_miscellaneous_url)) – (Requires clever reading: says quantization matrices differ, but those are just defaults, and selectable)([registration required](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Access_to_sources))
56. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-hp_transcoding_56-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-hp_transcoding_56-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-hp_transcoding_56-2) Wee, Susie J.; Vasudev, Bhaskaran; Liu, Sam (March 13, 1997), [*Transcoding MPEG Video Streams in the Compressed Domain*](https://web.archive.org/web/20070817191927/http://www.hpl.hp.com/personal/Susie_Wee/PAPERS/hpidc97/hpidc97.html), [Hewlett-Packard](https://en.wikipedia.org/wiki/Hewlett-Packard), archived from [the original](http://www.hpl.hp.com/personal/Susie_Wee/PAPERS/hpidc97/hpidc97.html) on 2007-08-17, retrieved 2016-11-11
57. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-57) ["BMRC"](https://web.archive.org/web/20090503020732/http://bmrc.berkeley.edu/frame/research/mpeg/mpeg_overview.html). Archived from [the original](http://bmrc.berkeley.edu/frame/research/mpeg/mpeg_overview.html) on 2009-05-03. Retrieved 2009-05-03.
58. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg_audio_faq_58-5) Thom, D.; Purnhagen, H. (October 1998), [*MPEG Audio FAQ Version 9*](https://web.archive.org/web/20100218081343/http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm) on 2010-02-18, retrieved 2016-11-11
59. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-59) [*MPEG Audio Frame Header*](https://web.archive.org/web/20150208104604/http://www.mpgedit.org/mpgedit/mpeg_format/mpeghdr.htm), archived from [the original](http://www.mpgedit.org/mpgedit/mpeg_format/mpeghdr.htm) on 2015-02-08, retrieved 2016-11-11
60. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-60) ["Audio Standard: MPEG-2 Part number: 3"](https://mpeg.chiariglione.org/standards/mpeg-2/audio). [Archived](https://web.archive.org/web/20240204214525/https://mpeg.chiariglione.org/standards/mpeg-2/audio) from the original on 2024-02-04. Retrieved 2024-02-07.
61. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-telos_audio_61-5) Church, Steve, [*Perceptual Coding and MPEG Compression*](https://web.archive.org/web/20010508092243/http://www.telos-systems.com/techtalk/mpeg/default.htm), NAB Engineering Handbook, [Telos Systems](https://en.wikipedia.org/wiki/Telos_Systems), archived from [the original](http://www.telos-systems.com/techtalk/mpeg/default.htm) on 2001-05-08, retrieved 2008-04-09
62. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-1) [3](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-2) [4](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-3) [5](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-4) [6](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-5) [7](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-6) [8](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-7) [9](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-8) [10](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-audio_tutorial_62-9) Pan, Davis (Summer 1995), [*A Tutorial on MPEG/Audio Compression*](https://web.archive.org/web/20040919073530/https://www.cs.columbia.edu/~coms6181/slides/6R/mpegaud.pdf) (PDF), IEEE MultiMedia Journal, p. 8, archived from [the original](https://www.cs.columbia.edu/~coms6181/slides/6R/mpegaud.pdf) (PDF) on 2004-09-19, retrieved 2008-04-09
63. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-smith_transcoding_survey_63-0) Smith, Brian (1996), [*A Survey of Compressed Domain Processing Techniques*](http://citeseer.ist.psu.edu/257196.html), [Cornell University](https://en.wikipedia.org/wiki/Cornell_University), p. 7, [archived](http://archive.wikiwix.com/cache/20110223164151/http://citeseer.ist.psu.edu/257196.html) from the original on 2011-02-23, retrieved 2008-04-09`{{`[citation](https://en.wikipedia.org/wiki/Template:Citation)}}
:  CS1 maint: miscellaneous url ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_miscellaneous_url))([registration required](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Access_to_sources))
64. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-twolame_psycho_64-0) Cheng, Mike, [*Psychoacoustic Models in TwoLAME*](http://www.twolame.org/doc/psycho.html), twolame.org, [archived](https://web.archive.org/web/20161022063134/http://www.twolame.org/doc/psycho.html) from the original on 2016-10-22, retrieved 2016-11-11
65. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-65) Grill, B.; Quackenbush, S. (October 2005), [*MPEG-1 Audio*](https://web.archive.org/web/20080427195833/http://www.chiariglione.org/mpeg/technologies/mp01-aud/index.htm), archived from [the original](http://www.chiariglione.org/mpeg/technologies/mp01-aud/index.htm) on 2008-04-27, retrieved 2016-11-11
66. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-joint_stereo_spatial_66-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-joint_stereo_spatial_66-1) Herre, Jurgen (October 5, 2004), [*From Joint Stereo to Spatial Audio Coding*](https://web.archive.org/web/20060405112352/http://dafx04.na.infn.it/WebProc/Proc/P_157.pdf) (PDF), International Conference on Digital Audio Effects, p. 2, archived from [the original](http://dafx04.na.infn.it/WebProc/Proc/P_157.pdf) (PDF) on April 5, 2006, retrieved 2008-04-17
67. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-67) C.Grewin, and T.Ryden, *Subjective Assessments on Low Bit-rate Audio Codecs*, Proceedings of the 10th International AES Conference, pp 91 - 102, London 1991
68. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-68) J. Johnston, *Estimation of Perceptual Entropy Using Noise Masking Criteria,* in Proc. ICASSP-88, pp. 2524-2527, May 1988.
69. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-69) J. Johnston, *Transform Coding of Audio Signals Using Perceptual Noise Criteria,* IEEE Journal on Select Areas in Communications, vol. 6, no. 2, pp. 314-323, Feb. 1988.
70. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-70) Wustenhagen et al., *Subjective Listening Test of Multi-channel Audio Codecs*, AES 105th Convention Paper 4813, San Francisco 1998
71. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-ebu_surround_test_2007_71-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-ebu_surround_test_2007_71-1) B/MAE Project Group (September 2007), [*EBU evaluations of multichannel audio codecs*](https://web.archive.org/web/20081030043259/http://www.ebu.ch/CMSimages/en/tec_doc_t3324-2007_tcm6-53801.pdf) (PDF), [European Broadcasting Union](https://en.wikipedia.org/wiki/European_Broadcasting_Union), archived from [the original](http://www.ebu.ch/CMSimages/en/tec_doc_t3324-2007_tcm6-53801.pdf) (PDF) on 2008-10-30, retrieved 2008-04-09
72. [1](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-stereo_aac_tests_72-0) [2](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-stereo_aac_tests_72-1) Meares, David; Watanabe, Kaoru; Scheirer, Eric (February 1998), [*Report on the MPEG-2 AAC Stereo Verification Tests*](https://web.archive.org/web/20080414072345/http://sound.media.mit.edu/mpeg4/audio/public/w2006.pdf) (PDF), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), p. 18, archived from [the original](http://sound.media.mit.edu/mpeg4/audio/public/w2006.pdf) (PDF) on April 14, 2008, retrieved 2016-11-11
73. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-perceptual_coding_73-0) Painter, Ted; Spanias, Andreas (April 2000), [*Perceptual Coding of Digital Audio (Proceedings of the IEEE, VOL. 88, NO. 4)*](https://web.archive.org/web/20060916012236/http://www.ee.columbia.edu/~marios/courses/e6820y02/project/papers/Perceptual%20coding%20of%20digital%20audio%20.pdf) (PDF), [Proceedings of the IEEE](https://en.wikipedia.org/wiki/Proceedings_of_the_IEEE), archived from [the original](http://www.ee.columbia.edu/~marios/courses/e6820y02/project/papers/Perceptual%20coding%20of%20digital%20audio%20.pdf) (PDF) on September 16, 2006, retrieved 2016-11-11
74. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-lame_ms_74-0) Amorim, Roberto (September 19, 2006), [*GPSYCHO - Mid/Side Stereo*](https://lame.sourceforge.net/ms_stereo.php), [LAME](https://en.wikipedia.org/wiki/LAME), [archived](https://web.archive.org/web/20161216140230/http://lame.sourceforge.net/ms_stereo.php) from the original on December 16, 2016, retrieved 2016-11-11
75. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-audio-faq-bc_75-0) ISO (October 1998). ["MPEG Audio FAQ Version 9 – MPEG-1 and MPEG-2 BC"](https://web.archive.org/web/20100218081343/http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm). ISO. Archived from [the original](http://mpeg.chiariglione.org/faq/mp1-aud/mp1-aud.htm) on 2010-02-18. Retrieved 2016-11-11.
76. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-audio_76-0) D. Thom, H. Purnhagen, and the MPEG Audio Subgroup (October 1998). ["MPEG Audio FAQ Version 9 - MPEG Audio"](https://web.archive.org/web/20110807233226/http://mpeg.chiariglione.org/faq/audio.htm). Archived from [the original](http://mpeg.chiariglione.org/faq/audio.htm) on 2011-08-07. Retrieved 2016-11-11.`{{`[cite web](https://en.wikipedia.org/wiki/Template:Cite_web)}}
:  CS1 maint: multiple names: authors list ([link](https://en.wikipedia.org/wiki/Category:CS1_maint:_multiple_names:_authors_list))
77. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-mpeg-bc_77-0) MPEG.ORG. ["AAC"](https://web.archive.org/web/20070831110756/http://www.mpeg.org/MPEG/audio/aac.html). Archived from [the original](http://www.mpeg.org/MPEG/audio/aac.html) on 2007-08-31. Retrieved 2009-10-28.
78. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-iso13818-7-2006-pdf_78-0) ISO (2006-01-15), [*ISO/IEC 13818-7, Fourth edition, Part 7 – Advanced Audio Coding (AAC)*](http://webstore.iec.ch/preview/info_isoiec13818-7%7Bed4.0%7Den.pdf) (PDF), [archived](https://web.archive.org/web/20090306055335/http://webstore.iec.ch/preview/info_isoiec13818-7%7Bed4.0%7Den.pdf) (PDF) from the original on 2009-03-06, retrieved 2016-11-11
79. [↑](http://en.wikipedia.org/wiki/MPEG-1#cite_ref-singapore94_79-0) Chiariglione, Leonardo (November 11, 1994), [*Press Release*](https://web.archive.org/web/20100808100029/http://mpeg.chiariglione.org/meetings/singapore94/singapore_press.htm), [ISO](https://en.wikipedia.org/wiki/International_Organization_for_Standardization)/[IEC](https://en.wikipedia.org/wiki/International_Electrotechnical_Commission), archived from [the original](http://mpeg.chiariglione.org/meetings/singapore94/singapore_press.htm) on August 8, 2010, retrieved 2008-04-09

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG-1&action=edit&section=39)\]

- [Official Web Page of the Moving Picture Experts Group (MPEG) a working group of ISO/IEC](https://mpeg.chiariglione.org/) [Archived](https://web.archive.org/web/20171207055249/http://mpeg.chiariglione.org/) 2017-12-07 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [MPEG Industry Forum Organization](https://www.mpegif.org/) [Archived](https://web.archive.org/web/20040830162422/http://www.mpegif.org/) 2004-08-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [Source Code to Implement MPEG-1](<https://standards.iso.org/ittf/PubliclyAvailableStandards/c025029_ISO_IEC_TR_11172-5_1998(E)_Software_Simulation.zip>) [Archived](<https://web.archive.org/web/20061230121352/http://standards.iso.org/ittf/PubliclyAvailableStandards/c025029_ISO_IEC_TR_11172-5_1998(E)_Software_Simulation.zip>) 2006-12-30 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [A simple, concise explanation from Berkeley Multimedia Research Center](https://web.archive.org/web/20090503020732/http://bmrc.berkeley.edu/frame/research/mpeg/mpeg_overview.html)
