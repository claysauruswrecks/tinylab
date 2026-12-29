---
source_url: http://en.wikipedia.org/wiki/MPEG_transport_stream
ingested: 2026-12-28
kind: web-capture
title: "MPEG transport stream"
sha256: f909d893b431e3e22314070061695758faaddc8986182d3117bcd7346d38a78a
---
# MPEG transport stream

| MPEG Transport Stream |  | 
|---|---|
| [Filename extension](https://en.wikipedia.org/wiki/Filename_extension) | .ts, .tsv, .tsa, .m2t<sup>[\[1\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-1)</sup> | 
| [Internet media type](https://en.wikipedia.org/wiki/Media_type) | video/MP2T<sup>[\[2\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-2)</sup> | 
| [Uniform Type Identifier (UTI)](https://en.wikipedia.org/wiki/Uniform_Type_Identifier) | public.mpeg-2-transport-stream <sup>[\[3\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-3)</sup> | 
| Developed by | [MPEG](https://en.wikipedia.org/wiki/MPEG) | 
| Initial release | 10 July 1995 <sup>[\[4\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-itu-spec-4)</sup> | 
| [Latest release](https://en.wikipedia.org/wiki/Software_release_life_cycle) | ISO/IEC 13818-1:2022 September 2022 | 
| Type of format | [Container format](https://en.wikipedia.org/wiki/Container_format) | 
| [Container for](https://en.wikipedia.org/wiki/Container_format) | Audio, video, data | 
| Extended to | [M2TS](https://en.wikipedia.org/wiki/M2TS), [TOD](<https://en.wikipedia.org/wiki/MOD_and_TOD_(video_format)>) | 
| [Standard](https://en.wikipedia.org/wiki/International_standard) | ISO/IEC 13818-1, ITU-T Recommendation H.222.0 <sup>[\[4\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-itu-spec-4)</sup> | 
| [Open format](https://en.wikipedia.org/wiki/Open_file_format)? | Yes | 
| [Free format](https://en.wikipedia.org/wiki/Open_standard#Comparison_of_definitions)? | Yes <sup>[\[5\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-5)</sup> | 

**MPEG transport stream** (**[MPEG](https://en.wikipedia.org/wiki/MPEG)-TS**, **MTS**) or simply **transport stream** (**TS**) is a standard [digital container format](https://en.wikipedia.org/wiki/Digital_container_format) for transmission and storage of [audio](https://en.wikipedia.org/wiki/Digital_audio), [video](https://en.wikipedia.org/wiki/Digital_video), and [Program and System Information Protocol](https://en.wikipedia.org/wiki/Program_and_System_Information_Protocol) (PSIP) data.<sup>[\[6\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-afterdawn-ts-6)</sup> It is used in broadcast systems such as [DVB](https://en.wikipedia.org/wiki/DVB), [ATSC](https://en.wikipedia.org/wiki/ATSC) and [IPTV](https://en.wikipedia.org/wiki/IPTV).

Transport stream specifies a container format encapsulating [packetized elementary streams](https://en.wikipedia.org/wiki/Packetized_elementary_stream), with [error correction](https://en.wikipedia.org/wiki/Error_correction) and [synchronization pattern](https://en.wikipedia.org/wiki/Synchronization_pattern) features for maintaining transmission integrity when the [communication channel](https://en.wikipedia.org/wiki/Communication_channel) carrying the stream is [degraded](<https://en.wikipedia.org/wiki/Degradation_(telecommunications)>).

Transport streams differ from the similarly named [MPEG program stream](https://en.wikipedia.org/wiki/MPEG_program_stream) in several important ways: program streams are designed for reasonably reliable media, such as discs (like [DVDs](https://en.wikipedia.org/wiki/DVD)), while transport streams are designed for less [reliable](<https://en.wikipedia.org/wiki/Reliability_(computer_networking)>) transmission, namely [terrestrial](https://en.wikipedia.org/wiki/Terrestrial_television) or [satellite broadcast](https://en.wikipedia.org/wiki/Satellite_television). Further, a transport stream may carry multiple programs.

Transport stream is specified in *[MPEG-2](https://en.wikipedia.org/wiki/MPEG-2) Part 1, Systems*, formally known as *[ISO/IEC](https://en.wikipedia.org/wiki/ISO/IEC) standard 13818-1* or *[ITU-T](https://en.wikipedia.org/wiki/ITU-T) Rec. H.222.0*.[\[4\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-itu-spec-4)

## Overview

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=1)\]

A transport stream encapsulates a number of other substreams, often [packetized elementary streams](https://en.wikipedia.org/wiki/Packetized_elementary_stream) (PESs) which in turn wrap the [main data stream](https://en.wikipedia.org/wiki/Elementary_stream) using the MPEG codec or any number of non-MPEG codecs (such as [AC3](https://en.wikipedia.org/wiki/Dolby_Digital) or [DTS](<https://en.wikipedia.org/wiki/DTS_(sound_system)>) audio, and [MJPEG](https://en.wikipedia.org/wiki/MJPEG) or [JPEG 2000](https://en.wikipedia.org/wiki/JPEG_2000) video), text and pictures for subtitles, tables identifying the streams, and even broadcaster-specific information such as an [electronic program guide](https://en.wikipedia.org/wiki/Electronic_program_guide). Many streams are often mixed together, such as several different television channels, or multiple [angles](https://en.wikipedia.org/wiki/DVD-Video#Chapters_and_angles) of a movie.

Each stream is chopped into (at most) 188-byte sections and interleaved together.  Due to the tiny packet size, streams can be interleaved with less latency and greater error resilience compared to [program streams](https://en.wikipedia.org/wiki/MPEG_program_stream) and other common containers such as [AVI](https://en.wikipedia.org/wiki/Audio_Video_Interleave), [MOV](https://en.wikipedia.org/wiki/QuickTime_File_Format)/[MP4](https://en.wikipedia.org/wiki/MP4), and [MKV](https://en.wikipedia.org/wiki/Matroska), which generally wrap each frame into one packet. This is particularly important for videoconferencing, where large frames may introduce unacceptable audio delay.

Transport streams tend to be broadcast as [constant bitrate](https://en.wikipedia.org/wiki/Constant_bitrate) (CBR) and filled with padding bytes when not enough data exists.[\[a\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-7)

## Elements

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=2)\]

### Packet

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=3)\]

A [network packet](https://en.wikipedia.org/wiki/Network_packet) is the basic unit of data in a transport stream, and a transport stream is merely a sequence of packets. Each packet starts with a [sync byte](https://en.wikipedia.org/wiki/Sync_byte) and a [header](<https://en.wikipedia.org/wiki/Header_(computing)>), which may be followed by optional additional headers; the rest of the packet consists of [payload](<https://en.wikipedia.org/wiki/Payload_(computing)>). All header fields are read as [big-endian](https://en.wikipedia.org/wiki/Endianness#Big-endian). Packets are 188 bytes in length, but the communication medium may add additional information.<sup>[\[b\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-9)</sup> The 188-byte packet size was originally chosen for compatibility with [Asynchronous Transfer Mode (ATM) systems](https://en.wikipedia.org/wiki/Asynchronous_Transfer_Mode).[\[8\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-10)[\[9\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-11)

| Partial transport stream packet format |  |  |  | 
|---|---|---|---|
| Name | Number of bits | [Bitmask](https://en.wikipedia.org/wiki/Bitmask) ([big-endian](https://en.wikipedia.org/wiki/Big-endian)) | Description | 
|---|---|---|---|
| *4-byte Transport Stream Header* |  |  |  | 
| [Sync byte](https://en.wikipedia.org/wiki/Sync_byte) | 8 | `0xff000000` | Bit pattern of 0x47 (ASCII char 'G') | 
| Transport error indicator (TEI) | 1 | `0x800000` | Set when a [demodulator](https://en.wikipedia.org/wiki/Demodulator) can't correct errors from FEC data; indicating the packet is corrupt.<sup>[\[10\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-12)</sup> | 
| Payload unit start indicator (PUSI) | 1 | `0x400000` | Set when this packet contains the first byte of a new payload unit. For [PSI](https://en.wikipedia.org/wiki/Program-specific_information) packet data, the first byte of the payload will indicate where this new payload unit starts. For [PES](https://en.wikipedia.org/wiki/Packetized_elementary_stream) packet data, the new PES packet shall start at the start of the payload.<sup>[\[11\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-13)</sup> This field allows a receiver that started reading mid transmission to know when it can start extracting data. | 
| Transport priority | 1 | `0x200000` | Set when the current packet has a higher priority than other packets with the same PID. | 
| PID | 13 | `0x1fff00` | Packet Identifier, describing the payload data. | 
| Transport scrambling control (TSC) | 2 | `0xc0` | '00' = Not scrambled. For [DVB-CSA](https://en.wikipedia.org/wiki/DVB-CSA) and [ATSC DES](https://en.wikipedia.org/wiki/Data_Encryption_Standard) only:[\[12\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-14) '01' (0x40) = Reserved for future use '10' (0x80) = Scrambled with even key '11' (0xC0) = Scrambled with odd key | 
| Adaptation field control | 2 | `0x30` | 01 – no adaptation field, payload only, 10 – adaptation field only, no payload, 11 – adaptation field followed by payload, 00 – RESERVED for future use [\[13\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-15) | 
| Continuity counter | 4 | `0xf` | Sequence number of payload packets (0x00 to 0x0F) within each stream (except PID 8191) Incremented per-PID, only when a payload flag is set. | 
| *Optional fields* |  |  |  | 
| Adaptation field | variable |  | Present if *adaptation field control* is 10 or 11. See below for format. | 
| [Payload](<https://en.wikipedia.org/wiki/Payload_(computing)>) data | variable |  | Present if *adaptation field control* is 01 or 11. Payload may be PES packets, program specific information (below), or other data. | 

| Adaptation field format |  |  |  | 
|---|---|---|---|
| Name | Number of bits | Bitmask | Description | 
|---|---|---|---|
| Adaptation field length | 8 |  | Number of bytes in the adaptation field immediately following this byte | 
| Discontinuity indicator | 1 | `0x80` | Set if current TS packet is in a discontinuity state with respect to either the continuity counter or the program clock reference | 
| Random access indicator | 1 | `0x40` | Set when the stream may be decoded without errors from this point | 
| [Elementary stream](https://en.wikipedia.org/wiki/Elementary_stream) priority indicator | 1 | `0x20` | Set when this stream should be considered "high priority" | 
| PCR flag | 1 | `0x10` | Set when PCR field is present | 
| OPCR flag | 1 | `0x08` | Set when OPCR field is present | 
| Splicing point flag | 1 | `0x04` | Set when splice countdown field is present | 
| Transport private data flag | 1 | `0x02` | Set when transport private data is present | 
| Adaptation field extension flag | 1 | `0x01` | Set when adaptation extension data is present | 
| *Optional fields* |  |  |  | 
| PCR | 48 |  | Program clock reference, stored as 33 bits base, 6 bits reserved, 9 bits extension. The value is calculated as base \* 300 + extension. | 
| OPCR | 48 |  | Original Program clock reference. Helps when one TS is copied into another | 
| Splice countdown | 8 |  | Indicates how many TS packets from this one a splicing point occurs ( [Two's complement](https://en.wikipedia.org/wiki/Two's_complement) signed; may be negative) | 
| Transport private data length | 8 |  | The length of the following field | 
| Transport private data | variable |  | Private data | 
| Adaptation extension | variable |  | See below | 
| Stuffing bytes | variable |  | Always `0xFF` | 

| Adaptation extension format |  |  |  | 
|---|---|---|---|
| Name | Number of bits | Bitmask | Description | 
|---|---|---|---|
| Adaptation extension length | 8 | `0xff00` | The length of the header | 
| Legal time window (LTW) flag | 1 | `0x0080` |  | 
| Piecewise rate flag | 1 | `0x0040` |  | 
| Seamless splice flag | 1 | `0x0020` |  | 
| Reserved | 5 | `0x001f` |  | 
| *Optional fields* |  |  |  | 
| **LTW flag set** (2 bytes) |  |  |  | 
| LTW valid flag | 1 | `0x8000` |  | 
| LTW offset | 15 | `0x7fff` | Extra information for rebroadcasters to determine the state of buffers when packets may be missing. | 
| **Piecewise flag set** (3 bytes) |  |  |  | 
| Reserved | 2 | `0xc00000` |  | 
| Piecewise rate | 22 | `0x3fffff` | The rate of the stream, measured in 188-byte packets, to define the end-time of the LTW. | 
| **Seamless splice flag set** (5 bytes) |  |  |  | 
| Splice type | 4 | `0xf000000000` | Indicates the parameters of the H.262 splice. | 
| DTS next access unit | 36 | `0x0efffefffe` | The PES DTS of the splice point. Split up as multiple fields, 1 marker bit (0x1), 15 bits, 1 marker bit, 15 bits, and 1 marker bit, for 33 data bits total. | 

| Payload format |  |  |  | 
|---|---|---|---|
| Name | Number of bits | Bitmask | Description | 
|---|---|---|---|
| Payload Pointer (optional) | 8 | 0xff | Present only if the Payload Unit Start Indicator (PUSI) flag is set, and the packet data type is PSI (not PES). It gives the index after this byte at which the new payload unit starts. Any payload byte before the index is part of the previous payload unit. | 
| Actual Payload | variable |  | The content of the payload. | 

### Packet identifier (PID)

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=4)\]

Each table or elementary stream in a transport stream is identified by a 13-bit packet identifier (PID). A [demultiplexer](https://en.wikipedia.org/wiki/Inverse_multiplexer) extracts elementary streams from the transport stream in part by looking for packets identified by the same PID. In most applications, [time-division multiplexing](https://en.wikipedia.org/wiki/Time-division_multiplexing) will be used to decide how often a particular PID appears in the transport stream.

| Packet identifiers in use |  |  | 
|---|---|---|
| Decimal | Hexadecimal | Description | 
|---|---|---|
| 0 | 0x0000 | Program association table (PAT) contains a directory listing of all program map tables | 
| 1 | 0x0001 | [Conditional access](https://en.wikipedia.org/wiki/Conditional_access) table (CAT) contains a directory listing of all ITU-T Rec. H.222 entitlement management message streams used by program map tables | 
| 2 | 0x0002 | Transport stream description table (TSDT) contains descriptors relating to the overall transport stream | 
| 3 | 0x0003 | IPMP control information table contains a directory listing of all ISO/IEC 14496-13 control streams used by program map tables | 
| 4–15 | 0x0004-0x000F | Reserved for future use | 
| 16–31 | 0x0010-0x001F | Used by [DVB](https://en.wikipedia.org/wiki/DVB) [metadata](https://en.wikipedia.org/wiki/Metadata)<sup>[\[14\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-PID_used_by_DVB-16)</sup> | 
| 32-8186 | 0x0020-0x1FFA | May be assigned as needed to program map tables, elementary streams and other data tables | 
| 8187 | 0x1FFB | Used by [DigiCipher 2](https://en.wikipedia.org/wiki/DigiCipher_2)/[ATSC](https://en.wikipedia.org/wiki/ATSC) MGT [metadata](https://en.wikipedia.org/wiki/Metadata) | 
| 8188–8190 | 0x1FFC-0x1FFE | May be assigned as needed to program map tables, elementary streams and other data tables | 
| 8191 | 0x1FFF | Null Packet (used for fixed bandwidth padding) | 

### Programs

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=5)\]

Transport stream has a concept of *programs*. Every program is described by a program map table (PMT). The elementary streams associated with that program have PIDs listed in the PMT. Another PID is associated with the PMT itself. For instance, a transport stream used in digital television might contain three programs to represent three television channels. Suppose each channel consists of one video stream, one or two audio streams, and any necessary metadata. A [receiver](https://en.wikipedia.org/wiki/ATSC_tuner) wishing to decode one of the three channels merely has to decode the payloads of each PID associated with its program. It can discard the contents of all other PIDs. A transport stream with more than one program is referred to as a multi-program transport stream (MPTS). A single program transport stream is referred to as a single-program transport stream (SPTS).

### Program specific information

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=6)\]

There are 4 program-specific information (PSI) tables: program association (PAT), program map (PMT), conditional access (CAT), and network information (NIT). The MPEG-2 specification does not specify the format of the CAT and NIT.

### PCR

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=7)\]

To enable a decoder to present synchronized content, such as audio tracks matching the associated video, at least once each 100 ms, a *program clock reference* (PCR) is transmitted in the adaptation field of an MPEG-2 transport stream packet. The PID with the PCR for an MPEG-2 program is identified by the *pcr\_pid* value in the associated PMT. The value of the PCR, when properly used, is employed to generate a *system\_timing\_clock* in the decoder. The system time clock (STC) decoder, when properly implemented, provides a highly accurate time base that is used to synchronize audio and video elementary streams. Timing in MPEG-2 references this clock. For example, the [presentation time stamp](https://en.wikipedia.org/wiki/Presentation_time_stamp) (PTS) is intended to be relative to the PCR. The first 33 bits are based on a 90 kHz clock. The last 9 bits are based on a 27 MHz clock. The maximum jitter permitted for the PCR is +/- 500 ns.

### Null packets

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=8)\]

Some transmission schemes, such as those in [ATSC](https://en.wikipedia.org/wiki/ATSC) and [DVB](https://en.wikipedia.org/wiki/DVB), impose strict constant bitrate requirements on the transport stream. In order to ensure that the stream maintains a constant bitrate, a multiplexer may need to insert some additional packets. The PID 0x1FFF is reserved for this purpose. The null packets have a payload that is filled with 0xFF, and the receiver is expected to ignore its contents.[\[15\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-17)

## M2TS

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=9)\]

Transport Stream was originally designed for broadcast. Later, it was adapted for use with digital video cameras, recorders and players by adding a 4-byte timecode (TC) field to the standard 188-byte packets, resulting in a 192-byte packet.[\[16\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-av-18)<sup>[\[17\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-bdre-19)</sup> This is what is informally called [M2TS](https://en.wikipedia.org/wiki/M2TS) stream,  commonly found in [HDV](https://en.wikipedia.org/wiki/HDV) cameras. The timecode allows quick access to any part of the stream, either from a media player or from a non-linear video editing system.[\[18\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-20)

### Use in digital video cameras

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=10)\]

JVC called M2TS "[TOD](https://en.wikipedia.org/wiki/MOD_and_TOD)"<sup>[\[c\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-21)</sup> when used in HDD-based camcorders like [GZ-HD7](https://en.wikipedia.org/wiki/JVC_GZ-HD7).[\[19\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-22)<sup>[\[20\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-23)</sup>  It is also used to synchronize video streams from several cameras in a [multiple-camera setup](https://en.wikipedia.org/wiki/Multiple-camera_setup).

### Use in Blu-ray

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=11)\]

Blu-ray Disc video titles authored with menu support are in the [Blu-ray Disc Movie](https://en.wikipedia.org/wiki/Blu-ray_Disc_Movie) (BDMV) format and contain audio, video, and other streams in a BDAV container, which is based on the M2TS format.[\[21\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bdvm-24)<sup>[\[22\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bdav-25)</sup> The [Blu-ray Disc Association](https://en.wikipedia.org/wiki/Blu-ray_Disc_Association) calls it "[BDAV MPEG-2 transport stream](https://en.wikipedia.org/wiki/.m2ts)".<sup>[\[16\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-av-18)</sup>  Blu-ray Disc video uses these modified MPEG-2 transport streams, compared to DVD's program streams that don't have the extra transport overhead.

There is also the BDAV (Blu-ray Disc Audio/Visual) format, the consumer-oriented alternative to the BDMV format used for movie releases. The BDAV format is used on [Blu-ray Disc recordable](https://en.wikipedia.org/wiki/Blu-ray_Disc_recordable) for audio/video recording.[\[22\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bdav-25)<sup>[\[d\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-27)</sup> Blu-ray Disc employs the MPEG-2 transport stream recording method. This enables transport streams of a BDAV converted digital broadcast to be recorded as they are with minimal alteration of the packets.<sup>[\[17\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-bdre-19)</sup> It also enables simple stream cut style editing of a BDAV converted digital broadcast that is recorded as is and where the data can be edited just by discarding unwanted packets from the stream. Although it is quite natural, a function for high-speed and easy-to-use retrieval is built in.[\[17\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-bdre-19)[\[24\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-28)

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=12)\]

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=13)\]

1. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-7) The [Blu-ray](https://en.wikipedia.org/wiki/Blu-ray) format does not require CBR.
2. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-9) [Forward error correction](https://en.wikipedia.org/wiki/Forward_error_correction) is added by [ISDB](https://en.wikipedia.org/wiki/ISDB) and [DVB](https://en.wikipedia.org/wiki/DVB) (16 bytes) and [ATSC](https://en.wikipedia.org/wiki/ATSC) (20 bytes),<sup>[\[7\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-8)</sup> while the [M2TS](https://en.wikipedia.org/wiki/M2TS) format prefixes packets with a 4-byte copyright and timestamp tag.
3. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-21) Possibly an abbreviation for "Transport stream on disc".
4. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-27) Filename extension [.m2ts](https://en.wikipedia.org/wiki/.m2ts) is used on Blu-ray Disc video files which contain an incompatible BDAV MPEG-2 transport stream due to the four additional octets added to every packet.<sup>[\[16\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bda-av-18)</sup><sup>[\[23\]](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_note-bdav-videohelp-26)</sup>

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=14)\]

1. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-1) ["TVNT.net - Le forum de la TNT • \[Topic Unique\] Akira DHB-B31HDR - Double tuner enregistreur TNT HD - MKV - DIVX - DTS : Les adaptateurs pour recevoir la TNT gratuite en SD ou HD"](http://www.tvnt.net/forum/akira-dhb-b31hdr-double-tuner-enregistreur-tnt-hd-mkv-divx-dts-t26336.html). *www.tvnt.net*.
2. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-2) [*MIME Type Registration of RTP Payload Formats*](https://www.rfc-editor.org/rfc/rfc3555). [IETF](https://en.wikipedia.org/wiki/Internet_Engineering_Task_Force). July 2003. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.17487/RFC3555](https://doi.org/10.17487%2FRFC3555). [RFC](<https://en.wikipedia.org/wiki/RFC_(identifier)>) [3555](https://www.rfc-editor.org/rfc/rfc3555).
3. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-3) ["mpeg2TransportStream"](https://developer.apple.com/documentation/uniformtypeidentifiers/uttype/3551535-mpeg2transportstream). *Apple Developer Documentation*. [Apple Inc](https://en.wikipedia.org/wiki/Apple_Inc).
4. [1](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-itu-spec_4-0) [2](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-itu-spec_4-1) [3](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-itu-spec_4-2) ITU-T (October 2014). ["Recommendation H.222.0 (10/14)"](http://www.itu.int/rec/T-REC-H.222.0-201410-I/en).
5. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-5) [*MPEG-2 Encoding Family*](https://www.loc.gov/preservation/digital/formats/fdd/fdd000335.shtml) (Full draft). Sustainability of Digital Formats. Washington, D.C.: Library of Congress. 14 February 2012. Retrieved 13 December 2021. Licenses pertain to tools and not to streams or files per se.
6. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-afterdawn-ts_6-0) ["MPEG-2 Transport Stream"](http://www.afterdawn.com/glossary/term.cfm/mpeg2_transport_stream). *AfterDawn.com*. Retrieved 8 June 2010.
7. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-8) ["ATSC transmission"](http://broadcastengineering.com/infrastructure/Atsc-transmission-digital-20050620/). *Broadcastengineering.com*. 20 June 2005. Retrieved 17 May 2012.
8. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-10) ["MPEG Systems FAQ"](https://web.archive.org/web/20120509115745/http://mpeg.chiariglione.org/faq/mp2-sys/mp2-sys.htm#mp2-12). *Mpeg.chiariglione.org*. Archived from [the original](http://mpeg.chiariglione.org/faq/mp2-sys/mp2-sys.htm#mp2-12) on 9 May 2012. Retrieved 17 May 2012.
9. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-11) ["ATSC MPEG Transport Stream Monitor"](https://web.archive.org/web/20121203054329/http://www.tek.com/datasheet/atsc-mpeg-transport-stream-monitor). *Tek.com*. Archived from [the original](http://www.tek.com/datasheet/atsc-mpeg-transport-stream-monitor) on 3 December 2012. Retrieved 17 May 2012.
10. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-12) ["TSReader"](https://web.archive.org/web/20100327060631/http://www.coolstf.com/tsreader/support.html). *Coolstf.com*. 7 April 2008. Archived from [the original](http://www.coolstf.com/tsreader/support.html) on 27 March 2010. Retrieved 17 May 2012.
11. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-13) ["Information technology – Generic coding of moving pictures and associated audio information: systems"](https://www.itu.int/rec/dologin_pub.asp?lang=e&id=T-REC-H.222.0-200002-S!!PDF-E&type=items). February 2000.
12. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-14) ["Standards – DVB"](https://web.archive.org/web/20110313135150/http://www.dvb.org/technology/standards/a125_CSA3_dTR101289.v1.2.1.pdf) (PDF). *Dvb.org*. Archived from [the original](http://www.dvb.org/technology/standards/a125_CSA3_dTR101289.v1.2.1.pdf) (PDF) on 13 March 2011. Retrieved 11 September 2012.
13. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-15) Fairhurst, Gorry. ["MPEG-2 Transmission"](https://web.archive.org/web/20170813122328/http://www.abdn.ac.uk/erg/research/future-net/digital-video/mpeg2-trans.html). Archived from [the original](http://www.abdn.ac.uk/erg/research/future-net/digital-video/mpeg2-trans.html) on 13 August 2017. Retrieved 30 November 2018.
14. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-PID_used_by_DVB_16-0) "5.1.3 Coding of PID and table\_id fields". [*Digital Video Broadcasting (DVB); Specification for Service Information (SI) in DVB systems*](http://www.etsi.org/deliver/etsi_en/300400_300499/300468/01.13.01_40/en_300468v011301o.pdf) (PDF). EN. Vol. 300 468 (v1.13.1 ed.). 2012. p. 20. Retrieved 13 October 2016. `{{`[cite book](https://en.wikipedia.org/wiki/Template:Cite_book)}}
: `|website=` ignored ([help](https://en.wikipedia.org/wiki/Help:CS1_errors#periodical_ignored))
15. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-17) [*A Guide to MPEG Fundamentals and Protocol Analysis*](http://www.img.lx.it.pt/~fp/cav/Additional_material/MPEG2_overview.pdf) (PDF), Tektronix, p. 37, retrieved 23 April 2020
16. [1](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-av_18-0) [2](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-av_18-1) [3](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-av_18-2) [*BD ROM – Audio Visual Application Format Specifications*](https://web.archive.org/web/20201103093732/http://www.blu-raydisc.com/Assets/Downloadablefile/2b_bdrom_audiovisualapplication_0305-12955-15269.pdf) (PDF), Blu-ray Disc Association, March 2005, pp. 15–16, archived from [the original](http://www.blu-raydisc.com/Assets/Downloadablefile/2b_bdrom_audiovisualapplication_0305-12955-15269.pdf) (PDF) on 3 November 2020, retrieved 26 July 2009
17. [1](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-bdre_19-0) [2](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-bdre_19-1) [3](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda-bdre_19-2) [*BD-RE – Audiovisual Application Format Specification for BD-RE 2.1*](https://web.archive.org/web/20090206111829/http://www.blu-raydisc.com/Assets/Downloadablefile/BD-RE_Part3_V2.1_WhitePaper_080406-15271.pdf) (PDF), Blu-ray Disc Association, March 2008, archived from [the original](http://www.blu-raydisc.com/Assets/Downloadablefile/BD-RE_Part3_V2.1_WhitePaper_080406-15271.pdf) (PDF) on 6 February 2009
18. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-20) ["How MPEG-TS works"](http://forum.videohelp.com/threads/306126-HFS10-AVCHD-how-to-maintain-quality?p=1881643&viewfull=1#post1881643). *Forum.videohelp.com*. Retrieved 17 May 2012.<sup>\[*[self-published source?](https://en.wikipedia.org/wiki/Wikipedia:Verifiability#Self-published_sources)*\]</sup>
19. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-22) ["Steve Mullen, M2TS primer"](http://dvinfo.net/conf/showthread.php?t=105486). *Dvinfo.net*.
20. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-23) ["Working with JVC Everio MOD & TOD files"](https://web.archive.org/web/20081023045657/http://www.avchduser.com/articles/JVC_Everio_mod_files.jsp). Archived from the original on 23 October 2008.
21. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bdvm_24-0) Afterdawn.com [Glossary – BD-MV (Blu-ray Movie) and BDAV container](http://www.afterdawn.com/glossary/terms/bd-mv.cfm) [Archived](https://web.archive.org/web/20090218234755/http://www.afterdawn.com/glossary/terms/bd-mv.cfm) 18 February 2009 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine), Retrieved on 26 July 2009
22. [1](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bdav_25-0) [2](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bdav_25-1) Afterdawn.com [Glossary – BDAV container](http://www.afterdawn.com/glossary/terms/bdav.cfm), Retrieved on 26 July 2009
23. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bdav-videohelp_26-0) Videohelp.com [What is Blu-ray Disc and HD DVD?](http://www.videohelp.com/hd) [Archived](https://web.archive.org/web/20091224035325/http://www.videohelp.com/hd) 24 December 2009 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine), Retrieved on 26 July 2009
24. [↑](http://en.wikipedia.org/wiki/MPEG_transport_stream#cite_ref-bda_28-0) Blu-ray Disc Association (August 2004) [Blu-ray Disc Format, White paper](http://www.blu-raydisc.com/Assets/Downloadablefile/general_bluraydiscformat-15263.pdf) [Archived](https://web.archive.org/web/20090612042130/http://www.blu-raydisc.com/Assets/Downloadablefile/general_bluraydiscformat-15263.pdf) 12 June 2009 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine) (PDF) Page 22, Retrieved on 28 July 2009

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=MPEG_transport_stream&action=edit&section=15)\]

- [ITU-T H.222.0 | ISO/IEC 13818-1 Systems Spec Documents](http://www.itu.int/rec/T-REC-H.222.0)
- [Latest free copy of the spec, August 2023](https://www.itu.int/rec/T-REC-H.222.0-202308-S/en)
- [MPEG-4 Systems FAQ](http://mpeg.chiariglione.org/faq/mp4-sys/mp4-sys.htm) [Archived](https://web.archive.org/web/20201027160601/http://mpeg.chiariglione.org/faq/mp4-sys/mp4-sys.htm) 27 October 2020 at the [Wayback Machine](https://en.wikipedia.org/wiki/Wayback_Machine)
- [TSDuck](https://tsduck.io/) – Free open-source tool to manipulate MPEG transport streams.
