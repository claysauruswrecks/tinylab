---
source_url: http://en.wikipedia.org/wiki/NTFS#File_compression
ingested: 2026-12-28
kind: web-capture
title: "NTFS"
sha256: a38e8919dd5e200d269a5b1dcfa34d568b35a5e81ace19326a32766cae3b7e48
---
# NTFS

| NT File System \[1\] |  | 
|---|---|
| [Developer](https://en.wikipedia.org/wiki/Software_developer) | [Microsoft](https://en.wikipedia.org/wiki/Microsoft) | 
|---|---|
| Full name | NT File System <sup>[\[2\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ntfs_abbr-2)</sup> | 
| Introduced | July 27, 1993 with [Windows NT 3.1](https://en.wikipedia.org/wiki/Windows_NT_3.1) | 
| [Partition IDs](https://en.wikipedia.org/wiki/Partition_type) | [0x07](https://en.wikipedia.org/wiki/Partition_type#PID_07h) ([MBR](https://en.wikipedia.org/wiki/Master_boot_record)) [EBD0A0A2-B9E5-4433-87C0-68B6B72699C7](https://en.wikipedia.org/wiki/Basic_Data_Partition) ([GPT](https://en.wikipedia.org/wiki/GUID_Partition_Table)) | 
| Structures |  | 
| Directory contents | [B-tree](https://en.wikipedia.org/wiki/B-tree) variant<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup><sup>[\[4\]](http://en.wikipedia.org/wiki/NTFS#cite_note-4)</sup> | 
| File allocation | Bitmap | 
| Bad blocks | $BadClus (MFT Record) | 
| Limits |  | 
| Max volume size | 2 <sup>64</sup> [clusters](https://en.wikipedia.org/wiki/Data_cluster) − 1 cluster (format); 256 [TB](https://en.wikipedia.org/wiki/Terabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> − 64 [KB](https://en.wikipedia.org/wiki/Kilobyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> ([Windows 10](https://en.wikipedia.org/wiki/Windows_10) version 1703, [Windows Server 2016](https://en.wikipedia.org/wiki/Windows_Server_2016) or earlier implementation)<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup> 8 [PB](https://en.wikipedia.org/wiki/Petabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> − 2 [MB](https://en.wikipedia.org/wiki/Megabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> (Windows 10 version 1709, [Windows Server 2019](https://en.wikipedia.org/wiki/Windows_Server_2019) or later implementation)<sup>[\[5\]](http://en.wikipedia.org/wiki/NTFS#cite_note-MS-FSA_id_1-6)</sup> | 
| Max file size | 16 [EB](https://en.wikipedia.org/wiki/Exabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> − 1 [KB](https://en.wikipedia.org/wiki/Kilobyte) (format); 16 [TB](https://en.wikipedia.org/wiki/Terabyte) − 64 [KB](https://en.wikipedia.org/wiki/Kilobyte) ([Windows 7](https://en.wikipedia.org/wiki/Windows_7), [Windows Server 2008 R2](https://en.wikipedia.org/wiki/Windows_Server_2008_R2) or earlier implementation)<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup> 256 [TB](https://en.wikipedia.org/wiki/Terabyte) − 64 [KB](https://en.wikipedia.org/wiki/Kilobyte) ([Windows 8](https://en.wikipedia.org/wiki/Windows_8), [Windows Server 2012](https://en.wikipedia.org/wiki/Windows_Server_2012) or later implementation)<sup>[\[6\]](http://en.wikipedia.org/wiki/NTFS#cite_note-MS-FSA-7)</sup> 8 [PB](https://en.wikipedia.org/wiki/Petabyte) − 2 [MB](https://en.wikipedia.org/wiki/Megabyte) (Windows 10 version 1709, [Windows Server 2019](https://en.wikipedia.org/wiki/Windows_Server_2019) or later implementation)<sup>[\[5\]](http://en.wikipedia.org/wiki/NTFS#cite_note-MS-FSA_id_1-6)</sup> | 
| Max no. of files | 4,294,967,295 (2 <sup>32</sup>−1)<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup> | 
| Max filename length | 255 [UTF-16](https://en.wikipedia.org/wiki/UTF-16) code units<sup>[\[7\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ntfsdoc-8)</sup> | 
| Allowed filename characters |  | 
| Features |  | 
| Dates recorded | Creation, modification, POSIX change, access | 
| Date range | 1 January 1601 – 14 Sept 30828 or 28 May 60056 (File times are 64-bit numbers counting 100-nanosecond intervals (ten million per second) from 1601) <sup>[\[b\]](http://en.wikipedia.org/wiki/NTFS#cite_note-date-limit-9)</sup> | 
| Date resolution | 100 ns | 
| [Forks](<https://en.wikipedia.org/wiki/Fork_(file_system)>) | Yes (see [§ Alternate data stream (ADS)](<http://en.wikipedia.org/wiki/NTFS#Alternate_data_stream_(ADS)>) below) | 
| Attributes | Read-only, hidden, system, archive, not content indexed, off-line, temporary, compressed, encrypted | 
| [File system permissions](https://en.wikipedia.org/wiki/File_system_permissions) | [ACLs](https://en.wikipedia.org/wiki/Access_Control_List) | 
| Transparent compression | Per-file, [LZ77](https://en.wikipedia.org/wiki/LZ77) ([Windows NT 3.51](https://en.wikipedia.org/wiki/Windows_NT_3.51) onward) | 
| [Transparent encryption](https://en.wikipedia.org/wiki/Filesystem-level_encryption) | Per-file, [DESX](https://en.wikipedia.org/wiki/DESX) ([Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) onward), [Triple DES](https://en.wikipedia.org/wiki/Triple_DES) ([Windows XP](https://en.wikipedia.org/wiki/Windows_XP) onward), [AES](https://en.wikipedia.org/wiki/Advanced_Encryption_Standard) (Windows XP Service Pack 1, [Windows Server 2003](https://en.wikipedia.org/wiki/Windows_Server_2003) onward) | 
| [Data deduplication](https://en.wikipedia.org/wiki/Data_deduplication) | Yes ( [Windows Server 2012](https://en.wikipedia.org/wiki/Windows_Server_2012))<sup>[\[8\]](http://en.wikipedia.org/wiki/NTFS#cite_note-singleinstancestorage-10)</sup> | 
| [Copy-on-write](https://en.wikipedia.org/wiki/Copy-on-write) | No | 
| Other |  | 
| Supported [operating systems](https://en.wikipedia.org/wiki/Operating_system) | [Windows NT 3.1](https://en.wikipedia.org/wiki/Windows_NT_3.1) and later [Mac OS X 10.3](https://en.wikipedia.org/wiki/Mac_OS_X_10.3) and later (read-only) [Linux kernel](https://en.wikipedia.org/wiki/Linux_kernel) version 2.6 and later Linux kernel versions 2.2–2.4 (read-only) [FreeBSD](https://en.wikipedia.org/wiki/FreeBSD) [NetBSD](https://en.wikipedia.org/wiki/NetBSD) [OpenBSD](https://en.wikipedia.org/wiki/OpenBSD) (read-only) [ChromeOS](https://en.wikipedia.org/wiki/ChromeOS) [Solaris](https://en.wikipedia.org/wiki/Oracle_Solaris) [ReactOS](https://en.wikipedia.org/wiki/ReactOS)<sup>[\[9\]](http://en.wikipedia.org/wiki/NTFS#cite_note-11)</sup> | 

**NT File System** (**NTFS**) is a proprietary [journaling file system](https://en.wikipedia.org/wiki/Journaling_file_system) developed by [Microsoft](https://en.wikipedia.org/wiki/Microsoft) in the 1990s.[\[10\]](http://en.wikipedia.org/wiki/NTFS#cite_note-12)[\[11\]](http://en.wikipedia.org/wiki/NTFS#cite_note-13)[\[2\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ntfs_abbr-2)

It was developed to overcome scalability, security and other limitations with [FAT](https://en.wikipedia.org/wiki/File_Allocation_Table).<sup>[\[12\]](http://en.wikipedia.org/wiki/NTFS#cite_note-14)</sup> NTFS adds several features that [FAT](https://en.wikipedia.org/wiki/File_Allocation_Table) and [HPFS](<https://en.wikipedia.org/wiki/HPFS_(file_system)>) lack, including: [access control lists](https://en.wikipedia.org/wiki/Access_control_list) (ACLs); filesystem encryption; transparent compression; [sparse files](https://en.wikipedia.org/wiki/Sparse_file); [file system journaling](https://en.wikipedia.org/wiki/Journaling_file_system) and [volume shadow copy](https://en.wikipedia.org/wiki/Shadow_copy), a feature that allows backups of a system while in use.

Starting with [Windows NT 3.1](https://en.wikipedia.org/wiki/Windows_NT_3.1), it is the default file system of the [Windows NT](https://en.wikipedia.org/wiki/Windows_NT) family superseding the [File Allocation Table](https://en.wikipedia.org/wiki/File_Allocation_Table) (FAT) file system.<sup>[\[13\]](http://en.wikipedia.org/wiki/NTFS#cite_note-Custer,_Helen-15)</sup> NTFS read/write support is available on [Linux](https://en.wikipedia.org/wiki/Linux) and [BSD](https://en.wikipedia.org/wiki/Berkeley_Software_Distribution) via [NTFS-3G](https://en.wikipedia.org/wiki/NTFS-3G).[\[14\]](http://en.wikipedia.org/wiki/NTFS#cite_note-16)[\[15\]](http://en.wikipedia.org/wiki/NTFS#cite_note-17)[\[16\]](http://en.wikipedia.org/wiki/NTFS#cite_note-18)

NTFS uses several files hidden from the user to store metadata about other files stored on the drive which can help improve speed and performance when reading data.[\[1\]](http://en.wikipedia.org/wiki/NTFS#cite_note-karresand2019-1)

## History

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=1)\]

In the mid-1980s, [Microsoft](https://en.wikipedia.org/wiki/Microsoft) and [IBM](https://en.wikipedia.org/wiki/IBM) formed a joint project to create the next generation of graphical [operating system](https://en.wikipedia.org/wiki/Operating_system); the result was [OS/2](https://en.wikipedia.org/wiki/OS/2) and [HPFS](https://en.wikipedia.org/wiki/High_Performance_File_System). Because Microsoft disagreed with IBM on many important issues, they eventually separated; OS/2 remained an IBM project and Microsoft worked to develop [Windows NT](https://en.wikipedia.org/wiki/Windows_NT) and NTFS.

The [HPFS](https://en.wikipedia.org/wiki/High_Performance_File_System) file system for OS/2 contained several important new features. When Microsoft created their new operating system, they borrowed many of these concepts for NTFS.<sup>[\[17\]](http://en.wikipedia.org/wiki/NTFS#cite_note-19)</sup> The original NTFS developers were [Tom Miller](<https://en.wikipedia.org/wiki/Tom_Miller_(computer_programmer)>), Gary Kimura, Brian Andrew, and David Goebel.[\[18\]](http://en.wikipedia.org/wiki/NTFS#cite_note-20)

Probably as a result of this common ancestry, HPFS and NTFS use the same [disk partition](https://en.wikipedia.org/wiki/Disk_partitioning) identification type code (07). Using the same Partition ID Record Number is highly unusual, since there were dozens of unused code numbers available, and other major file systems have their own codes. For example, FAT has more than nine (one each for [FAT12](https://en.wikipedia.org/wiki/FAT12), [FAT16](https://en.wikipedia.org/wiki/FAT16), [FAT32](https://en.wikipedia.org/wiki/FAT32), etc.). Algorithms identifying the file system in a partition type 07 must perform additional checks to distinguish between HPFS and NTFS.

### Versions

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=2)\]

Microsoft has released five versions of NTFS:

| NTFS version number | First operating system | Release date | New features | Remarks | 
|---|---|---|---|---|
| 1.0 | [Windows NT 3.1](https://en.wikipedia.org/wiki/Windows_NT_3.1) | 1993 <sup>[\[13\]](http://en.wikipedia.org/wiki/NTFS#cite_note-Custer,_Helen-15)</sup> | Initial version | NTFS 1.0 is incompatible with 1.1 and newer: volumes written by Windows NT 3.5x cannot be read by Windows NT 3.1 until an update (available on the NT 3.5x installation media) is installed. <sup>[\[19\]](http://en.wikipedia.org/wiki/NTFS#cite_note-21)</sup> | 
| 1.1 | [Windows NT 3.5](https://en.wikipedia.org/wiki/Windows_NT_3.5) | 1994 | Named streams and [access control lists](https://en.wikipedia.org/wiki/Access_control_list)<sup>[\[20\]](http://en.wikipedia.org/wiki/NTFS#cite_note-insidewin2kntfs-22)</sup> | NTFS compression support was added in [Windows NT 3.51](https://en.wikipedia.org/wiki/Windows_NT_3.51) | 
| 1.2 | [Windows NT 4.0](https://en.wikipedia.org/wiki/Windows_NT_4.0) | 1996 | [Security descriptors](https://en.wikipedia.org/wiki/Security_descriptor) | Commonly called NTFS 4.0 after the OS release | 
| 3.0 | [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) | 2000 | Disk quotas,  file-level encryption in a form of [Encrypting File System](https://en.wikipedia.org/wiki/Encrypting_File_System), [sparse files](https://en.wikipedia.org/wiki/Sparse_file), [reparse points](https://en.wikipedia.org/wiki/NTFS_reparse_point), [update sequence number (USN) journaling](https://en.wikipedia.org/wiki/USN_Journal), distributed link tracking, the `$Extend` folder and its files | Compatibility was also made available for Windows NT 4.0 with the Service Pack 4 update. Commonly called NTFS 5.0 after the OS release. <sup>[\[21\]](http://en.wikipedia.org/wiki/NTFS#cite_note-23)</sup> | 
| 3.1 | [Windows XP](https://en.wikipedia.org/wiki/Windows_XP) | October 2001 | Expanded the [Master File Table](http://en.wikipedia.org/wiki/NTFS#Master_File_Table) (MFT) entries with redundant MFT record number (useful for recovering damaged MFT files) | Commonly called NTFS 5.1 after the OS release. LFS version 1.1 was replaced by version 2.0 as of Windows 8 to improve performance. | 

The `NTFS.sys` version number (e.g. v5.0 in Windows 2000) is based on the operating system version; it should not be confused with the NTFS version number (v3.1 since Windows XP).[\[22\]](http://en.wikipedia.org/wiki/NTFS#cite_note-24)[\[23\]](http://en.wikipedia.org/wiki/NTFS#cite_note-25)

Although subsequent versions of Windows added new file system-related features, they did not change NTFS itself. For example, [Windows Vista](https://en.wikipedia.org/wiki/Windows_Vista) implemented [NTFS symbolic links](https://en.wikipedia.org/wiki/NTFS_symbolic_link), [Transactional NTFS](https://en.wikipedia.org/wiki/Transactional_NTFS), partition shrinking, and self-healing.<sup>[\[24\]](http://en.wikipedia.org/wiki/NTFS#cite_note-26)</sup> NTFS symbolic links are a new feature in the file system; all the others are new operating system features that make use of NTFS features already in place.

## Scalability

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=3)\]

NTFS is optimized for 4 [KB](https://en.wikipedia.org/wiki/Kilobyte)[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)[clusters](https://en.wikipedia.org/wiki/Data_cluster), but supports a maximum cluster size of 2 [MB](https://en.wikipedia.org/wiki/Megabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup>. (Earlier implementations support up to 64 KB)<sup>[\[5\]](http://en.wikipedia.org/wiki/NTFS#cite_note-MS-FSA_id_1-6)</sup> The maximum NTFS volume size that the specification can support is 2<sup>64</sup> − 1 clusters, but not all implementations achieve this theoretical maximum, as discussed below.

The maximum NTFS volume size implemented in Windows XP Professional is 2<sup>32</sup> − 1 clusters, partly due to partition table limitations. For example, using 64 KB clusters, the maximum size Windows XP NTFS volume is 256 [TB](https://en.wikipedia.org/wiki/Terabyte) minus 64 [KB](https://en.wikipedia.org/wiki/Kilobyte). Using the default cluster size of 4 KB, the maximum NTFS volume size is 16 TB minus 4 KB. Both of these are vastly higher than the 128 [GB](https://en.wikipedia.org/wiki/Gigabyte)<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> limit in [Windows XP SP1](https://en.wikipedia.org/wiki/Windows_XP#Service_Pack_1). The size of a partition in the Master Boot Record (MBR) is limited to 2 TiB with a hard drive with 512-byte physical sectors,[\[25\]](http://en.wikipedia.org/wiki/NTFS#cite_note-27)<sup>[\[26\]](http://en.wikipedia.org/wiki/NTFS#cite_note-28)</sup> although for a 4 KiB physical sector the MBR partition size limit is 16 TiB. An alternative is to use multiple [GUID Partition Table](https://en.wikipedia.org/wiki/GUID_Partition_Table) (GPT or "dynamic") volumes for be combined to create a single NTFS volume larger than 2 TiB. Booting from a GPT volume to a Windows environment in a Microsoft supported way requires a system with [Unified Extensible Firmware Interface](https://en.wikipedia.org/wiki/Unified_Extensible_Firmware_Interface) (UEFI) and 64-bit<sup>[\[c\]](http://en.wikipedia.org/wiki/NTFS#cite_note-29)</sup> support.<sup>[\[27\]](http://en.wikipedia.org/wiki/NTFS#cite_note-30)</sup> GPT data disks are supported on systems with BIOS.

The NTFS maximum theoretical limit on the size of individual files is 16 [EB](https://en.wikipedia.org/wiki/Exabyte)[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)<sup>[\[28\]](http://en.wikipedia.org/wiki/NTFS#cite_note-31)</sup> (16 × 1024<sup>6</sup> or 2<sup>64</sup> bytes) minus 1 KB, which totals 18,446,744,073,709,550,592 bytes (18.4 EB). With [Windows 10](https://en.wikipedia.org/wiki/Windows_10) version 1709 and [Windows Server 2019](https://en.wikipedia.org/wiki/Windows_Server_2019), the maximum *implemented* file size is 8 PB<sup>[\[a\]](http://en.wikipedia.org/wiki/NTFS#cite_note-units-5)</sup> minus 2 MB or 9,007,199,252,643,840 bytes (9 PB).[\[5\]](http://en.wikipedia.org/wiki/NTFS#cite_note-MS-FSA_id_1-6)

## Interoperability

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=4)\]

### Windows

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=5)\]

While the different NTFS versions are for the most part fully [forward](https://en.wikipedia.org/wiki/Forward_compatibility)- and [backward-compatible](https://en.wikipedia.org/wiki/Backward_compatibility), there are technical considerations for mounting newer NTFS volumes in older versions of Microsoft Windows. This affects dual-booting, and external portable hard drives. For example, attempting to use an NTFS partition with Windows' feature "Previous Versions" ([Volume Shadow Copy](https://en.wikipedia.org/wiki/Volume_Shadow_Copy)) on an operating system that does not support it will result in the contents of those previous versions being lost.[\[29\]](http://en.wikipedia.org/wiki/NTFS#cite_note-techBlog2007-32)

A Windows command-line utility called [convert.exe](<https://en.wikipedia.org/wiki/Convert_(command)>) can convert supporting file systems to NTFS, including [HPFS](https://en.wikipedia.org/wiki/High_Performance_File_System) (only on Windows NT 3.1, 3.5, and 3.51), [FAT16](https://en.wikipedia.org/wiki/File_Allocation_Table) and FAT32 (on Windows 2000 and later). The conversion occurs in-place, meaning the existing files stay where they are and are not re-written during the process. The process is not reversible without formatting and writing the files again.[\[30\]](http://en.wikipedia.org/wiki/NTFS#cite_note-33)[\[31\]](http://en.wikipedia.org/wiki/NTFS#cite_note-34)

### FreeBSD

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=6)\]

[FreeBSD](https://en.wikipedia.org/wiki/FreeBSD) 3.2 released in May 1999 included read-only NTFS support written by Semen Ustimenko.[\[32\]](http://en.wikipedia.org/wiki/NTFS#cite_note-35)<sup>[\[33\]](http://en.wikipedia.org/wiki/NTFS#cite_note-OpenBSDman-36)</sup> This implementation was ported to [NetBSD](https://en.wikipedia.org/wiki/NetBSD) by Christos Zoulas and Jaromir Dolecek and released with NetBSD 1.5 in December 2000.<sup>[\[34\]](http://en.wikipedia.org/wiki/NTFS#cite_note-37)</sup> The FreeBSD implementation of NTFS was also ported to [OpenBSD](https://en.wikipedia.org/wiki/OpenBSD) by Julien Bordet and offers native read-only NTFS support by default on i386 and amd64 platforms as of version 4.9 released 1 May 2011.[\[update\]](https://en.wikipedia.org/w/index.php?title=NTFS&action=edit)[\[35\]](http://en.wikipedia.org/wiki/NTFS#cite_note-38)[\[33\]](http://en.wikipedia.org/wiki/NTFS#cite_note-OpenBSDman-36)

### Linux

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=7)\]

[Linux kernel](https://en.wikipedia.org/wiki/Linux_kernel) versions 2.1.74 and later include a driver written by Martin von Löwis which has the ability to read NTFS partitions;<sup>[\[36\]](http://en.wikipedia.org/wiki/NTFS#cite_note-LinuxNTFSCredits-39)</sup> kernel versions 2.5.11 and later contain a new driver written by Anton Altaparmakov ([University of Cambridge](https://en.wikipedia.org/wiki/University_of_Cambridge)) and Richard Russon which supports file read.[\[37\]](http://en.wikipedia.org/wiki/NTFS#cite_note-40)[\[38\]](http://en.wikipedia.org/wiki/NTFS#cite_note-41)<sup>[\[36\]](http://en.wikipedia.org/wiki/NTFS#cite_note-LinuxNTFSCredits-39)</sup> The ability to write to files was introduced with kernel version 2.6.15 in 2006 which allows users to write to existing files but does not allow the creation of new ones.<sup>[\[39\]](http://en.wikipedia.org/wiki/NTFS#cite_note-42)</sup> Paragon's NTFS driver (see below) has been merged into kernel version 5.15, and it supports read/write on normal, compressed and sparse files, as well as journal replaying.[\[40\]](http://en.wikipedia.org/wiki/NTFS#cite_note-43)

[NTFS-3G](https://en.wikipedia.org/wiki/NTFS-3G) is a free [GPL](https://en.wikipedia.org/wiki/GNU_General_Public_License)-licensed [FUSE](https://en.wikipedia.org/wiki/Filesystem_in_Userspace) implementation of NTFS that was initially developed as a Linux kernel driver by Szabolcs Szakacsits. It was re-written as a FUSE program to work on other systems that FUSE supports like [macOS](https://en.wikipedia.org/wiki/MacOS), FreeBSD, NetBSD, [OpenBSD](https://en.wikipedia.org/wiki/OpenBSD),<sup>[\[41\]](http://en.wikipedia.org/wiki/NTFS#cite_note-44)</sup> Solaris, [QNX](https://en.wikipedia.org/wiki/QNX), and [Haiku](<https://en.wikipedia.org/wiki/Haiku_(operating_system)>)<sup>[\[42\]](http://en.wikipedia.org/wiki/NTFS#cite_note-45)</sup> and allows reading and writing to NTFS partitions. A performance enhanced commercial version of NTFS-3G, called "[Tuxera](https://en.wikipedia.org/wiki/Tuxera) NTFS for Mac", is also available from the NTFS-3G developers.[\[43\]](http://en.wikipedia.org/wiki/NTFS#cite_note-46)

[Captive NTFS](https://en.wikipedia.org/wiki/Captive_NTFS), a 'wrapping' driver that uses Windows' own driver ntfs.sys, exists for Linux. It was built as a [Filesystem in Userspace](https://en.wikipedia.org/wiki/Filesystem_in_Userspace) (FUSE) program and released under the GPL but work on Captive NTFS ceased in 2006.[\[44\]](http://en.wikipedia.org/wiki/NTFS#cite_note-47)

Linux kernel versions 5.15 onwards carry NTFS3 (fs/ntfs3), a fully functional NTFS Read-Write driver which works on NTFS versions up to 3.1 and is maintained primarily by the [Paragon Software Group](https://en.wikipedia.org/wiki/Paragon_Software_Group).

In Linux 7.1, a new NTFS driver (fs/ntfs) was introduced, based on the earlier NTFS implementation but substantially modernized using contemporary VFS infrastructure, together with new userspace utilities.[\[45\]](http://en.wikipedia.org/wiki/NTFS#cite_note-48)[\[46\]](http://en.wikipedia.org/wiki/NTFS#cite_note-49)[\[47\]](http://en.wikipedia.org/wiki/NTFS#cite_note-50)

### macOS

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=8)\]

[Mac OS X 10.3](https://en.wikipedia.org/wiki/Mac_OS_X_Panther) included Ustimenko's read-only implementation of NTFS from FreeBSD. Then in 2006 Apple hired Anton Altaparmakov to write a new NTFS implementation for [Mac OS X 10.6](https://en.wikipedia.org/wiki/Mac_OS_X_Snow_Leopard).<sup>[\[48\]](http://en.wikipedia.org/wiki/NTFS#cite_note-51)</sup> Native NTFS write support is included in 10.6 and later, but is not activated by default, although workarounds do exist to enable the functionality. However, user reports indicate the functionality is unstable and tends to cause [kernel panics](https://en.wikipedia.org/wiki/Kernel_panic).[\[49\]](http://en.wikipedia.org/wiki/NTFS#cite_note-52)

[Paragon Software Group](https://en.wikipedia.org/wiki/Paragon_Software_Group) sells a read-write driver named *NTFS for Mac*,<sup>[\[50\]](http://en.wikipedia.org/wiki/NTFS#cite_note-53)</sup> which is also included on some models of [Seagate](https://en.wikipedia.org/wiki/Seagate_Technology) hard drives.[\[51\]](http://en.wikipedia.org/wiki/NTFS#cite_note-54)

### OS/2

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=9)\]

The NetDrive package for [OS/2](https://en.wikipedia.org/wiki/OS/2) (and derivatives such as [eComStation](https://en.wikipedia.org/wiki/EComStation) and [ArcaOS](https://en.wikipedia.org/wiki/ArcaOS)) supports a plugin which allows read and write access to NTFS volumes.[\[52\]](http://en.wikipedia.org/wiki/NTFS#cite_note-55)[\[53\]](http://en.wikipedia.org/wiki/NTFS#cite_note-56)

### DOS

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=10)\]

There is a free-for-personal-use read/write driver for [MS-DOS](https://en.wikipedia.org/wiki/MS-DOS) by [Avira](https://en.wikipedia.org/wiki/Avira) called "NTFS4DOS".[\[54\]](http://en.wikipedia.org/wiki/NTFS#cite_note-57)[\[55\]](http://en.wikipedia.org/wiki/NTFS#cite_note-58)

[Ahead Software](https://en.wikipedia.org/wiki/Ahead_Software) developed a "NTFSREAD" driver (version 1.200) for [DR-DOS](https://en.wikipedia.org/wiki/DR-DOS) 7.0x between 2002 and 2004. It was part of their [Nero Burning ROM](https://en.wikipedia.org/wiki/Nero_Burning_ROM) software.

## Security

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=11)\]

NTFS uses [access control lists](https://en.wikipedia.org/wiki/Access_control_list) and user-level encryption to help secure user data.

### Access control lists (ACLs)

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=12)\]

In NTFS, each file or folder is assigned a [security descriptor](https://en.wikipedia.org/wiki/Security_descriptor) that defines its owner and contains two [access control lists](https://en.wikipedia.org/wiki/Access_control_list) (ACLs). The first ACL, called [discretionary access control](https://en.wikipedia.org/wiki/Discretionary_access_control) list (DACL), defines exactly what type of interactions (e.g. reading, writing, executing or deleting) are allowed or forbidden by which user or groups of users. For example, files in the `C:\Program Files` folder may be read and executed by all users but modified only by a user holding administrative privileges.<sup>[\[56\]](http://en.wikipedia.org/wiki/NTFS#cite_note-:0-59)</sup> Windows Vista adds [mandatory access control](https://en.wikipedia.org/wiki/Mandatory_access_control) info to DACLs. DACLs are the primary focus of [User Account Control](https://en.wikipedia.org/wiki/User_Account_Control) in [Windows Vista](https://en.wikipedia.org/wiki/Windows_Vista) and later.

The second ACL, called system access control list (SACL), defines which interactions with the file or folder are to be audited and whether they should be logged when the activity is successful, failed or both. For example, auditing can be enabled on sensitive files of a company, so that its managers get to know when someone tries to delete them or make a copy of them, and whether they succeed.[\[56\]](http://en.wikipedia.org/wiki/NTFS#cite_note-:0-59)

### Encryption

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=13)\]

[Encrypting File System](https://en.wikipedia.org/wiki/Encrypting_File_System) (EFS) provides user-transparent encryption of any file or folder on an NTFS volume.<sup>[\[57\]](http://en.wikipedia.org/wiki/NTFS#cite_note-60)</sup> EFS works in conjunction with the EFS service, Microsoft's [CryptoAPI](https://en.wikipedia.org/wiki/Cryptographic_Application_Programming_Interface) and the EFS File System Run-Time Library (FSRTL). EFS works by encrypting a file with a bulk [symmetric key](https://en.wikipedia.org/wiki/Symmetric_key_algorithm) (also known as the File Encryption Key, or FEK), which is used because it takes a relatively small amount of time to encrypt and decrypt large amounts of data than if an [asymmetric key](https://en.wikipedia.org/wiki/Asymmetric_key_algorithm) cipher is used. The symmetric key that is used to encrypt the file is then encrypted with a [public key](https://en.wikipedia.org/wiki/Public_key_cryptography) that is associated with the user who encrypted the file, and this encrypted data is stored in an alternate data stream of the encrypted file. To decrypt the file, the file system uses the [private key](https://en.wikipedia.org/wiki/Private_key) of the user to decrypt the symmetric key that is stored in the data stream. It then uses the symmetric key to decrypt the file. Because this is done at the file system level, it is transparent to the user.<sup>[\[58\]](http://en.wikipedia.org/wiki/NTFS#cite_note-61)</sup> Also, in case of a user losing access to their key, support for additional decryption keys has been built into the EFS system, so that a recovery agent can still access the files if needed. NTFS-provided encryption and NTFS-provided compression are mutually exclusive, meaning they can not be used for the same files at the same time; however, NTFS can be used for one and a third-party tool for the other.

The support of EFS is not available in Basic, Home, and MediaCenter versions of Windows, and must be activated after installation of Professional, Ultimate, and Server versions of Windows or by using enterprise deployment tools within Windows domains.

## Features

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=14)\]

### Journaling

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=15)\]

NTFS is a [journaling file system](https://en.wikipedia.org/wiki/Journaling_file_system) and uses the NTFS Log ($LogFile) to record metadata changes to the volume. It is a feature that FAT does not provide and is critical for NTFS to ensure that its complex internal data structures will remain consistent in case of system crashes or data moves performed by the [defragmentation](https://en.wikipedia.org/wiki/Defragmentation) API, and allow easy rollback of uncommitted changes to these critical data structures when the volume is remounted. Notably affected structures are the volume allocation bitmap, modifications to [MFT](http://en.wikipedia.org/wiki/NTFS#Master_File_Table) records such as moves of some variable-length attributes stored in MFT records and attribute lists, and indices for directories and [security descriptors](https://en.wikipedia.org/wiki/Security_descriptor).

The ($LogFile) format has evolved through several versions:

| Windows Version | $LogFile format version | 
|---|---|
| [Windows NT 4.0](https://en.wikipedia.org/wiki/Windows_NT_4.0) | 1.1 | 
| [Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) |  | 
| [Windows XP](https://en.wikipedia.org/wiki/Windows_XP) |  | 
| [Windows Vista](https://en.wikipedia.org/wiki/Windows_Vista) |  | 
| [Windows 7](https://en.wikipedia.org/wiki/Windows_7) |  | 
| [Windows 8](https://en.wikipedia.org/wiki/Windows_8) | 2.0 | 
| [Windows 8.1](https://en.wikipedia.org/wiki/Windows_8.1) |  | 
| [Windows 10](https://en.wikipedia.org/wiki/Windows_10) |  | 
| [Windows 11](https://en.wikipedia.org/wiki/Windows_11) |  | 

The incompatibility of the $LogFile versions implemented by [Windows 8](https://en.wikipedia.org/wiki/Windows_8), [Windows 10](https://en.wikipedia.org/wiki/Windows_10), [Windows 11](https://en.wikipedia.org/wiki/Windows_11) prevents [Windows 7](https://en.wikipedia.org/wiki/Windows_7) (and earlier versions of Windows) from recognizing version 2.0 of the $LogFile. Backward compatibility is provided by downgrading the $LogFile to version 1.1 when an NTFS volume is cleanly dismounted. It is again upgraded to version 2.0 when mounting on a compatible version of Windows. However, when hibernating to disk in the logoff state (a.k.a. Hybrid Boot or Fast Boot, which is enabled by default), mounted file systems are not dismounted, and thus the $LogFiles of any active file systems are not downgraded to version 1.1. The inability to process version 2.0 of the $LogFile by versions of Windows older than 8.0 results in an unnecessary invocation of the [CHKDSK](https://en.wikipedia.org/wiki/CHKDSK) disk repair utility. This is particularly a concern in a [multi-boot](https://en.wikipedia.org/wiki/Multi-boot) scenario involving pre- and post-8.0 versions of Windows, or when frequently moving a storage device between older and newer versions. A [Windows Registry](https://en.wikipedia.org/wiki/Windows_Registry) setting exists to prevent the automatic upgrade of the $LogFile to the newer version. The problem can also be dealt with by disabling Hybrid Boot.[\[59\]](http://en.wikipedia.org/wiki/NTFS#cite_note-62)

The [USN Journal](https://en.wikipedia.org/wiki/USN_Journal) (Update Sequence Number Journal) is a system management feature that records (in $Extend\$UsnJrnl) changes to files, streams and directories on the volume, as well as their various attributes and security settings. The journal is made available for applications to track changes to the volume.<sup>[\[60\]](http://en.wikipedia.org/wiki/NTFS#cite_note-63)</sup> This journal can be enabled or disabled on non-system volumes.[\[61\]](http://en.wikipedia.org/wiki/NTFS#cite_note-64)

### Hard links

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=16)\]

The [hard link](https://en.wikipedia.org/wiki/Hard_link) feature allows different file names to directly refer to the same file contents. Hard links may link only to files in the same volume, because each volume has its own [MFT](http://en.wikipedia.org/wiki/NTFS#Master_File_Table).
Hard links were originally included to support the [POSIX](https://en.wikipedia.org/wiki/POSIX) subsystem in Windows NT.[\[62\]](http://en.wikipedia.org/wiki/NTFS#cite_note-65)

Although hard links use the same MFT record ([inode](https://en.wikipedia.org/wiki/Inode)) which records file metadata such as file size, modification date, and attributes, NTFS also caches this data in the directory entry as a performance enhancement. This means that when listing the contents of a directory using FindFirstFile/FindNextFile family of APIs, (equivalent to the POSIX opendir/readdir APIs) the software listing the directory will also receive this cached information, in addition to the name and inode. However, software may not see up-to-date information, as this information is only guaranteed to be updated when a file is closed, and then only for the directory from which the file was opened.<sup>[\[63\]](http://en.wikipedia.org/wiki/NTFS#cite_note-66)</sup> This means where a file has multiple names via hard links, updating a file via one name does not update the cached data associated with the other name. Software can obtain up-to-date data using GetFileInformationByHandle (which is the equivalent of the POSIX fstat function). This can be done using a handle which has no access to the file itself (passing zero to CreateFile for dwDesiredAccess), and closing this handle has the incidental effect of updating the cached information.

Windows uses hard links to support [short (8.3) filenames](https://en.wikipedia.org/wiki/8.3_filename) in NTFS. Operating system support is needed because there are legacy applications that can work only with 8.3 filenames, but support can be disabled. In this case, an additional filename record and directory entry are added, but both the 8.3 and long file names are linked and updated together, unlike a regular hard link.

The NTFS file system has a limit of 1023 [hard links](https://en.wikipedia.org/wiki/Hard_link) on a file.[\[64\]](http://en.wikipedia.org/wiki/NTFS#cite_note-67)<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup>

### Alternate data stream (ADS)

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=17)\]

Alternate data streams allow more than one [data stream](<https://en.wikipedia.org/wiki/Stream_(computing)#Other_uses>) to be associated with a filename (a [fork](<https://en.wikipedia.org/wiki/Fork_(file_system)>)), using the format "filename:streamname" (e.g., "text.txt:extrastream"). These streams are not shown to or made editable by users through any typical [GUI](https://en.wikipedia.org/wiki/GUI) application built into Windows by default, disguising their existence from most users. Although intended for helpful [metadata](https://en.wikipedia.org/wiki/Metadata), their arcane nature makes them a potential hiding place for malware, spyware, unseen browser history, and other potentially unwanted information.

Alternate streams are not listed in Windows Explorer, and their size is not included in the file's size. When the file is copied or moved to another file system without ADS support the user is warned that alternate data streams cannot be preserved. No such warning is typically provided if the file is attached to an e-mail, or uploaded to a website. Thus, using alternate streams for critical data may cause problems. Microsoft provides a downloadable tool called Streams<sup>[\[65\]](http://en.wikipedia.org/wiki/NTFS#cite_note-68)</sup> to view streams on a selected volume. Starting with [Windows PowerShell](https://en.wikipedia.org/wiki/Windows_PowerShell) 3.0,<sup>[\[66\]](http://en.wikipedia.org/wiki/NTFS#cite_note-69)</sup> it is possible to manage ADS natively with six cmdlets: Add-Content, Clear-Content, Get-Content, Get-Item, Remove-Item, Set-Content.[\[67\]](http://en.wikipedia.org/wiki/NTFS#cite_note-70)

A small ADS named `Zone.Identifier` is added by [Internet Explorer](https://en.wikipedia.org/wiki/Internet_Explorer) and by most browsers to mark files downloaded from external sites as possibly unsafe to run; the local shell would then require user confirmation before opening them.<sup>[\[68\]](http://en.wikipedia.org/wiki/NTFS#cite_note-71)</sup> When the user indicates that they no longer want this confirmation dialog, this ADS is deleted. This functionality is also known as "[Mark of the Web](https://en.wikipedia.org/wiki/Mark_of_the_Web)".[\[69\]](http://en.wikipedia.org/wiki/NTFS#cite_note-72)<sup>[\[70\]](http://en.wikipedia.org/wiki/NTFS#cite_note-73)</sup> All [Chromium](<https://en.wikipedia.org/wiki/Chromium_(browser)>) (e.g. [Google Chrome](https://en.wikipedia.org/wiki/Google_Chrome)) and [Firefox](https://en.wikipedia.org/wiki/Firefox)-based web browsers also write the `Zone.Identifier` stream to downloaded files.

[Malware](https://en.wikipedia.org/wiki/Malware) has used alternate data streams to hide code.<sup>[\[71\]](http://en.wikipedia.org/wiki/NTFS#cite_note-74)</sup> Since the late 2000s, some malware scanners and other special tools check for alternate data streams. Due to the risks associated with ADS, particularly involving privacy and the `Zone.Identifier` stream, there exists software specifically designed to strip streams from files (certain streams with perceived risk or all of them) in a user-friendly way.[\[72\]](http://en.wikipedia.org/wiki/NTFS#cite_note-75)

NTFS Streams were introduced in [Windows NT 3.1](https://en.wikipedia.org/wiki/Windows_NT_3.1), to enable Services for Macintosh (SFM) to store [resource forks](https://en.wikipedia.org/wiki/Resource_fork). Although current versions of Windows Server no longer include SFM, third-party [Apple Filing Protocol](https://en.wikipedia.org/wiki/Apple_Filing_Protocol) (AFP) products (such as [GroupLogic](https://en.wikipedia.org/wiki/GroupLogic)'s ExtremeZ-IP) still use this feature of the file system.

### File compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=18)\]

Compression is enabled on a per-folder or per-file basis by setting the 'compressed' attribute. When compression is enabled on a folder, any files moved or saved to that folder will be automatically [compressed](https://en.wikipedia.org/wiki/Data_compression) using LZNT1 algorithm (a variant of [LZ77](https://en.wikipedia.org/wiki/LZ77)).<sup>[\[73\]](http://en.wikipedia.org/wiki/NTFS#cite_note-76)</sup> The compression algorithm is designed to support cluster sizes of up to 4 KB; when the cluster size is greater than 4 KB on an NTFS volume, NTFS compression is not available.<sup>[\[74\]](http://en.wikipedia.org/wiki/NTFS#cite_note-77)</sup> Data is compressed in 16-cluster chunks (up to 64 KB in size); if the compression reduces 64 KB of data to 60 KB or less, NTFS treats the unneeded 4 KB pages like empty [sparse file](https://en.wikipedia.org/wiki/Sparse_file) clusters—they are not written. This allows for reasonable random-access times as the OS merely has to follow the chain of fragments.

Compression works best with files that have repetitive content, are seldom written, are usually accessed sequentially, and are not themselves compressed. Single-user systems with limited hard disk space can benefit from NTFS compression for small files, from 4 KB to 64 KB or more, depending on compressibility. Files smaller than approximately 900 bytes are stored within the directory entry of the [MFT](http://en.wikipedia.org/wiki/NTFS#Master_File_Table).[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)

For operating systems besides Windows, all versions of the NTFS-3G driver support reading compressed files according to its developers, but support for appending data to compressed files, which means adding new data resulting in increasing the size of a file, was added in November 2009. Overwriting existing compressed data is supported since August 2010.<sup>[\[75\]](http://en.wikipedia.org/wiki/NTFS#cite_note-78)</sup> Various programs utilize NTFS file compression, such as [CompactGUI](https://en.wikipedia.org/wiki/CompactGUI).[\[76\]](http://en.wikipedia.org/wiki/NTFS#cite_note-79)

#### Advantages

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=19)\]

Users of fast [multi-core processors](https://en.wikipedia.org/wiki/Multi-core_processor) will find improvements in application speed by compressing their applications and data as well as a reduction in space used. Even when SSD controllers already compress data, there is still a reduction in I/Os since less data is transferred.[\[77\]](http://en.wikipedia.org/wiki/NTFS#cite_note-80)

According to research by Microsoft's NTFS Development team, 50–60 [GB](https://en.wikipedia.org/wiki/Gigabyte) is a reasonable maximum size for a compressed file on an NTFS volume with a 4 KB (default) cluster (block) size. This reasonable maximum size decreases sharply for volumes with smaller cluster sizes.[\[78\]](http://en.wikipedia.org/wiki/NTFS#cite_note-understanding-ntfs-compression-81)

#### Disadvantages

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=20)\]

Large compressible files become highly fragmented since every chunk smaller than 64 KB becomes a fragment.[\[78\]](http://en.wikipedia.org/wiki/NTFS#cite_note-understanding-ntfs-compression-81)[\[79\]](http://en.wikipedia.org/wiki/NTFS#cite_note-82)[Flash memory](https://en.wikipedia.org/wiki/Flash_memory), such as [SSD](https://en.wikipedia.org/wiki/SSD) drives do not have the head movement delays and high [access time](https://en.wikipedia.org/wiki/Hard_disk_drive_performance_characteristics#Access_time) of mechanical [hard disk drives](https://en.wikipedia.org/wiki/Hard_disk_drives), so fragmentation has only a smaller penalty.

[Windows 2000](https://en.wikipedia.org/wiki/Windows_2000) cannot start if [NTLDR](https://en.wikipedia.org/wiki/NTLDR) is compressed because decompression filters are not yet loaded.<sup>[\[80\]](http://en.wikipedia.org/wiki/NTFS#cite_note-83)</sup> Later versions of Windows do not allow important system files to be compressed.

### System compression

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=21)\]

Since [Windows 10](https://en.wikipedia.org/wiki/Windows_10), Microsoft has introduced new file compression scheme based on the XPRESS algorithm with 4K/8K/16K block size<sup>[\[81\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ms-xca-84)</sup> and the [LZX](https://en.wikipedia.org/wiki/LZX) algorithm;<sup>[\[82\]](http://en.wikipedia.org/wiki/NTFS#cite_note-wmilib-compression-85)</sup> both are variants of [LZ77](https://en.wikipedia.org/wiki/LZ77) updated with [Huffman entropy coding](https://en.wikipedia.org/wiki/Huffman_encoding) and [range coding](https://en.wikipedia.org/wiki/Range_coding), which LZNT1 lacked. These compression algorithms were taken from [Windows Imaging Format](https://en.wikipedia.org/wiki/Windows_Imaging_Format) (WIM file).

The new compression scheme is used by CompactOS feature, which reduces disk usage by compressing Windows system files.<sup>[\[83\]](http://en.wikipedia.org/wiki/NTFS#cite_note-compactos-86)</sup> CompactOS is not an extension of NTFS file compression and does not use the 'compressed' attribute; instead, it sets a [reparse point](https://en.wikipedia.org/wiki/NTFS_reparse_point#System_compression) on each compressed file with a WOF (Windows Overlay Filter) tag,<sup>[\[84\]](http://en.wikipedia.org/wiki/NTFS#cite_note-oldnewthing-wof-87)</sup> but the actual data is stored in an alternate data stream named "WofCompressedData", which is decompressed on-the-fly by a WOF [filesystem filter](https://en.wikipedia.org/wiki/Installable_File_System) driver, and the main file is an empty [sparse file](https://en.wikipedia.org/wiki/Sparse_file).<sup>[\[84\]](http://en.wikipedia.org/wiki/NTFS#cite_note-oldnewthing-wof-87)</sup> This design is meant purely for read-only access, so any writes to compressed files result in an automatic decompression.[\[84\]](http://en.wikipedia.org/wiki/NTFS#cite_note-oldnewthing-wof-87)[\[85\]](http://en.wikipedia.org/wiki/NTFS#cite_note-88)<sup>[\[86\]](http://en.wikipedia.org/wiki/NTFS#cite_note-89)</sup> On retail versions of [Windows 10](https://en.wikipedia.org/wiki/Windows_10), CompactOS is not enabled by default.

CompactOS compression is intended for [OEMs](https://en.wikipedia.org/wiki/OEM) who prepare OS images with the `/compact` flag of the [`DISM` tool](https://en.wikipedia.org/wiki/DISM) in [Windows ADK](https://en.wikipedia.org/wiki/Windows_Assessment_and_Deployment_Kit),<sup>[\[87\]](http://en.wikipedia.org/wiki/NTFS#cite_note-90)</sup> but it can also be manually turned on per file with the `/exe` flag of the `compact` command.<sup>[\[88\]](http://en.wikipedia.org/wiki/NTFS#cite_note-compact-reference-91)</sup> CompactOS algorithm avoids [file fragmentation](<https://en.wikipedia.org/wiki/Fragmentation_(computing)>) by writing compressed data in contiguously allocated chunks, unlike core NTFS compression.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

CompactOS file compression is an improved version of WIMBoot feature introduced in [Windows 8.1](https://en.wikipedia.org/wiki/Windows_8.1). WIMBoot reduces Windows disk usage by keeping system files in a [compressed WIM image](https://en.wikipedia.org/wiki/Windows_Imaging_Format) on a separate hidden [disk partition](https://en.wikipedia.org/wiki/Disk_partition).<sup>[\[89\]](http://en.wikipedia.org/wiki/NTFS#cite_note-wimboot-92)</sup> Similarly to CompactOS, Windows system directories only contain [sparse files](https://en.wikipedia.org/wiki/Sparse_file) marked by a reparse point with a WOF tag, and Windows Overlay Filter driver decompresses file contents on-the-fly from the WIM image. WIMBoot is less effective than CompactOS though, as new updated versions of system files need to be written to the system partition, consuming disk space.[\[84\]](http://en.wikipedia.org/wiki/NTFS#cite_note-oldnewthing-wof-87)

### Sparse files

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=22)\]

[Sparse files](https://en.wikipedia.org/wiki/Sparse_file) are files interspersed with empty segments for which no actual storage space is used. To the applications, the file looks like an ordinary file with empty regions seen as regions filled with zeros; the file system maintains an internal list of such regions for each sparse file.<sup>[\[90\]](http://en.wikipedia.org/wiki/NTFS#cite_note-93)</sup> A sparse file does not necessarily include sparse zeros areas; the "sparse file" attribute just means that the file is allowed to have them.

Database applications, for instance, may use sparse files.<sup>[\[91\]](http://en.wikipedia.org/wiki/NTFS#cite_note-94)</sup> As with compressed files, the actual sizes of sparse files are not taken into account when determining quota limits.[\[92\]](http://en.wikipedia.org/wiki/NTFS#cite_note-95)

### Volume Shadow Copy

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=23)\]

The [Volume Shadow Copy Service (VSS)](https://en.wikipedia.org/wiki/Shadow_Copy) keeps historical versions of files and folders on NTFS volumes by copying old, newly overwritten data to shadow copy via [copy-on-write](https://en.wikipedia.org/wiki/Copy-on-write) technique. The user may later request an earlier version to be recovered. This also allows data backup programs to archive files currently in use by the file system.

Windows Vista also introduced persistent shadow copies for use with [System Restore](https://en.wikipedia.org/wiki/System_Restore) and [Previous Versions](https://en.wikipedia.org/wiki/Previous_Versions) features. Persistent shadow copies, however, are deleted when an older operating system mounts that NTFS volume. This happens because the older operating system does not understand the newer format of persistent shadow copies.[\[29\]](http://en.wikipedia.org/wiki/NTFS#cite_note-techBlog2007-32)

### Transactions

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=24)\]

As of Windows Vista, applications can use [Transactional NTFS](https://en.wikipedia.org/wiki/Transactional_NTFS) (TxF) to group multiple changes to files together into a single transaction. The transaction will guarantee that either all of the changes happen, or none of them do, and that no application outside the transaction will see the changes until they are committed.[\[93\]](http://en.wikipedia.org/wiki/NTFS#cite_note-96)

It uses similar techniques as those used for Volume Shadow Copies (i.e. copy-on-write) to ensure that overwritten data can be safely rolled back, and a [CLFS](https://en.wikipedia.org/wiki/Common_Log_File_System) log to mark the transactions that have still not been committed, or those that have been committed but still not fully applied (in case of system crash during a commit by one of the participants).

Transactional NTFS does not restrict transactions to just the local NTFS volume, but also includes other transactional data or operations in other locations such as data stored in separate volumes, the local registry, or SQL databases, or the current states of system services or remote services. These transactions are coordinated network-wide with all participants using a specific service, the [DTC](https://en.wikipedia.org/wiki/Distributed_Transaction_Coordinator), to ensure that all participants will receive same commit state, and to transport the changes that have been validated by any participant (so that the others can invalidate their local caches for old data or rollback their ongoing uncommitted changes). Transactional NTFS allows, for example, the creation of network-wide consistent distributed file systems, including with their local live or offline caches.

Microsoft now advises against using TxF: "Microsoft strongly recommends developers utilize alternative means" since "TxF may not be available in future versions of Microsoft Windows".[\[94\]](http://en.wikipedia.org/wiki/NTFS#cite_note-NTFS-TxF-97)

### Quotas

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=25)\]

[Disk quotas](https://en.wikipedia.org/wiki/Disk_quota) were introduced in NTFS v3. They allow the administrator of a computer that runs a version of Windows that supports NTFS to set a threshold of disk space that users may use. It also allows administrators to keep track of how much disk space each user is using. An administrator may specify a certain level of disk space that a user may use before they receive a warning, and then deny access to the user once they hit their upper limit of space. Disk quotas do not take into account NTFS's transparent [file-compression](https://en.wikipedia.org/wiki/File_compression), should this be enabled. Applications that query the amount of free space will also see the amount of free space left to the user who has a quota applied to them.

### Reparse points

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=26)\]

Introduced in NTFS v3, NTFS reparse points are used by associating a reparse tag in the user space attribute of a file or directory. Microsoft includes several default tags including [symbolic links](https://en.wikipedia.org/wiki/NTFS_symbolic_link), [directory junction points](https://en.wikipedia.org/wiki/NTFS_junction_point) and [volume mount points](https://en.wikipedia.org/wiki/NTFS_volume_mount_point). When the [Object Manager](<https://en.wikipedia.org/wiki/Object_Manager_(Windows)>) parses a file system name lookup and encounters a reparse attribute, it will *reparse* the name lookup, passing the user controlled reparse data to every file system filter driver that is loaded into Windows. Each filter driver examines the reparse data to see whether it is associated with that reparse point, and if that filter driver determines a match, then it intercepts the file system request and performs its special functionality.

### Date and time

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=27)\]

NTFS stores date and time attributes as a 64-bit integer<sup>[\[b\]](http://en.wikipedia.org/wiki/NTFS#cite_note-date-limit-9)</sup> that counts the 100-nanosecond intervals from the beginning of the year 1601, following the Windows NT epoch. The year 1601 was chosen to align the beginning of the date range with the [gregorian calendar](https://en.wikipedia.org/wiki/Gregorian_calendar) in order to simplify calculations, given that the gregorian calendar operates on a 400-year cycle, and the 1601-2000 cycle was the active cycle at the time Windows NT was conceived.[\[95\]](http://en.wikipedia.org/wiki/NTFS#cite_note-98)

NTFS records four types of time stamps: A file creation time (interpreted as "birth time" on Linux), a last modification time, a last modification of the MFT record (interpreted as "change time" on Linux) and a last access time. Each of those times has the same granularity of 100 nanoseconds.[\[7\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ntfsdoc-8)

## Limitations

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=28)\]

### Resizing

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=29)\]

Starting with [Windows Vista](https://en.wikipedia.org/wiki/Windows_Vista), Microsoft added the built-in ability to shrink or expand a partition. However, this ability does not relocate page file fragments or files that have been marked as unmovable, so shrinking a volume will often require relocating or disabling any [page file](https://en.wikipedia.org/wiki/Pagefile#Windows_NT), the index of [Windows Search](https://en.wikipedia.org/wiki/Windows_Search), and any [Shadow Copy](http://en.wikipedia.org/wiki/NTFS#Volume_Shadow_Copy) used by [System Restore](https://en.wikipedia.org/wiki/System_Restore). Various third-party tools are capable of resizing NTFS partitions.

### OneDrive

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=30)\]

Since 2017, Microsoft requires the [OneDrive](https://en.wikipedia.org/wiki/OneDrive) file structure to reside on an NTFS disk.<sup>[\[96\]](http://en.wikipedia.org/wiki/NTFS#cite_note-99)</sup> This is because OneDrive Files On-Demand feature uses NTFS reparse points to link files and folders that are stored in OneDrive to the local filesystem, making the file or folder unusable with any previous version of Windows, with any other NTFS file system driver, or any file system and backup utilities not updated to support it.[\[97\]](http://en.wikipedia.org/wiki/NTFS#cite_note-ntfs-3g-100)

## Structure

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=31)\]

NTFS is made up of several components including: a partition boot sector (PBS) that holds boot information; the master file table that stores a record of all files and folders in the filesystem; a series of meta files that help structure meta data more efficiently; data streams and locking mechanisms.

Internally, NTFS uses [B-trees](https://en.wikipedia.org/wiki/B-tree) to index file system data. A [file system journal](https://en.wikipedia.org/wiki/Journaling_file_system) is used to guarantee the integrity of the file system metadata but not individual files' content. Systems using NTFS are known to have improved reliability compared to FAT file systems.[\[98\]](http://en.wikipedia.org/wiki/NTFS#cite_note-101)

NTFS allows any sequence of 16-bit values for name encoding (e.g. file names, stream names or index names) except 0x0000. This means [UTF-16](https://en.wikipedia.org/wiki/UTF-16) code units are supported, but the file system does not check whether a sequence is valid UTF-16 (it allows any sequence of [short](<https://en.wikipedia.org/wiki/Integer_(computer_science)#Short_integer>) values, not restricted to those in the Unicode standard). In Win32 namespace, any UTF-16 code units are case insensitive whereas in POSIX namespace they are case sensitive. File names are limited to 255 UTF-16 code units. Certain names are reserved in the volume root directory and cannot be used for files. These are , [$MFT](http://en.wikipedia.org/wiki/NTFS#Master_File_Table)`$MFTMirr`, `$LogFile`, `$Volume`, `$AttrDef`, `.` (dot), `$Bitmap`, `$Boot`, `$BadClus`, `$Secure`, `$UpCase`, and `$Extend`.[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)`.` (dot) and `$Extend` are both directories; the others are files. The NT kernel limits full paths to 32,767 UTF-16 code units. There are some additional restrictions on code points and file names.[\[99\]](http://en.wikipedia.org/wiki/NTFS#cite_note-102)

### Partition Boot Sector (PBS)

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=32)\]

| NTFS boot sector contents \[100\] \[101\]  (All values except strings are stored in  little endian  order.) |  |  |  |  |  | 
|---|---|---|---|---|---|
| Byte offset | Field length | Typical value | Field name |  | Purpose | 
|---|---|---|---|---|---|
| 0x00 | 3 bytes | 0xEB5290 | x86 [JMP](<https://en.wikipedia.org/wiki/JMP_(x86_instruction)>) and [NOP](<https://en.wikipedia.org/wiki/NOP_(code)#Machine_language_instructions>) instructions |  | Causes execution to continue after the data structures in this boot sector. | 
| 0x03 | 8 bytes | " `NTFS`    " Word "NTFS" followed by four trailing spaces (0x20) | OEM ID |  | This is the magic number that indicates this is an NTFS file system. | 
| 0x0B | 2 bytes | 0x0200 | BPB | Bytes per sector | The number of bytes in a disk sector. | 
| 0x0D | 1 byte | 0x08 |  | Sectors Per Cluster | The number of sectors in a cluster. If the value is greater than 0x80, the amount of sectors is 2 to the power of the absolute value of considering this field to be negative. | 
| 0x0E | 2 bytes | 0x0000 |  | Reserved Sectors, unused |  | 
| 0x10 | 3 bytes | 0x000000 |  | Unused | This field is always 0 | 
| 0x13 | 2 bytes | 0x0000 |  | Unused by NTFS | This field is always 0 | 
| 0x15 | 1 byte | 0xF8 |  | Media Descriptor | The type of drive. 0xF8 is used to denote a hard drive (in contrast to the several sizes of floppy). | 
| 0x16 | 2 bytes | 0x0000 |  | Unused | This field is always 0 | 
| 0x18 | 2 bytes | 0x003F |  | Sectors Per Track | The number of disk sectors in a drive track. | 
| 0x1A | 2 bytes | 0x00FF |  | Number Of Heads | The number of heads on the drive. | 
| 0x1C | 4 bytes | 0x0000003F |  | Hidden Sectors | The number of sectors preceding the partition. | 
| 0x20 | 4 bytes | 0x00000000 |  | Unused | Not used by NTFS | 
| 0x24 | 4 bytes | 0x00800080 | EBPB | Unused | Not used by NTFS | 
| 0x28 | 8 bytes | 0x00000000007FF54A |  | Total sectors | The partition size in sectors. | 
| 0x30 | 8 bytes | 0x0000000000000004 |  | $MFT cluster number | The cluster that contains the Master File Table | 
| 0x38 | 8 bytes | 0x000000000007FF54 |  | $MFTMirr cluster number | The cluster that contains a backup of the Master File Table | 
| 0x40 | 1 byte | 0xF6 |  | Bytes or Clusters Per File Record Segment | A positive value denotes the number of clusters in a File Record Segment. A negative value denotes the amount of bytes in a File Record Segment, in which case the size is 2 to the power of the absolute value. (0xF6 = -10 → 2 <sup>10</sup> = 1024). | 
| 0x41 | 3 bytes | 0x000000 |  | Unused | This field is not used by NTFS | 
| 0x44 | 1 byte | 0x01 |  | Bytes or Clusters Per Index Buffer | A positive value denotes the number of clusters in an Index Buffer. A negative value denotes the amount of bytes and it uses the same algorithm for negative numbers as the "Bytes or Clusters Per File Record Segment." | 
| 0x45 | 3 bytes | 0x000000 |  | Unused | This field is not used by NTFS | 
| 0x48 | 8 bytes | 0x1C741BC9741BA514 |  | Volume Serial Number | A unique random number assigned to this partition, to keep things organized. | 
| 0x50 | 4 bytes | 0x00000000 |  | Checksum, unused | Supposedly a checksum. | 
| 0x54 | 426 bytes |  | Bootstrap Code |  | The code that loads the rest of the operating system. This is pointed to by the first 3 bytes of this sector. | 
| 0x01FE | 2 bytes | 0xAA55 | End-of-sector Marker |  | This flag indicates that this is a valid boot sector. | 

This boot partition format is roughly based upon the earlier [FAT](https://en.wikipedia.org/wiki/File_Allocation_Table) filesystem, but the fields are in different locations. Some of these fields, especially the "sectors per track", "number of heads" and "hidden sectors" fields may contain dummy values on drives where they either do not make sense or are not determinable.

The OS first looks at the 8 bytes at 0x30 to find the cluster number of the $MFT, then multiplies that number by the number of sectors per cluster (1 byte found at 0x0D). This value is the sector offset ([LBA](https://en.wikipedia.org/wiki/Logical_block_addressing)) to the $MFT, which is described below.

### Master File Table

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=33)\]

In NTFS, all file, directory and [metafile](http://en.wikipedia.org/wiki/NTFS#Metafiles) data—file name, creation date, access permissions (by the use of [access control lists](https://en.wikipedia.org/wiki/Access_control_list)), and size—are stored as metadata in the **Master File Table** (**MFT**). This abstract approach allowed easy addition of file system features during Windows NT's development—an example is the addition of fields for indexing used by the [Active Directory](https://en.wikipedia.org/wiki/Active_Directory) and the [Windows Search](https://en.wikipedia.org/wiki/Windows_Search). This also enables fast file search software to locate named local files and folders included in the MFT very quickly, without requiring any other index.

The MFT structure supports algorithms which minimize [disk fragmentation](https://en.wikipedia.org/wiki/File_system_fragmentation).<sup>[\[102\]](http://en.wikipedia.org/wiki/NTFS#cite_note-105)</sup> A directory entry consists of a filename and a "file ID" (analogous to the [inode number](https://en.wikipedia.org/wiki/Inode_number)), which is the record number representing the file in the Master File Table. The file ID also contains a reuse count to detect stale references. While this strongly resembles the W\_FID of [Files-11](https://en.wikipedia.org/wiki/Files-11), other NTFS structures radically differ.

A partial copy of the MFT, called the MFT mirror, is stored to be used in case of corruption.<sup>[\[103\]](http://en.wikipedia.org/wiki/NTFS#cite_note-106)</sup> If the first record of the MFT is corrupted, NTFS reads the second record to find the MFT mirror file. Locations for both files are stored in the boot sector.[\[104\]](http://en.wikipedia.org/wiki/NTFS#cite_note-107)

### Metafiles

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=34)\]

NTFS contains several files that define and organize the file system. In all respects, most of these files are structured like any other user file ($Volume being the most peculiar), but are not of direct interest to file system clients.<sup>[\[105\]](http://en.wikipedia.org/wiki/NTFS#cite_note-108)</sup> These metafiles define files, back up critical file system data, buffer file system changes, manage free space allocation, satisfy [BIOS](https://en.wikipedia.org/wiki/BIOS) expectations, track bad allocation units, and store security and disk space usage information. All content is in an unnamed data stream, unless otherwise indicated.

| MFT (entries 0–26 are the NTFS metafiles) |  |  | 
|---|---|---|
| Segment number | File name | Purpose | 
|---|---|---|
| 0 | `$MFT` | Describes all files on the volume, including file names, timestamps, stream names, and lists of cluster numbers where data streams reside, indexes, [security identifiers](https://en.wikipedia.org/wiki/Security_identifier), and file attributes like "read only", "compressed", "encrypted", etc. | 
| 1 | `$MFTMirr` | Duplicate of the first vital entries of $MFT, usually 4 entries (4 [kilobytes](https://en.wikipedia.org/wiki/Kilobyte)). | 
| 2 | `$LogFile` | Contains transaction log of file system metadata changes. | 
| 3 | `$Volume` | Contains information about the volume, namely the volume object identifier, [volume label](https://en.wikipedia.org/wiki/Volume_label), file system version, and volume flags (mounted, chkdsk requested, requested $LogFile resize, mounted on NT 4, volume serial number updating, structure upgrade request). This data is not stored in a data stream, but in special MFT attributes: If present, a volume object ID is stored in an $OBJECT\_ID record; the volume label is stored in a $VOLUME\_NAME record, and the remaining volume data is in a $VOLUME\_INFORMATION record. Note: volume serial number is stored in file $Boot (below). | 
| 4 | `$AttrDef` | A table of MFT attributes that associates numeric identifiers with names. | 
| 5 | `.` | [Root directory](https://en.wikipedia.org/wiki/Root_directory). Directory data is stored in $INDEX\_ROOT and $INDEX\_ALLOCATION attributes both named $I30. | 
| 6 | `$Bitmap` | An array of bit entries: each bit indicates whether its corresponding cluster is used (allocated) or free (available for allocation). | 
| 7 | `$Boot` | [Volume boot record](https://en.wikipedia.org/wiki/Volume_boot_record) (VBR). This file is always located at the first clusters on the volume. It contains [bootstrap code](https://en.wikipedia.org/wiki/Bootstrapping#Computing) (see [NTLDR](https://en.wikipedia.org/wiki/NTLDR)/[BOOTMGR](https://en.wikipedia.org/wiki/Windows_Boot_Manager)) and a [BIOS parameter block](https://en.wikipedia.org/wiki/BIOS_parameter_block) including a [volume serial number](https://en.wikipedia.org/wiki/Volume_serial_number) and cluster numbers of $MFT and $MFTMirr. | 
| 8 | `$BadClus` | A file that contains all the clusters marked as having [bad sectors](https://en.wikipedia.org/wiki/Bad_sector). This file simplifies cluster management by the chkdsk utility, both as a place to put newly discovered bad sectors, and for identifying unreferenced clusters. This file contains two data streams, even on volumes with no bad sectors: an unnamed stream contains bad sectors—it is zero length for perfect volumes; the second stream is named $Bad and contains all clusters on the volume not in the first stream. | 
| 9 | `$Secure` | [Access control list](https://en.wikipedia.org/wiki/Access_control_list) database that reduces overhead having many identical ACLs stored with each file, by uniquely storing these ACLs only in this database (contains two indices: $SII *(Standard\_Information ID)* and $SDH *([Security Descriptor](https://en.wikipedia.org/wiki/Security_Descriptor) Hash)*, which index the stream named $SDS containing actual ACL table).<sup>[\[20\]](http://en.wikipedia.org/wiki/NTFS#cite_note-insidewin2kntfs-22)</sup> | 
| 10 | `$UpCase` | A table of unicode uppercase characters for ensuring case-insensitivity in Win32 and DOS namespaces. | 
| 11 | `$Extend` | A file system directory containing various optional extensions, such as $Quota, $ObjId, $Reparse or $UsnJrnl. | 
| 12–23 | Reserved for $MFT extension entries. Extension entries are additional MFT records that contain additional attributes that do not fit in the primary record. This could occur if the file is sufficiently fragmented, has many streams, long filenames, complex security, or other rare situations. |  | 
| 24 | `$Extend\$Quota` | Holds disk quota information. Contains two index roots, named $O and $Q. | 
| 25 | `$Extend\$ObjId` | Holds [link tracking](<http://en.wikipedia.org/wiki/NTFS#Distributed_Link_Tracking_(DLT)>) information. Contains an index root and allocation named $O. | 
| 26 | `$Extend\$Reparse` | Holds [reparse point](https://en.wikipedia.org/wiki/Reparse_point) data (such as [symbolic links](https://en.wikipedia.org/wiki/Symbolic_link)). Contains an index root and allocation named $R. | 
| 27– | Beginning of regular file entries. |  | 

These metafiles are treated specially by Windows, handled directly by the `NTFS.SYS` driver and are difficult to directly view: special purpose-built tools are needed.<sup>[\[d\]](http://en.wikipedia.org/wiki/NTFS#cite_note-109)</sup> As of Windows 7, the NTFS driver completely prohibits user access, resulting in a [BSoD](https://en.wikipedia.org/wiki/BSoD) whenever an attempt to execute a metadata file is made. One such tool is the nfi.exe ("NTFS File Sector Information Utility") that is freely distributed as part of the Microsoft "OEM Support Tools". For example, to obtain information on the "$MFT"-Master File Table Segment the following command is used: `nfi.exe c:\$MFT`<sup>[\[106\]](http://en.wikipedia.org/wiki/NTFS#cite_note-support.microsoft.com-110)</sup> Another way to bypass the restriction is to use [7-Zip](https://en.wikipedia.org/wiki/7-Zip)'s file manager and go to the low-level NTFS path `\\.\X:\` (where `X:\` resembles any drive/partition). Here, 3 new folders will appear: `$EXTEND`, `[DELETED]` (a pseudo-folder that 7-Zip uses to attach files deleted from the file system to view), and `[SYSTEM]` (another pseudo-folder that contains all the NTFS metadata files). This trick can be used from removable devices ([USB](https://en.wikipedia.org/wiki/USB) flash drives, [external hard drives](https://en.wikipedia.org/wiki/External_hard_drives), [SD cards](https://en.wikipedia.org/wiki/SD_card), etc.) inside Windows, but doing this on the active partition requires offline access (namely [WinRE](https://en.wikipedia.org/wiki/WinRE)).

### Attribute lists, attributes, and streams

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=35)\]

For each file (or directory) described in the MFT record, there is a linear repository of stream descriptors (also named *attributes*), packed together in one or more MFT records (containing the so-called *attributes list*), with extra padding to fill the fixed 1 KB size of every MFT record, and that fully describes the effective streams associated with that file.

Each attribute has an attribute type (a fixed-size integer mapping to an attribute definition in file $AttrDef), an optional attribute name (for example, used as the name for an alternate data stream), and a value, represented in a sequence of bytes. For NTFS, the standard data of files, the alternate data streams, or the index data for directories are stored as attributes.

According to $AttrDef, some attributes can be either resident or non-resident. The $DATA attribute, which contains file data, is such an example. When the attribute is resident (which is represented by a flag), its value is stored directly in the MFT record. Otherwise, clusters are allocated for the data, and the cluster location information is stored as data runs in the attribute.

- For each file in the MFT, the attributes identified by *attribute type, attribute name* must be unique. Additionally, NTFS has some ordering constraints for these attributes.
- There is a predefined null attribute type, used to indicate the end of the list of attributes in one MFT record. It must be present as the last attribute in the record (all other storage space available after it will be ignored and just consists of padding bytes to match the record size in the MFT).
- Some attribute types are required and must be present in each MFT record, except unused records that are just indicated by null attribute types.
  - This is the case for the $STANDARD\_INFORMATION attribute that is stored as a fixed-size record and contains the [timestamps](https://en.wikipedia.org/wiki/Timestamp) and other basic single-bit attributes (compatible with those managed by [FAT](https://en.wikipedia.org/wiki/File_Allocation_Table) in DOS or [Windows 9x](https://en.wikipedia.org/wiki/Windows_9x)).
- Some attribute types cannot have a name and must remain anonymous.
  - This is the case for the standard attributes, or for the preferred NTFS "filename" attribute type, or the "short filename" attribute type, when it is also present (for compatibility with DOS-like applications, see below). It is also possible for a file to contain only a short filename, in which case it will be the preferred one, as listed in the Windows Explorer.
  - The filename attributes stored in the attribute list do not make the file immediately accessible through the [hierarchical file system](https://en.wikipedia.org/wiki/Hierarchical_file_system). In fact, all the filenames must be indexed separately in at least one other directory on the same volume. There it must have its own MFT record and its own [security descriptors](https://en.wikipedia.org/wiki/Security_descriptor) and attributes that reference the MFT record number for this file. This allows the same file or directory to be "hardlinked" several times from several containers on the same volume, possibly with distinct filenames.
- The default data stream of a regular file is a stream of type $DATA but with an anonymous name, and the ADSs are similar but must be named.
- On the other hand, the default data stream of directories has a distinct type, but are not anonymous: they have an attribute name ("$I30" in NTFS 3+) that reflects its indexing format.

All attributes of a given file may be displayed by using the nfi.exe ("NTFS File Sector Information Utility") that is freely distributed as part of the Microsoft "OEM Support Tools".[\[106\]](http://en.wikipedia.org/wiki/NTFS#cite_note-support.microsoft.com-110)

Windows system calls may handle alternate data streams.<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup> Depending on the operating system, utility and remote file system, a file transfer might silently strip data streams.<sup>[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)</sup> A safe way of copying or moving files is to use the BackupRead and BackupWrite system calls, which allow programs to enumerate streams, to verify whether each stream should be written to the destination volume and to knowingly skip unwanted streams.[\[3\]](http://en.wikipedia.org/wiki/NTFS#cite_note-How_NTFS_Works-3)

### Resident vs. non-resident attributes

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=36)\]

To optimize the storage and reduce the I/O overhead for the very common case of attributes with very small associated value, NTFS prefers to place the value within the attribute itself (if the size of the attribute does not then exceed the maximum size of an MFT record), instead of using the MFT record space to list clusters containing the data; in that case, the attribute will not store the data directly but will just store an allocation map (in the form of *data runs*) pointing to the actual data stored elsewhere on the volume.<sup>[\[107\]](http://en.wikipedia.org/wiki/NTFS#cite_note-111)</sup> When the value can be accessed directly from within the attribute, it is called "resident data" (by [computer forensics](https://en.wikipedia.org/wiki/Computer_forensics) workers). The amount of data that fits is highly dependent on the file's characteristics, but 700 to 800 bytes is common in single-stream files with non-lengthy filenames and no ACLs.

- Some attributes (such as the preferred filename, the basic file attributes) cannot be made non-resident. For non-resident attributes, their allocation map must fit within MFT records.
- Encrypted-by-NTFS, sparse data streams, or compressed data streams cannot be made resident.
- The format of the allocation map for non-resident attributes depends on its capability of supporting sparse data storage. In the current implementation of NTFS, once a non-resident data stream has been marked and converted as sparse, it cannot be changed back to non-sparse data, so it cannot become resident again, unless this data is fully truncated, discarding the sparse allocation map completely.
- When a non-resident attribute is so fragmented that its effective allocation map cannot fit entirely within one MFT record, NTFS stores the attribute in multiple records. The first one among them is called the base record, while the others are called extension records. NTFS creates a special attribute $ATTRIBUTE\_LIST to store information mapping different parts of the long attribute to the MFT records, which means the allocation map may be split into multiple records. The $ATTRIBUTE\_LIST itself can also be non-resident, but its own allocation map must fit within one MFT record.
- When there are too many attributes for a file (including ADS's, extended attributes, or [security descriptors](https://en.wikipedia.org/wiki/Security_descriptor)), so that they cannot fit all within the MFT record, extension records may also be used to store the other attributes, using the same format as the one used in the base MFT record, but without the space constraints of one MFT record.

The allocation map is stored in a form of *data runs* with compressed encoding. Each data run represents a contiguous group of clusters that store the attribute value. For files on a multi-GB volume, each entry can be encoded as 5 to 7 bytes, which means a 1 [KB](https://en.wikipedia.org/wiki/Kilobyte) MFT record can store about 100 such data runs. However, as the $ATTRIBUTE\_LIST also has a size limit, it is dangerous to have more than 1 million fragments of a single file on an NTFS volume, which also implies that it is in general not a good idea to use NTFS compression on a file larger than 10 [GB](https://en.wikipedia.org/wiki/Gigabyte).[\[108\]](http://en.wikipedia.org/wiki/NTFS#cite_note-112)

The NTFS file system driver will sometimes attempt to relocate the data of some of the attributes that can be made non-resident into the clusters, and will also attempt to relocate the data stored in clusters back to the attribute inside the MFT record, based on priority and preferred ordering rules, and size constraints.

Since resident files do not directly occupy clusters ("allocation units"), it is possible for an NTFS volume to contain more files on a volume than there are clusters. For example, a 74.5 GB partition NTFS formats with 19,543,064 clusters of 4 KB. Subtracting system files (a 64 [MB](https://en.wikipedia.org/wiki/Megabyte) log file, a 2,442,888-byte Bitmap file, and about 25 clusters of fixed overhead) leaves 19,526,158 clusters free for files and indices. Since there are four MFT records per cluster, this volume theoretically could hold almost 4 × 19,526,158 = 78,104,632 resident files.

### Opportunistic locks

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=37)\]

Opportunistic file locks (oplocks) allow clients to alter their buffering strategy for a given file or stream in order to increase performance and reduce network use.<sup>[\[109\]](http://en.wikipedia.org/wiki/NTFS#cite_note-113)</sup> Oplocks apply to the given open stream of a file and do not affect oplocks on a different stream.

Oplocks can be used to transparently access files in the background. A network client may avoid writing information into a file on a remote server if no other process is accessing the data, or it may buffer read-ahead data if no other process is writing data.

Windows supports four different types of oplocks:

- Level 2 (or shared) oplock: multiple readers, no writers (i.e. read caching).
- Level 1 (or exclusive) oplock: exclusive access with arbitrary buffering (i.e. read and write caching).
- Batch oplock (also exclusive): a stream is opened on the server, but closed on the client machine (i.e. read, write and handle caching).
- Filter oplock (also exclusive): applications and file system filters can "back out" when others try to access the same stream (i.e. read and write caching) (since Windows 2000)

Opportunistic locks have been enhanced in Windows 7 and Windows Server 2008 R2 with per-client oplock keys.[\[110\]](http://en.wikipedia.org/wiki/NTFS#cite_note-114)

### Time

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=38)\]

Windows NT and its descendants keep internal timestamps as [UTC](https://en.wikipedia.org/wiki/UTC) and make the appropriate conversions for display purposes; all NTFS timestamps are in UTC.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>

For historical reasons, the versions of Windows that do not support NTFS all keep time internally as local zone time, and therefore so does the [FAT](https://en.wikipedia.org/wiki/File_Allocation_Table) file system. This means that when files are copied or moved between NTFS and FAT partitions, the OS needs to convert timestamps on the fly. But if some files are moved when [daylight saving time](https://en.wikipedia.org/wiki/Daylight_saving_time) (DST) is in effect, and other files are moved when [standard time](https://en.wikipedia.org/wiki/Standard_time) is in effect, there can be some ambiguities in the conversions. As a result, especially shortly after one of the days on which local zone time changes, users may observe that some files have timestamps that are incorrect by one hour. Due to the differences in implementation of DST in different jurisdictions, this can result in a potential timestamp error of up to 4 hours in any given 12 months.[\[111\]](http://en.wikipedia.org/wiki/NTFS#cite_note-115)

This problem is further exacerbated for any computers for which local time zone changes sometimes (e.g. due to moving the computer from one time zone to another, as often happens with laptops and other portable devices).

## See also

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=39)\]

- [Comparison of file systems](https://en.wikipedia.org/wiki/Comparison_of_file_systems)
- [NTFSDOS](https://en.wikipedia.org/wiki/NTFSDOS)
- [ntfsresize](https://en.wikipedia.org/wiki/Ntfsresize)
- [WinFS](https://en.wikipedia.org/wiki/WinFS)
- [ReFS](https://en.wikipedia.org/wiki/ReFS), a newer Microsoft filesystem

## Notes

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=40)\]

1. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-1) [3](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-2) [4](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-3) [5](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-4) [6](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-5) [7](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-6) [8](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-7) [9](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-8) [10](http://en.wikipedia.org/wiki/NTFS#cite_ref-units_5-9) 1 [byte](https://en.wikipedia.org/wiki/Byte) = 8 [bits](https://en.wikipedia.org/wiki/Bit)
1 KB = 1,024 bytes
1 MB = 1,048,576 bytes
1 GB = 1,073,741,824 bytes
1 TB = 1,099,511,627,776 bytes
1 PB = 1,125,899,906,842,624 bytes
1 EB = 1,152,921,504,606,846,976 bytes
2. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-date-limit_9-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-date-limit_9-1) ntfs-3g interprets it as signed integer while ntfs3 as unsigned, though the latter seems more probable given that the signed value will either roll over into well [Before Christ](https://en.wikipedia.org/wiki/Before_Christ) in the year 30828 if negative values are allowed, or become a de-facto 63-bit unsigned integer if only positive values are allowed, wasting the space for one bit. Given that NTFS is proprietary and largely only known through reverse-engineering, Microsoft has not publicly stated which is intended. [ntfsdoc.pdf](http://dubeyko.com/development/FileSystems/NTFS/ntfsdoc.pdf) doesn't specify it either. But it won't make a difference until the year 30828 anyway.
3. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-29) Can also be 32-bit, provided that the firmware and operating system loader are size-matched.
4. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-109) Since Windows XP, it is very difficult to view a listing of these files: they exist in the root directory's index, but the Win32 interface filters them out. In NT 4.0, the command line `dir` command would list the metafiles in the root directory if `/a` were specified. In Windows 2000, `dir /a` stopped working, but `dir /a \$MFT` worked.

## References

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=41)\]

1. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-karresand2019_1-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-karresand2019_1-1) Karresand, Martin; Axelsson, Stefan; Dyrkolbotn, Geir Olav (2019-07-01). ["Using NTFS Cluster Allocation Behavior to Find the Location of User Data"](https://doi.org/10.1016%2Fj.diin.2019.04.018). *Digital Investigation*. **29**: –51–S60. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/j.diin.2019.04.018](https://doi.org/10.1016%2Fj.diin.2019.04.018). [hdl](<https://en.wikipedia.org/wiki/Hdl_(identifier)>):[11250/2631756](https://hdl.handle.net/11250%2F2631756). [ISSN](<https://en.wikipedia.org/wiki/ISSN_(identifier)>) [1742-2876](https://search.worldcat.org/issn/1742-2876). [S2CID](<https://en.wikipedia.org/wiki/S2CID_(identifier)>) [199004263](https://api.semanticscholar.org/CorpusID:199004263).
2. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfs_abbr_2-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfs_abbr_2-1) ["Glossary"](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-efsr/230807ac-20be-494f-86e3-4c8ac23ea584). *\[MS-EFSR\]: Encrypting File System Remote (EFSRPC) Protocol*. Microsoft. 14 November 2013.
3. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-1) [3](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-2) [4](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-3) [5](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-4) [6](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-5) [7](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-6) [8](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-7) [9](http://en.wikipedia.org/wiki/NTFS#cite_ref-How_NTFS_Works_3-8) ["How NTFS Works"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc781134(v=ws.10)>). *Windows Server 2003 Technical Reference*. Microsoft. 8 October 2009. Retrieved 25 January 2025.
4. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-4) ["B\*Trees – NTFS Directory Trees – Concept – NTFS Documentation"](https://web.archive.org/web/20190513230245/https://flatcap.org/linux-ntfs/ntfs/concepts/tree/index.html). *flatcap.org*. Archived from [the original](https://flatcap.org/linux-ntfs/ntfs/concepts/tree/index.html) on 2019-05-13. Retrieved 2019-05-13.
5. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-MS-FSA_id_1_6-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-MS-FSA_id_1_6-1) [3](http://en.wikipedia.org/wiki/NTFS#cite_ref-MS-FSA_id_1_6-2) [4](http://en.wikipedia.org/wiki/NTFS#cite_ref-MS-FSA_id_1_6-3) ["Appendix A: Product Behavior"](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/4e3695bd-7574-4f24-a223-b4679c065b63#Appendix_A_1). *\[MS-FSA\]: File System Algorithms*. Microsoft. 2018-09-12. Retrieved 2018-10-01. NTFS uses a default cluster size of 4 KB, a maximum cluster size of 64 KB on Windows 10 v1703 operating system and Windows Server 2016 and prior, and 2 MB on Windows 10 v1709 operating system and Windows Server 2019 and later, and a minimum cluster size of 512 bytes.
6. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-MS-FSA_7-0) ["Appendix A: Product Behavior"](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-fsa/4e3695bd-7574-4f24-a223-b4679c065b63). *\[MS-FSA\]: File System Algorithms*. Microsoft. 14 November 2013. Retrieved 2012-09-21.
7. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfsdoc_8-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfsdoc_8-1) [3](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfsdoc_8-2) Russon, Richard; Fledel, Yuval. ["NTFS Documentation"](http://dubeyko.com/development/FileSystems/NTFS/ntfsdoc.pdf) (PDF). [Archived](https://ghostarchive.org/archive/20221009/http://dubeyko.com/development/FileSystems/NTFS/ntfsdoc.pdf) (PDF) from the original on 2022-10-09. Retrieved 2011-06-26.
8. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-singleinstancestorage_10-0) Rick Vanover (14 September 2011). ["Windows Server 8 data deduplication"](https://web.archive.org/web/20160718150957/http://www.techrepublic.com/blog/the-enterprise-cloud/windows-server-8-data-deduplication-what-you-need-to-know/). Archived from [the original](https://www.techrepublic.com/blog/the-enterprise-cloud/windows-server-8-data-deduplication-what-you-need-to-know/) on 2016-07-18. Retrieved 2011-12-02.
9. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-11) Indge, Nick (19 October 2026). ["ReactOS reaches major milestone with NTFS install support"](https://arstechnica.com/information-technology/2026/10/reactos-reaches-major-milestone-with-ntfs-install-support/). *Ars Technica*.
10. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-12) "The New Technology File System". *Forensic Computing*. 2007. pp. 215–275. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1007/978-1-84628-732-9\_6](https://doi.org/10.1007%2F978-1-84628-732-9_6). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-84628-397-0](https://en.wikipedia.org/wiki/Special:BookSources/978-1-84628-397-0).
11. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-13) Weiss, David (2022-08-01). ["What Is NTFS and How Does It Work?"](https://www.datto.com/blog/what-is-ntfs-and-how-does-it-work/). *Datto*. Retrieved 2024-08-14.
12. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-14) Hassan, Nihad Ahmad; Hijazi, Rami (2017). "Data Hiding Under Windows® OS File Structure". *Data Hiding Techniques in Windows OS*. pp. 97–132. [doi](<https://en.wikipedia.org/wiki/Doi_(identifier)>):[10.1016/B978-0-12-804449-0.00004-X](https://doi.org/10.1016%2FB978-0-12-804449-0.00004-X). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-12-804449-0](https://en.wikipedia.org/wiki/Special:BookSources/978-0-12-804449-0).
13. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-Custer,_Helen_15-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-Custer,_Helen_15-1) Custer, Helen (1994). [*Inside the Windows NT File System*](https://archive.org/details/insidewindowsntf00cust). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-55615-660-1](https://en.wikipedia.org/wiki/Special:BookSources/978-1-55615-660-1).
14. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-16) ["NTFS3 — The Linux Kernel documentation"](https://www.kernel.org/doc/html/latest/filesystems/ntfs3.html). *www.kernel.org*. Retrieved 2021-12-02.
15. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-17) ["ntfs-3g"](https://www.freebsd.org/cgi/man.cgi?query=ntfs-3g&format=html). *www.freebsd.org*. Retrieved 2021-12-02.
16. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-18) [Arch Linux - ntfs-3g 2022.10.3-1 (x86\_64)](https://archlinux.org/packages/extra/x86_64/ntfs-3g/)
17. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-19) Kozierok, Charles (14 February 2018). ["Overview and History of NTFS"](https://www.karlstechnology.com/blog/history-of-ntfs/). The PC Guide. Retrieved May 30, 2019.
18. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-20) Custer, Helen (1994). [*Inside the Windows NT File System*](https://archive.org/details/insidewindowsntf00cust). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). p. vii. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-55615-660-1](https://en.wikipedia.org/wiki/Special:BookSources/978-1-55615-660-1).
19. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-21) ["Recovering Windows NT After a Boot Failure on an NTFS Drive"](http://support.microsoft.com/kb/q129102/). Microsoft. November 1, 2006.
20. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-insidewin2kntfs_22-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-insidewin2kntfs_22-1) [Russinovich, Mark](https://en.wikipedia.org/wiki/Mark_Russinovich) (30 June 2006). ["Inside Win2K NTFS, Part 1"](<https://learn.microsoft.com/en-us/previous-versions/ms995846(v=msdn.10)>). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). Retrieved 2008-04-18.
21. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-23) ["What's New in Windows NT 4.0 Service Pack 4?"](https://web.archive.org/web/19990117055557/http://www.microsoft.com/ntserver/nts/exec/overview/NT4SP4whatnew.asp). *Microsoft.com*. 12 January 1999. Archived from [the original](http://www.microsoft.com/ntserver/nts/exec/overview/NT4SP4whatnew.asp) on 17 January 1999. Retrieved 17 August 2018.
22. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-24) ["New Capabilities and Features of the NTFS 3.1 File System"](https://web.archive.org/web/20061116110405/http://support.microsoft.com/kb/310749). Microsoft. 1 December 2007. Archived from [the original](http://support.microsoft.com/kb/310749) on Nov 16, 2006.
23. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-25) ["NTFS Overview"](https://www.ntfs.com/ntfs_basics.htm). LSoft Technologies Inc.
24. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-26) Loveall, John (2006). ["Storage improvements in Windows Vista and Windows Server 2008"](http://download.microsoft.com/download/5/b/9/5b97017b-e28a-4bae-ba48-174cf47d23cd/STO123_WH06.ppt) (PowerPoint). Microsoft. pp. 14–20. Retrieved 2007-09-04.
25. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-27) ["Windows support for hard disks that are larger than 2 TB"](https://learn.microsoft.com/en-us/troubleshoot/windows-server/backup-and-storage/support-for-hard-disks-exceeding-2-tb). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. 2013-06-26. Retrieved 2024-08-08.
26. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-28) ["Default cluster size for NTFS, FAT, and exFAT"](https://web.archive.org/web/20240309213220/https://support.microsoft.com/en-us/topic/default-cluster-size-for-ntfs-fat-and-exfat-9772e6f1-e31a-00d7-e18f-73169155af95). *Microsoft Support*. Archived from [the original](https://support.microsoft.com/en-us/topic/default-cluster-size-for-ntfs-fat-and-exfat-9772e6f1-e31a-00d7-e18f-73169155af95) on 2024-03-09.
27. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-30) ["Booting from GPT"](http://www.rodsbooks.com/gdisk/booting.html). *Rodsbooks.com*. Retrieved 22 September 2018.
28. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-31) ["NTFS vs FAT vs exFAT – NTFS.com"](https://www.ntfs.com/ntfs_vs_fat.htm). *www.ntfs.com*. Retrieved 2021-01-19.
29. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-techBlog2007_32-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-techBlog2007_32-1) cfsbloggers (July 14, 2006). ["How restore points and other recovery features in Windows Vista are affected when dual-booting with Windows XP"](https://web.archive.org/web/20060718011852/http://blogs.technet.com/filecab/archive/2006/07/14/441829.aspx). *The Filing Cabinet*. Archived from [the original](http://blogs.technet.com/filecab/archive/2006/07/14/441829.aspx) on 2006-07-18. Retrieved 2007-03-21.
30. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-33) ["How to Convert FAT Disks to NTFS"](https://www.karlstechnology.com/blog/convert-fat-disks-to-ntfs/). *Karl's Technology*. 18 December 2017. Retrieved May 30, 2019.
31. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-34) ["FAQ: How to use Convert.exe to convert a partition to the NTFS file system"](https://web.archive.org/web/20231206011046/https://www.eduhk.hk/ocio/content/faq-how-convert-fat32-file-system-ntfs-windows-xp). *The Educationsl University of Hong Kong*. 2007-02-12. Archived from [the original](https://www.eduhk.hk/ocio/content/faq-how-convert-fat32-file-system-ntfs-windows-xp) on 2023-12-06. Retrieved 2010-12-26.
32. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-35) ["FreeBSD 3.2 Release Notes"](https://www.freebsd.org/releases/3.2R/notes.html). 17 May 1999. Retrieved 2020-06-15.
33. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-OpenBSDman_36-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-OpenBSDman_36-1) ["mount\_ntfs – OpenBSD manual pages"](https://man.openbsd.org/mount_ntfs.8). Retrieved 2020-06-15.
34. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-37) ["Announcing NetBSD 1.5"](https://www.netbsd.org/releases/formal-1.5/NetBSD-1.5.html). 6 December 2000. Retrieved 2020-06-15.
35. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-38) ["OpenBSD 4.9"](http://openbsd.com/49.html). *Openbsd.com*. Retrieved 22 September 2018.
36. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-LinuxNTFSCredits_39-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-LinuxNTFSCredits_39-1) ["NTFS Credits and History"](https://web.archive.org/web/20210924232137/https://flatcap.org/linux-ntfs/misc.html). *Linux-NTFS Project*. Archived from [the original](https://flatcap.org/linux-ntfs/misc.html) on 2021-09-24. Retrieved 2021-09-24.
37. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-40) ["Kernel development"](https://lwn.net/2002/0502/kernel.php3). *lwn.net*. 2 May 2002. Retrieved 2021-09-05.
38. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-41) ["Release notes for v2.5.11"](https://cdn.kernel.org/pub/linux/kernel/v2.5/ChangeLog-2.5.11). 29 April 2002. Retrieved 2021-09-05.
39. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-42) ["2.6.15 changelog"](https://web.archive.org/web/20210905125357/https://kernelnewbies.org/Linux_2_6_15). *Linux project*. 3 January 2006. Archived from [the original](https://kernelnewbies.org/Linux_2_6_15) on 2021-09-05. Retrieved 2021-09-05.
40. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-43) Anderson, Tim (2021-09-06). ["GitHub merges 'useless garbage' says Linus Torvalds as new NTFS support added to Linux kernel 5.15"](https://www.theregister.com/2021/09/06/github_merges_useless_garbage_says/). *The Register*. Retrieved 2021-09-07.
41. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-44) ["OpenBSD adds fuse(4) support for adding file systems in userland"](http://undeadly.org/cgi?action=article&sid=20131108082749&mode=expanded&count=2). [OpenBSD Journal](https://en.wikipedia.org/wiki/OpenBSD_Journal). 2013-11-08. Retrieved 2013-11-08.
42. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-45) ["NTFS-3G Stable Read/Write Driver"](http://www.ntfs-3g.org/). 2009-07-25.
43. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-46) ["Tuxera NTFS for Mac"](http://www.tuxera.com/products/tuxera-ntfs-for-mac/). Tuxera. August 30, 2011. Retrieved September 20, 2011.
44. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-47) ["Jan Kratochvil: Captive: The first free NTFS read/write filesystem for GNU/Linux"](http://www.jankratochvil.net/project/captive/). Retrieved 2020-06-15.
45. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-48) [PATCH v9 00/17 ntfs filesystem remakeall](https://lore.kernel.org/all/20260213081804.13351-1-linkinjeon@kernel.org/)
46. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-49) [The Linux NTFS filesystem driver](https://docs.kernel.org/filesystems/ntfs.html)
47. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-50) [A new NTFS](https://lwn.net/Articles/1055062/#ntfs)
48. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-51) ["About Tuxera"](https://www.tuxera.com/company/our-story/). Retrieved 2020-06-15.
49. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-52) ["10.6: Enable native NTFS read/write support"](https://web.archive.org/web/20210905122854/http://hints.macworld.com/article.php?story=20090913140023382). 1 October 2009. Archived from [the original](http://hints.macworld.com/article.php?story=20090913140023382) on 5 September 2021. Retrieved 5 September 2021.
50. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-53) ["Microsoft NTFS for Mac"](https://www.paragon-software.com/home/ntfs-mac/). Paragon Software Group. Retrieved August 8, 2024.
51. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-54) ["The Leader in Mass Data Storage Solutions | Seagate US"](https://web.archive.org/web/20110210152004/http://www.seagate.com/ww/v/index.jsp?locale=en-US&name=goflex-software&vgnextoid=11c1fab114b48210VgnVCM1000001a48090aRCRD). *Seagate.com*. Archived from [the original](http://www.seagate.com/ww/v/index.jsp?locale=en-US&name=goflex-software&vgnextoid=11c1fab114b48210VgnVCM1000001a48090aRCRD) on February 10, 2011.
52. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-55) ["NTFS plugin for NetDrive"](https://ecsoft2.org/ntfs-plugin-netdrive). *ecsoft2.org*. Retrieved 2020-09-09.
53. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-56) ["NetDrive for OS/2"](https://www.arcanoae.com/shop/netdrive-for-os2/). *arcanoae.com*. Retrieved 2020-09-09.
54. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-57) ["Avira NTFS4DOS Personal"](https://web.archive.org/web/20100619161828/http://www.free-av.com/en/tools/11/avira_ntfs4dos_personal.html). Archived from [the original](http://www.free-av.com/en/tools/11/avira_ntfs4dos_personal.html) on June 19, 2010. Retrieved 2009-07-25.
55. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-58) ["Download Avira NTFS4DOS Personal 1.9"](https://web.archive.org/web/20131110224951/http://www.softpedia.com/progDownload/Avira-NTFS4DOS-Personal-Download-104314.html). Archived from [the original](http://www.softpedia.com/progDownload/Avira-NTFS4DOS-Personal-Download-104314.html) on 10 November 2013. Retrieved 22 September 2018.
56. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-:0_59-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-:0_59-1) ["How Security Descriptors and Access Control Lists Work"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc781716(v=ws.10)>). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 8 October 2009. Retrieved 4 September 2015.
57. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-60) Morello, John (February 2007). ["Security Watch Deploying EFS: Part 1"](<https://learn.microsoft.com/en-us/previous-versions/technet-magazine/cc162507(v=msdn.10)>). *Technet Magazine*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). Retrieved 2025-01-25.
58. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-61) ["How EFS Works"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc962103(v=technet.10)>). *Windows 2000 Server Resource Kit*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 18 July 2012. Retrieved 25 January 2025.
59. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-62) ["Windows 8 volume compatibility considerations with prior versions of Windows"](https://learn.microsoft.com/en-us/archive/technet-wiki/15645.windows-8-volume-compatibility-considerations-with-prior-versions-of-windows). 17 January 2024. Retrieved 2024-08-08.
60. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-63) ["Change Journals"](https://learn.microsoft.com/en-us/windows/win32/fileio/change-journals). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 7 January 2021. Retrieved 2023-08-12.
61. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-64) ["Creating, Modifying, and Deleting a Change Journal (Windows)"](https://learn.microsoft.com/en-us/windows/win32/fileio/creating-modifying-and-deleting-a-change-journal). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 7 January 2021. Retrieved 2023-08-12.
62. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-65) ["Chapter 29 – POSIX Compatibility"](<https://learn.microsoft.com/en-us/previous-versions//cc768080(v=technet.10)>). *MS Windows NT Workstation 4.0 Resource Guide*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 1995. Retrieved 25 January 2025.
63. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-66) ["Hard Links and Junctions"](https://learn.microsoft.com/en-us/windows/win32/fileio/hard-links-and-junctions). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 21 June 2024. Retrieved 25 January 2025.
64. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-67) ["CreateHardLinkA function (winbase.h)"](https://learn.microsoft.com/en-us/windows/win32/api/winbase/nf-winbase-createhardlinka). June 2023. Retrieved 25 January 2025.
65. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-68) ["Streams – Sysinternals"](https://learn.microsoft.com/en-us/sysinternals/downloads/streams). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 23 March 2021. Retrieved 12 August 2023.
66. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-69) ["What's New in Windows PowerShell 5.0 - PowerShell § New features in Windows PowerShell 3.0"](https://learn.microsoft.com/en-us/previous-versions/powershell/scripting/windows-powershell/whats-new/what-s-new-in-windows-powershell-50?view=powershell-7.3#improvements-to-existing-core-cmdlets-and-providers). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. 16 December 2022. Retrieved 4 January 2026.
67. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-70) ["about\_FileSystem\_Provider - PowerShell"](https://learn.microsoft.com/en-us/powershell/module/microsoft.powershell.core/about/about_filesystem_provider?view=powershell-7.5#stream-string). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. 30 September 2025. Retrieved 4 January 2026.
68. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-71) [Russinovich, Mark E.](https://en.wikipedia.org/wiki/Mark_Russinovich); Solomon, David A.; Ionescu, Alex (2009). "File Systems". *Windows Internals* (5th ed.). Microsoft Press. p. 921. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-0-7356-2530-3](https://en.wikipedia.org/wiki/Special:BookSources/978-0-7356-2530-3). One component in Windows that uses multiple data streams is the Attachment Execution Service\[...\] depending on which zone the file was downloaded from \[...\] Windows Explorer might warn the user
69. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-72) Boyd, Christopher (26 October 2022). ["Malformed signature trick can bypass Mark of the Web"](https://www.malwarebytes.com/blog/news/2022/10/malware-authors-use-malformed-signature-trick-to-bypass-mark-of-the-web). *Malwarebytes*. Retrieved 2023-05-15.
70. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-73) DHB-MSFT (28 February 2023). ["Macros from the internet are blocked by default in Office – Deploy Office"](https://learn.microsoft.com/en-us/deployoffice/security/internet-macros-blocked). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. Retrieved 2023-05-15.
71. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-74) ["Malware utilising Alternate Data Streams?"](https://web.archive.org/web/20110223051226/https://www.auscert.org.au/render.html?it=7967). *AusCERT Web Log*. 21 August 2007. Archived from [the original](https://www.auscert.org.au/render.html?it=7967) on 2011-02-23.
72. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-75) ["Fafalone/ZoneStripper"](https://github.com/fafalone/ZoneStripper). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*.
73. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-76) ["File Compression and Decompression"](http://msdn.microsoft.com/library/default.asp?url=/library/en-us/fileio/fs/file_compression_and_decompression.asp). MSDN Platform SDK: File Systems. Retrieved 2005-08-18.
74. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-77) ["The Default Cluster Size for the NTFS and FAT File Systems"](http://support.microsoft.com/kb/314878). Microsoft. January 31, 2002. Retrieved 2012-01-10.
75. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-78) Jean-Pierre André. ["Data Compression"](https://web.archive.org/web/20130727152956/http://www.tuxera.com/community/ntfs-3g-advanced/data-compression/). *Tuxera*. Archived from [the original](http://www.tuxera.com/community/ntfs-3g-advanced/data-compression/) on 2013-07-27. Retrieved 25 April 2025.
76. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-79) Conway, Adam (2025-05-01). ["I use this free, open-source tool to significantly compress my games on Windows without any performance loss"](https://www.xda-developers.com/free-open-source-tool-compress-games-windows-compactgui/). *XDA*. Retrieved 2026-02-07.
77. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-80) Masiero, Manuel (2011-12-01). ["Should You Compress Data On Your SSD?"](http://www.tomshardware.com/reviews/ssd-ntfs-compression,3073-11.html). *Tom's Hardware*. Bestofmedia Group. Retrieved 2013-04-05.
78. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-understanding-ntfs-compression_81-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-understanding-ntfs-compression_81-1) Middleton, Dennis. ["Understanding NTFS Compression"](https://web.archive.org/web/20110629043102/http://blogs.msdn.com/b/ntdebugging/archive/2008/05/20/understanding-ntfs-compression.aspx). *Ntdebugging Blog*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). Archived from [the original](http://blogs.msdn.com/b/ntdebugging/archive/2008/05/20/understanding-ntfs-compression.aspx) on 29 June 2011. Retrieved 2011-03-16.
79. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-82) ["Shrinking the gap: carving NTFS-compressed files"](https://www.forensicfocus.com/articles/shrinking-the-gap-carving-ntfs-compressed-files/). Retrieved 2011-05-29.
80. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-83) ["Disk Concepts and Troubleshooting"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc977213(v=technet.10)>). *[Windows 2000 Server Resource Kit](https://en.wikipedia.org/wiki/Windows_Resource_Kit)*. Microsoft. 11 September 2008. Replacing the Boot Sector with the Emergency Repair Process. Retrieved 2012-03-26.
81. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-ms-xca_84-0) ["\[MS-XCA\]: Xpress Compression Algorithm"](https://learn.microsoft.com/en-us/openspecs/windows_protocols/ms-xca/a8b7cb0a-92a6-4187-a23b-5e14273b96f8). 31 January 2023.
82. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-wmilib-compression_85-0) ["wimlib: the open source Windows Imaging (WIM) library – Compression algorithm"](https://wimlib.net/compression.html).
83. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-compactos_86-0) ["Compact OS, single-instancing, and image optimization"](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/compact-os). Microsoft. Retrieved 1 October 2019.
84. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-oldnewthing-wof_87-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-oldnewthing-wof_87-1) [3](http://en.wikipedia.org/wiki/NTFS#cite_ref-oldnewthing-wof_87-2) [4](http://en.wikipedia.org/wiki/NTFS#cite_ref-oldnewthing-wof_87-3) Raymond Chen (18 June 2019). ["What is WofCompressedData? Does WOF mean that Windows is a dog?"](https://devblogs.microsoft.com/oldnewthing/20190618-00/?p=102597). *Microsoft DevBlogs*.
85. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-88) Biggers, Eric (29 April 2019). ["NTFS-3G plugin for reading "system compressed" files"](https://github.com/ebiggers/ntfs-3g-system-compression). *GitHub*. Retrieved 1 October 2019.
86. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-89) ["Re: \[ntfs-3g-devel\] Experimental support for Windows 10 "System Compressed" files"](https://sourceforge.net/p/ntfs-3g/mailman/message/34481588/). *SourceForge.net*. Retrieved 1 October 2019.
87. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-90) ["DISM Overview"](https://learn.microsoft.com/en-us/windows-hardware/manufacture/desktop/what-is-dism). 15 December 2021.
88. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-compact-reference_91-0) ["Compact"](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact). 3 February 2023.
89. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-wimboot_92-0) ["Windows Image File Boot (WIMBoot) Overview"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-8.1-and-8/dn594399(v=win.10)>). 10 March 2015.
90. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-93) ["Sparse Files"](https://learn.microsoft.com/en-us/windows/win32/fileio/sparse-files). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 7 January 2021. Retrieved 25 January 2025.
91. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-94) Kandoth, Suresh B. (4 March 2009). ["Sparse File Errors: 1450 or 665 due to file fragmentation: Fixes and Workarounds"](https://web.archive.org/web/20131021122654/http://blogs.msdn.com/b/psssql/archive/2009/03/04/sparse-file-errors-1450-or-665-due-to-file-fragmentation-fixes-and-workarounds.aspx). *CSS SQL Server Engineers*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). Archived from [the original](http://blogs.msdn.com/b/psssql/archive/2009/03/04/sparse-file-errors-1450-or-665-due-to-file-fragmentation-fixes-and-workarounds.aspx) on 21 October 2013. Retrieved 21 October 2013.
92. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-95) ["Sparse Files and Disk Quotas"](https://learn.microsoft.com/en-us/windows/win32/fileio/sparse-files-and-disk-quota). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 15 August 2023. Retrieved 25 January 2025.
93. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-96) ["About Transactional NTFS"](https://learn.microsoft.com/en-us/windows/win32/fileio/about-transactional-ntfs). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 7 January 2021. Retrieved 2025-01-25.
94. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-NTFS-TxF_97-0) ["Transactional NTFS (TxF)"](https://learn.microsoft.com/en-us/windows/win32/fileio/transactional-ntfs-portal). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 20 July 2022. Retrieved 12 August 2023.
95. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-98) Raymond Chen (2009-03-06). ["Why is the Win32 epoch January 1, 1601? – The Old New Thing"](https://web.archive.org/web/20160817062401/https://blogs.msdn.microsoft.com/oldnewthing/20090306-00/?p=18913). Archived from [the original](https://blogs.msdn.microsoft.com/oldnewthing/20090306-00/?p=18913) on 2016-08-17. Retrieved 2025-07-17.
96. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-99) ["Unable to open content synced in a OneDrive folder on an external drive"](https://support.microsoft.com/en-us/office/unable-to-open-content-synced-in-a-onedrive-folder-on-an-external-drive-d38a7d5e-c099-4b72-8d84-3f62f2efc929). *Microsoft Support*. Retrieved 2021-04-03.
97. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-ntfs-3g_100-0) André, Jean-Pierre (March 1, 2019). ["NTFS-3G: Junction Points, Symbolic Links and Reparse Points"](https://web.archive.org/web/20220828054508/https://jp-andre.pagesperso-orange.fr/junctions.html). *jp-andre.pagesperso-orange.fr*. Archived from [the original](https://jp-andre.pagesperso-orange.fr/junctions.html) on Aug 28, 2022.
98. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-101) ["Chapter 18 – Choosing a File System"](<https://learn.microsoft.com/en-us/previous-versions//cc750355(v=technet.10)>). *MS Windows NT Workstation 4.0 Resource Guide*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 20 February 2014. Retrieved 25 January 2025.
99. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-102) ["Naming Files, Paths, and Namespaces"](https://learn.microsoft.com/en-us/windows/win32/fileio/naming-a-file#naming-conventions). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 28 August 2024. Naming Conventions. Retrieved 25 January 2025.
100. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-103) ["NTFS. Partition Boot Sector"](https://web.archive.org/web/20160719125827/http://www.ntfs.com/ntfs-partition-boot-sector.htm). *Ntfs.com*. Archived from [the original](http://www.ntfs.com/ntfs-partition-boot-sector.htm) on 19 July 2016. Retrieved 22 September 2018.
101. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-104) ["Boot Sector"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-2000-server/cc976796(v=technet.10)>). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. September 11, 2008. Table 1.13 BPB and Extended BPB Fields on NTFS Volumes. Retrieved 22 September 2018.
102. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-105) ["Master File Table (Local File Systems)"](https://learn.microsoft.com/en-us/windows/win32/fileio/master-file-table). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). August 28, 2024.
103. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-106) ["Forensics: What is the MFT Mirror?"](https://whereismydata.wordpress.com/2009/06/05/forensics-what-is-the-mft-mirror/). *Where is Your Data?*. 2009-06-05. Retrieved 2021-07-30.
104. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-107) ["NTFS Master File Table (MFT)"](http://ntfs.com/ntfs-mft.htm). *Ntfs.com*. Retrieved 22 September 2018.
105. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-108) Schwarz, Thomas. ["COEN 252 Computer Forensics NTFS"](https://web.archive.org/web/20210227190756/http://www.cse.scu.edu/~tschwarz/coen252_07Fall/Lectures/NTFS.html). Faculty of Organization and Informatics University of Zagreb. Archived from [the original](http://www.cse.scu.edu/~tschwarz/coen252_07Fall/Lectures/NTFS.html) on 2021-02-27. Retrieved May 30, 2019.
106. [1](http://en.wikipedia.org/wiki/NTFS#cite_ref-support.microsoft.com_110-0) [2](http://en.wikipedia.org/wiki/NTFS#cite_ref-support.microsoft.com_110-1) ["OEM Support Tools Phase 3 Service Release 2 Availability"](https://web.archive.org/web/20150223112102/http://support.microsoft.com/kb/253066/en-us). Microsoft Corporation. 2007-02-21. Archived from [the original](http://support.microsoft.com/kb/253066/) on 2015-02-23. Retrieved 2010-06-16. Windows NT File System (NTFS) File Sector Information Utility ... A tool used to dump information about an NTFS volume
107. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-111) ["The Four Stages of NTFS File Growth"](https://web.archive.org/web/20180923052803/https://blogs.technet.microsoft.com/askcore/2009/10/16/the-four-stages-of-ntfs-file-growth/). Archived from [the original](http://blogs.technet.com/b/askcore/archive/2009/10/16/the-four-stages-of-ntfs-file-growth.aspx) on 23 September 2018. Retrieved 22 September 2018.
108. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-112) ["A heavily fragmented file in an NTFS volume may not grow beyond a certain size"](https://support.microsoft.com/en-us/topic/a-heavily-fragmented-file-in-an-ntfs-volume-may-not-grow-beyond-a-certain-size-da1c0dfd-a5a1-90b4-4bf7-b65b13ef9d35). [Archived](https://web.archive.org/web/20210506185845/https://support.microsoft.com/en-us/topic/a-heavily-fragmented-file-in-an-ntfs-volume-may-not-grow-beyond-a-certain-size-da1c0dfd-a5a1-90b4-4bf7-b65b13ef9d35) from the original on 2021-05-06. Retrieved 2021-05-19.
109. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-113) ["How Oplocks function in the Windows Environment: Overview"](https://web.archive.org/web/20100823125612/http://msdn.microsoft.com/en-us/library/cc308442.aspx). Archived from [the original](http://msdn.microsoft.com/en-us/library/cc308442.aspx) on 2010-08-23. Retrieved 2018-12-19.
110. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-114) ["What's New in NTFS"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2008-R2-and-2008/ff383236(v=ws.10)>). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. 2 July 2012. Retrieved 25 January 2025.
111. [↑](http://en.wikipedia.org/wiki/NTFS#cite_ref-115) Gilligan, Jonathan (28 May 2001). ["Beating the Daylight Saving Time bug and getting correct file modification times"](https://www.codeproject.com/Articles/1144/Beating-the-Daylight-Savings-Time-Bug-and-Getting). *The Code Project*.

## Further reading

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=42)\]

- Bolosky, William J.; Corbin, Scott; Goebel, David; Douceur, John R. (January 2000). ["Single Instance Storage in Windows 2000"](https://www.microsoft.com/en-us/research/publication/single-instance-storage-in-windows-2000/). *Proceedings of 4th USENIX Windows Systems Symposium*.
- Custer, Helen (1994). [*Inside the Windows NT File System*](https://archive.org/details/insidewindowsntf00cust). [Microsoft Press](https://en.wikipedia.org/wiki/Microsoft_Press). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-55615-660-1](https://en.wikipedia.org/wiki/Special:BookSources/978-1-55615-660-1).
- Nagar, Rajeev (1997). [*Windows NT File System Internals: A Developer's Guide*](https://archive.org/details/windowsntfilesys00naga). [O'Reilly](https://en.wikipedia.org/wiki/O'Reilly_Media). [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-56592-249-5](https://en.wikipedia.org/wiki/Special:BookSources/978-1-56592-249-5).
- ["NTFS Technical Reference"](<https://learn.microsoft.com/en-us/previous-versions/windows/it-pro/windows-server-2003/cc758691(v=ws.10)>). *[Microsoft Learn](https://en.wikipedia.org/wiki/Microsoft_Learn)*. [Microsoft](https://en.wikipedia.org/wiki/Microsoft). 8 October 2009.

## External links

\[
[edit](http://en.wikipedia.org/w/index.php?title=NTFS&action=edit&section=43)\]
