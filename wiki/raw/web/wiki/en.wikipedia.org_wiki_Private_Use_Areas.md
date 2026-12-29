---
source_url: https://en.wikipedia.org/wiki/Private_Use_Areas
ingested: 2026-12-28
kind: web-capture
title: "Private Use Areas"
sha256: fe4d555e5ceb4c87010602dfc02d074ccf28bf66a520611e962a57202eb749a3
---
# Private Use Areas

In [Unicode](https://en.wikipedia.org/wiki/Unicode), the **Private Use Areas** (**PUA**) are three [blocks](https://en.wikipedia.org/wiki/Unicode_blocks) that are not assigned characters by the standard.<sup>[\[1\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-1)</sup> The three blocks are **Private Use Area**, in the [Basic Multilingual Plane](<https://en.wikipedia.org/wiki/Plane_(Unicode)#Basic_Multilingual_Plane>) (U+E000–U+F8FF), **Supplementary Private Use Area-A** and **Supplementary Private Use Area-B**, the latter two being in and covering nearly all of [planes 15 and 16](<https://en.wikipedia.org/wiki/Plane_(Unicode)#Private_Use_Area_Planes>) (U+F0000–U+FFFFD, U+100000–U+10FFFD), respectively. They are intentionally left undefined so that third parties may assign their own characters without conflicting with Unicode Standard assignments. Under the Unicode Stability Policy, the Private Use Areas will remain allocated for that purpose in all future Unicode versions.[\[2\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-stability-2)

Assignments to private-use code points need not be "private" in the sense of strictly internal to an organisation; a number of assignment schemes have been published by several organisations. Such publication may include a font that supports the definition (showing the glyphs), and software making use of the private-use characters (e.g., a graphics character for a "print document" function). By definition, multiple private parties may assign different characters to the same code point, with the consequence that a user may see one private character from an installed font where a different one was intended.

## Definition

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=1)\]

Under the Unicode definition, code points in the Private Use Areas are not noncharacters, reserved, or unassigned. Their [category](https://en.wikipedia.org/wiki/Unicode_character_property#General_Category) is "`Other, private use (Co)`", and no character names are specified. No representative glyphs are provided, and character semantics are left to private agreement.

> Private-use characters are assigned Unicode code points whose interpretation is not specified by this standard and whose use may be determined by private agreement among cooperating users. These characters are designated for private use and do not have defined, interpretable semantics except by private agreement.
> ... No charts are provided for private-use characters, as any such characters are, by their very nature, defined only outside the context of this standard.[\[3\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-chapter_16.5-3)

## Blocks

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=2)\]

There are three PUA blocks in Unicode.[\[3\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-chapter_16.5-3)[\[4\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-UData-4)[\[5\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-UEnumerated-5)

In the Basic Multilingual Plane (plane 0), the block titled Private Use Area (PUA) has 6400 code points.

Planes 15 and 16 are almost<sup>[\[note 1\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-6)</sup> entirely assigned to two further Private Use Areas: Supplementary Private Use Area-A (SPUA-A) and Supplementary Private Use Area-B (SPUA-B). In [UTF-16](https://en.wikipedia.org/wiki/UTF-16) a subset of the high surrogates (U+DB80..U+DBFF) is used for these and only these planes, and are called [High Private Use Surrogates](https://en.wikipedia.org/wiki/High_Private_Use_Surrogates).

| Private Use Area |  | 
|---|---|
| Range | U+E000..U+F8FF (6,400 code points) | 
| Plane | [BMP](<https://en.wikipedia.org/wiki/Plane_(Unicode)#Basic_Multilingual_Plane>) | 
| Scripts | [Unknown](<https://en.wikipedia.org/wiki/Script_(Unicode)#Special_script_property_values>) | 
| Assigned | 6,400 code points | 
| Unused | 0 reserved code points | 
| [Unicode Version History](https://en.wikipedia.org/wiki/Unicode#Versions) |  | 
| [1.0.0](https://en.wikipedia.org/wiki/Unicode#1.0.0) (1991) | 5,632 (+5,632) | 
| [1.0.1](https://en.wikipedia.org/wiki/Unicode#1.0.1) (1992) | 6,400 (+768) | 
| Chart |  | 
| [Code chart](https://unicode.org/charts/PDF/UE000.pdf) |  | 

| Supplementary Private Use Area-A |  | 
|---|---|
| Range | U+F0000..U+FFFFF (65,536 code points) | 
| Plane | [SPUA-A](<https://en.wikipedia.org/wiki/Plane_(Unicode)#Private_Use_Area_Planes>) | 
| Scripts | [Unknown](<https://en.wikipedia.org/wiki/Script_(Unicode)#Special_script_property_values>) | 
| Assigned | 65,534 code points | 
| Unused | 0 reserved code points 2 non-characters | 
| [Unicode Version History](https://en.wikipedia.org/wiki/Unicode#Versions) |  | 
| [2.0](https://en.wikipedia.org/wiki/Unicode#2.0) (1996) | 65,534 (+65,534) | 
| Chart |  | 
| [Code chart](https://unicode.org/charts/PDF/UF0000.pdf) |  | 

| Supplementary Private Use Area-B |  | 
|---|---|
| Range | U+100000..U+10FFFF (65,536 code points) | 
| Plane | [SPUA-B](<https://en.wikipedia.org/wiki/Plane_(Unicode)#Private_Use_Area_Planes>) | 
| Scripts | [Unknown](<https://en.wikipedia.org/wiki/Script_(Unicode)#Special_script_property_values>) | 
| Assigned | 65,534 code points | 
| Unused | 0 reserved code points 2 non-characters | 
| [Unicode Version History](https://en.wikipedia.org/wiki/Unicode#Versions) |  | 
| [2.0](https://en.wikipedia.org/wiki/Unicode#2.0) (1996) | 65,534 (+65,534) | 
| Chart |  | 
| [Code chart](https://unicode.org/charts/PDF/U100000.pdf) |  | 


### History

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=3)\]

In Unicode 1.0.0, the Private Use Area extended from U+E800 to U+FDFF<sup>[\[6\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-7)</sup> (i.e. did not include U+E000..E7FF, but additionally included the U+F900..FDFF range now occupied by [CJK Compatibility Ideographs](https://en.wikipedia.org/wiki/CJK_Compatibility_Ideographs), [Alphabetic Presentation Forms](https://en.wikipedia.org/wiki/Alphabetic_Presentation_Forms) and [Arabic Presentation Forms-A](https://en.wikipedia.org/wiki/Arabic_Presentation_Forms-A)). This was changed to U+E000..F8FF in Unicode 1.0.1,<sup>[\[7\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-unicode-1.0.1-8)</sup> and remained so in Unicode 1.1.<sup>[\[8\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-1.1pua-9)</sup> The range U+D800..DFFF, used for [UTF-16](https://en.wikipedia.org/wiki/UTF-16) surrogates since Unicode 2.0, was unassigned and not part of the Private Use Area in any Unicode 1.x version.

Planes E0 (224) through FF (255), and groups 60 (96) though 7F (127) of the [Universal Coded Character Set](https://en.wikipedia.org/wiki/Universal_Coded_Character_Set) (i.e. U+E00000 through U+FFFFFF and U+60000000 through U+7FFFFFFF) were also designated as private use. These ranges were removed when UCS was restricted to the seventeen planes reachable in UTF-16.[\[9\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-10)

## Usage

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=4)\]

### Standardization initiative uses

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=5)\]

Many people and institutions have created character collections for the PUA. Some of these private use agreements are published, so other PUA implementers can aim for unused or less-used code points to prevent overlaps. Several characters and scripts previously encoded in private use agreements have actually been fully encoded in Unicode, necessitating mappings from the PUA to other Unicode code points.

One of the more well-known and broadly implemented PUA agreements is maintained by the [ConScript Unicode Registry](https://en.wikipedia.org/wiki/ConScript_Unicode_Registry) (CSUR). The CSUR, which is not officially endorsed or associated with the Unicode Consortium, provides a mapping for constructed scripts, such as [Klingon pIqaD](https://en.wikipedia.org/wiki/Klingon_pIqaD) and Ferengi script (*[Star Trek](https://en.wikipedia.org/wiki/Star_Trek)*), [Tengwar](https://en.wikipedia.org/wiki/Tengwar) and [Cirth](https://en.wikipedia.org/wiki/Cirth) (J.R.R. Tolkien's cursive and runic scripts), Alexander Melville Bell's [Visible Speech](https://en.wikipedia.org/wiki/Visible_Speech), and Dr. Seuss's alphabet from *[On Beyond Zebra](https://en.wikipedia.org/wiki/On_Beyond_Zebra)*. The CSUR previously encoded the undeciphered [Phaistos](https://en.wikipedia.org/wiki/Phaistos_Disc) characters, as well as the [Shavian](https://en.wikipedia.org/wiki/Shavian_alphabet) and [Deseret](https://en.wikipedia.org/wiki/Deseret_alphabet) alphabets, which have all been accepted for official encoding in Unicode.

Another common PUA agreement is maintained by the [Medieval Unicode Font Initiative](https://en.wikipedia.org/wiki/Medieval_Unicode_Font_Initiative) (MUFI). This project is attempting to support all of the scribal abbreviations, ligatures, [precomposed characters](https://en.wikipedia.org/wiki/Precomposed_character), symbols, and alternate [letterforms](https://en.wikipedia.org/wiki/Letterforms) found in medieval texts written in the Latin alphabet. The express purpose of MUFI is to experimentally determine which characters are necessary to represent these texts, and to have those characters officially encoded in Unicode. As of Unicode version 5.1, 152 MUFI characters have been incorporated into the official Unicode encoding.<sup>\[*[needs update](https://en.wikipedia.org/wiki/Wikipedia:Manual_of_Style/Dates_and_numbers#Chronological_items)*\]</sup>

Some agreed-upon PUA character collections exist in part or whole because the Unicode Consortium is in no hurry to encode them. Some, such as unrepresented languages, are likely to end up encoded in the future. Some unusual cases such as fictional languages are outside the usual scope of Unicode but not explicitly ruled out by the principles of Unicode, and may show up eventually (such as the Star Trek and Tolkien writing systems). In other cases, the proposed encoding violates one or more Unicode principles and hence is unlikely to ever be officially recognized by Unicode—mostly where users want to directly encode alternate forms, ligatures, or base-character-plus-diacritic combinations (such as the TUNE scheme).

| Publishing organization | Topic | PUA area used | Font | 
|---|---|---|---|
| [CSUR](https://en.wikipedia.org/wiki/ConScript_Unicode_Registry) | Artificial and some ancient/medieval scripts | PUA (BMP) and Plane 15 | [Code2000](https://en.wikipedia.org/wiki/Code2000) | 
| [MUFI](https://en.wikipedia.org/wiki/Medieval_Unicode_Font_Initiative) | Medieval scripts | PUA (BMP) | several | 
| [SIL](https://en.wikipedia.org/wiki/SIL_International) | Phonetics and languages | PUA (BMP) | [Charis SIL](https://en.wikipedia.org/wiki/Charis_SIL) | 
| [TITUS](<https://en.wikipedia.org/wiki/TITUS_(project)>) | Ancient and medieval scripts | PUA (BMP) | [TITUS Cyberbit Basic](https://en.wikipedia.org/wiki/TITUS_Cyberbit_Basic) | 

- [Emoji](https://en.wikipedia.org/wiki/Emoji) were originally defined in unused spaces in [Shift JIS](https://en.wikipedia.org/wiki/Shift_JIS) mobile encodings, with different carriers supporting different emoji characters. Before [emoji](https://en.wikipedia.org/wiki/Emoji) were added to the Unicode Standard in Unicode 6.0, Google and major Japanese phone carriers each defined their own Private Use Area mappings for emoji. The Japanese carriers defined their encoding schemes in the Basic Multilingual Plane's Private Use Area, whereas Google defined theirs in Supplementary Private Use Area-A.<sup>[\[10\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-11)</sup>
- GB/T 20542-2006 ("Tibetan Coded Character Set Extension A") and GB/T 22238-2008 ("Tibetan Coded Character Set Extension B") are [Chinese national standards](https://en.wikipedia.org/wiki/GB_2312) that use the PUA to encode precomposed Tibetan [ligatures](https://en.wikipedia.org/wiki/Typographic_ligature).
- [GBK](<https://en.wikipedia.org/wiki/GBK_(character_encoding)>) and earlier versions of [GB 18030](https://en.wikipedia.org/wiki/GB_18030#PUA) used the PUA to provisionally encode characters not found in Unicode standards at the time of publication. In the 2022 version of the standard (GB 18030-2022), characters are instead mapped to their standard Unicode codepoints.<sup>[\[11\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-12)</sup>
- The [Institute of the Estonian Language](https://en.wikipedia.org/wiki/Institute_of_the_Estonian_Language) uses the PUA to encode Latin and Cyrillic precomposed characters<sup>[\[12\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-13)</sup> that have no Unicode encoding.
- The [Free Tengwar Font Project](https://freetengwar.sourceforge.net/) uses a different mapping from the [ConScript Unicode Registry](https://en.wikipedia.org/wiki/ConScript_Unicode_Registry) that largely follows Michael Everson's 2001-03-07 Tengwar discussion paper, but diverges in some details.
- The [MARC 21 standard](https://en.wikipedia.org/wiki/MARC21) uses the PUA to encode East Asian characters present in MARC-8<sup>[\[13\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-14)</sup> that have no Unicode encoding.
- The [SIL](https://en.wikipedia.org/wiki/SIL_International) Corporate PUA uses the PUA to encode characters used in minority languages that have not yet been accepted into Unicode.
- The [STIX Fonts project](https://en.wikipedia.org/wiki/STIX_Fonts_project) uses the PUA to provide a comprehensive font set of mathematical symbols and alphabets, many of which are also available in the SMP now, e.g. in the [Mathematical Alphanumeric Symbols](https://en.wikipedia.org/wiki/Mathematical_Alphanumeric_Symbols) block.
- The [SMuFL](https://en.wikipedia.org/wiki/SMuFL) uses the PUA to encode new music notation symbols, extending the [Musical Symbols](<https://en.wikipedia.org/wiki/Musical_Symbols_(Unicode_block)>) Unicode block.
- The Tamil Unicode New Encoding (TUNE)<sup>[\[14\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-15)</sup> is a proposed scheme for encoding [Tamil](https://en.wikipedia.org/wiki/Tamil_script) that overcomes perceived deficiencies in the current Unicode encoding.

### Vendor use

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=6)\]

Informally, the range U+F000 through U+F8FF is known as the Corporate Use Area. This originates from early versions of Unicode, which defined an "End User Zone" extending from U+E000 upward and a "Corporate Use Zone" extending from U+F8FF downward, with the boundary between the two left undefined.[\[8\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-1.1pua-9)

- The [Adobe Glyph List](https://en.wikipedia.org/wiki/Adobe_Glyph_List) used to use the PUA for some of its glyphs.<sup>[\[15\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-16)</sup>
- [Apple](https://en.wikipedia.org/wiki/Apple_Inc.) lists a range of 1,280 characters in its developer documentation<sup>[\[16\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-17)</sup> from U+F400–U+F8FF within the PUA for Apple's use. Of those, only 311 are used, in the range U+F700–U+F8FF ([NeXT](https://en.wikipedia.org/wiki/NeXT) ([NeXTSTEP](https://en.wikipedia.org/wiki/NeXTSTEP) and [OPENSTEP](https://en.wikipedia.org/wiki/OPENSTEP)) and [Apple](https://en.wikipedia.org/wiki/Apple_Inc.) ([macOS](https://en.wikipedia.org/wiki/MacOS) [AppKit](https://en.wikipedia.org/wiki/AppKit))).<sup>[\[17\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-PUA_CORPCHAR-18)</sup>
  -  One of these is U+F8FF, the [Apple logo](https://en.wikipedia.org/wiki/Fonts_on_Macintosh#Apple_logo), generally supported by Apple's 8-bit sets.
- [WGL4](https://en.wikipedia.org/wiki/WGL4) uses the PUA (U+F001 and U+F002) to encode duplicates of the ligatures ﬁ (U+FB01) ﬂ (U+FB02).<sup>[\[18\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-19)</sup>
- [Microsoft](https://en.wikipedia.org/wiki/Microsoft)'s defunct Services For Macintosh feature used U+F001 through U+F029 as replacements for special characters allowed in [HFS](<https://en.wikipedia.org/wiki/Hierarchical_File_System_(Apple)>) but forbidden in [NTFS](https://en.wikipedia.org/wiki/NTFS), and U+F02A for the Apple logo.<sup>[\[19\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-20)</sup><sup>[\[20\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-21)</sup>
- In old versions of its [RichEdit](https://en.wikipedia.org/wiki/RichEdit) component, Microsoft mapped U+F020–U+F0FF within the PUA to symbol fonts. For any character in this range, RichEdit would show a character from a symbol font instead of the end-user-defined character (EUDC).<sup>[\[21\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-22)</sup><sup>[\[22\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-23)</sup>
- [AutoCAD](https://en.wikipedia.org/wiki/AutoCAD)<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup> uses U+F8FC–U+F8FE for ⌀ (diameter sign), ± ([plus–minus sign](https://en.wikipedia.org/wiki/Plus–minus_sign)) and ° (degree sign) respectively.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- Some fonts<sup>\[*[which?](https://en.wikipedia.org/wiki/Wikipedia:Avoid_weasel_words)*\]</sup> place the Windows logo at `U+F000`.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- The code point `U+F000` is a numeral succession starting at 13 or 18 in some video games like *[Agar.io](https://en.wikipedia.org/wiki/Agar.io)*.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- On [Ubuntu](https://en.wikipedia.org/wiki/Ubuntu), `U+E0FF` is displayed as the "Circle Of Friends" logo<sup>[\[23\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-24)</sup> and `U+F200` is "ubuntu" in the [Ubuntu typeface](<https://en.wikipedia.org/wiki/Ubuntu_(typeface)>) with a superscripted "Circle Of Friends" (this itself is `U+F0FF`).<sup>[\[24\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-25)</sup>
- The [3270](https://github.com/rbanffy/3270font) font includes the [Debian](https://en.wikipedia.org/wiki/Debian) logo at `U+F100`.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- In the [Linux Libertine](https://en.wikipedia.org/wiki/Linux_Libertine) font, `U+E000` displays [Tux](<https://en.wikipedia.org/wiki/Tux_(mascot)>), the mascot of [Linux](https://en.wikipedia.org/wiki/Linux).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- The [Font Awesome](https://en.wikipedia.org/wiki/Font_Awesome) icon font uses the PUA to display various glyphs.<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- Powerline, a status line plugin for [Vim](<https://en.wikipedia.org/wiki/Vim_(text_editor)>), uses U+E0A0–U+E0A2 and U+E0B0–U+E0B3 for extra [box-drawing characters](https://en.wikipedia.org/wiki/Box-drawing_character).<sup>[\[25\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-26)</sup><sup>[\[26\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-27)</sup>
- In the [Fira Sans](https://en.wikipedia.org/wiki/Fira_Sans) typeface used in [Firefox OS](https://en.wikipedia.org/wiki/Firefox_OS), `U+E003` is displayed as the [Mozilla](https://en.wikipedia.org/wiki/Mozilla) logo (the dinosaur head).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- [Lotus Multi-Byte Character Set](https://en.wikipedia.org/wiki/Lotus_Multi-Byte_Character_Set) (LMBCS), the encoding and character set internally used by [Lotus](https://en.wikipedia.org/wiki/Lotus_Development)/[IBM](https://en.wikipedia.org/wiki/IBM) [Lotus 1-2-3](https://en.wikipedia.org/wiki/Lotus_1-2-3), [Symphony](<https://en.wikipedia.org/wiki/Lotus_Symphony_(DOS)>), [SmartSuite](https://en.wikipedia.org/wiki/Lotus_SmartSuite), [Notes](https://en.wikipedia.org/wiki/Lotus_Notes), [Domino](https://en.wikipedia.org/wiki/Lotus_Domino) as well as a number of third-party products such as [Microsoft Works](https://en.wikipedia.org/wiki/Microsoft_Works), uses some characters (`U+F862`-`U+F89F` and `U+F8FB`-`U+F8FE`) in the Private Use Area for symbols not defined in Unicode. Of these, `U+F8FB` is known to be reserved for a [crown currency](<https://en.wikipedia.org/wiki/Crown_(currency)>) symbol ("Kr"), and `U+F8FC` and `U+F8FD` were later mapped to `U+FB02` ([ﬂ](<https://en.wikipedia.org/wiki/Fi_(ligature)>)) and `U+FB01` ([ﬁ](<https://en.wikipedia.org/wiki/Fi_(ligature)>)) respectively. Additionally, when UTF-16 codes are embedded in LMBCS, the UTF-16 codes corresponding to `U+F601` through `U+F6FF` are substituted for UTF-16 codes which would contain [null bytes](https://en.wikipedia.org/wiki/Null_byte), since LMBCS is designed to not contain embedded null bytes.<sup>[\[27\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-LMB-EXCP-28)</sup><sup>[\[28\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-Lotus_1989_RM31-29)</sup>
- IBM reserved several [code page IDs](https://en.wikipedia.org/wiki/Code_page_ID) for PUA code pages: code page 1446 for the generic plane 15, code page 1447 for the generic plane 16, code page 1448 for the generic BMP PUA, [code page 1445](https://en.wikipedia.org/wiki/Code_page_1445?action=edit&redlink=1) (IBM AFP PUA No. 1) for plane 15 with IBM allocations in U+FFF00–U+FFFFD,<sup>[\[29\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-30)</sup><sup>[\[30\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-31)</sup> and [code page 1449](https://en.wikipedia.org/wiki/Code_page_1449?action=edit&redlink=1) (IBM default PUA) for the BMP PUA with IBM allocations in U+F83D–U+F8FF.<sup>[\[31\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-ibmpua-32)</sup><sup>[\[32\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-33)</sup>
- The file system<sup>\[*[clarification needed](https://en.wikipedia.org/wiki/Wikipedia:Please_clarify)*\]</sup> found in Windows uses the `U+F000` to `U+F0FF` block to escape [special characters](https://en.wikipedia.org/wiki/Special_characters).<sup>\[*[citation needed](https://en.wikipedia.org/wiki/Wikipedia:Citation_needed)* \]</sup>
- [NetApp](https://en.wikipedia.org/wiki/NetApp) translates characters in filenames that are allowed on Unix but invalid for [SMB](https://en.wikipedia.org/wiki/Server_Message_Block) clients to PUA characters.<sup>[\[33\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-34)</sup>
- [Twitter](https://en.wikipedia.org/wiki/Twitter)'s Chirp font provides some additional icons, like `U+E000` which corresponds to a left down arrow, `U+EA00` which corresponds to the Twitter bird, and `U+F8FF` which corresponds to an Apple logo, possibly for compatibility with Apple fonts.<sup>[\[34\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-35)</sup>

## Private-use characters in other character sets

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=7)\]

The concept of reserving specific code points for private use is based on similar earlier usage in other character sets. In particular, many otherwise obsolete characters in East Asian scripts continue to be used in specific names or other situations, and so some character sets for those scripts made allowance for private-use characters (such as the user-defined planes of [CNS 11643](https://en.wikipedia.org/wiki/CNS_11643), or *[gaiji](https://en.wikipedia.org/wiki/Kanji#Gaiji)* in certain Japanese encodings). The Unicode standard references these uses under the name "End User Character Definition" (EUCD).[\[3\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-chapter_16.5-3)

Additionally, the [C1 control block](https://en.wikipedia.org/wiki/C0_and_C1_control_codes#C1) contains two codes intended for private use "control functions" by [ECMA-48](https://en.wikipedia.org/wiki/ECMA-48): 0x91 private use one (PU1) and 0x92 private use two (PU2).[\[35\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-36)<sup>[\[36\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-37)</sup> Unicode includes these at U+0091 \<control-0091>  and U+0092 \<control-0092>  but defines them as control characters (category `Cc`), not private-use characters (category `Co`).[\[4\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-UData-4)[\[37\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-38)

Encodings that do not have private use areas but have more or less unused areas, such as [ISO/IEC 8859](https://en.wikipedia.org/wiki/ISO/IEC_8859) and [Shift JIS](https://en.wikipedia.org/wiki/Shift_JIS), have seen uncontrolled variants of these encodings evolve.<sup>[\[38\]](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_note-39)</sup> For Unicode, software companies can use the Private Use Areas for their desired additions.

## Notes

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=8)\]

1. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-6) The last two characters of every plane are defined to be [noncharacters](https://en.wikipedia.org/wiki/Universal_Character_Set_characters#Noncharacters). The remaining 65,534 characters of each of planes 15 and 16 are assigned as private-use characters.

## References

\[
[edit](https://en.wikipedia.org/w/index.php?title=Private_Use_Areas&action=edit&section=9)\]

1. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-1) ["Glossary of Unicode Terms: "Private Use Area (PUA)""](https://unicode.org/glossary/#private_use_area). *Unicode Consortium*.
2. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-stability_2-0) ["Unicode Character Encoding Stability Policy"](https://unicode.org/policies/stability_policy.html). Unicode Consortium. 2021-11-10. Retrieved 2022-03-03.
3. [1](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-chapter_16.5_3-0) [2](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-chapter_16.5_3-1) [3](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-chapter_16.5_3-2) ["Chapter 23 Special Areas and Format Characters"](https://www.unicode.org/versions/Unicode14.0.0/ch23.pdf) (PDF). *The Unicode Standard Version 14.0 - Core Specification*. Unicode Consortium. September 2021. Private Use characters. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-936213-29-0](https://en.wikipedia.org/wiki/Special:BookSources/978-1-936213-29-0).
4. [1](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-UData_4-0) [2](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-UData_4-1) ["Unicode Character Database"](https://www.unicode.org/ucd/). *The Unicode Standard*. Unicode Consortium. Retrieved 2023-07-26.
5. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-UEnumerated_5-0) ["Enumerated Versions of The Unicode Standard"](https://www.unicode.org/versions/enumeratedversions.html). *The Unicode Standard*. Retrieved 2023-07-26.
6. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-7) ["3.5: Private Use Area"](https://www.unicode.org/versions/Unicode1.0.0/ch03_5.pdf) (PDF). *The Unicode Standard, Version 1.0, Volume 1*. [Unicode Consortium](https://en.wikipedia.org/wiki/Unicode_Consortium). 1991. pp. 118–119. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [0-201-56788-1](https://en.wikipedia.org/wiki/Special:BookSources/0-201-56788-1). [Archived](https://web.archive.org/web/20211021205258/https://www.unicode.org/versions/Unicode1.0.0/ch03_5.pdf) (PDF) from the original on 2021-10-21. Retrieved 2021-10-11.
7. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-unicode-1.0.1_8-0) [*Unicode 1.0.1*](https://www.unicode.org/versions/Unicode1.0.0/Notice.pdf) (PDF). The Unicode Standard. Unicode Consortium. 1992-11-03. [Archived](https://web.archive.org/web/20160702004420/http://www.unicode.org/versions/Unicode1.0.0/Notice.pdf) (PDF) from the original on 2016-07-02. Retrieved 2016-07-09.
8. [1](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-1.1pua_9-0) [2](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-1.1pua_9-1) ["2.0: Changes in Unicode 1.0"](https://www.unicode.org/versions/Unicode1.1.0/ch02.pdf) (PDF). *The Unicode Standard, Version 1.1*. [Unicode Consortium](https://en.wikipedia.org/wiki/Unicode_Consortium). pp. 3–4. UTR #4. [Archived](https://web.archive.org/web/20211120194908/https://www.unicode.org/versions/Unicode1.1.0/ch02.pdf) (PDF) from the original on 2021-11-20. Retrieved 2021-10-11.
9. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-10) Whistler, Ken (2000). ["Necessary changes for ISO/IEC 10646 regarding the PUA"](https://www.unicode.org/L2/L2000-UTC/u2000-015.txt). *Unicode*. [UTC](https://en.wikipedia.org/wiki/Unicode_Technical_Committee)/00-015. [Archived](https://web.archive.org/web/20210623065232/https://www.unicode.org/L2/L2000-UTC/u2000-015.txt) from the original on 2021-06-23. Retrieved 2021-01-30.
10. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-11) Scherer, Markus; Davis, Mark; Momoi, Kat; Tong, Darick; Kida, Yasuo; Edberg, Peter (27 April 2010). ["Emoji Symbols: Background Data"](https://www.unicode.org/L2/L2010/10132-emojidata.pdf) (PDF). Unicode Consortium. L2/10-132. Retrieved 24 April 2025.
11. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-12) Lunde, Ken (4 August 2022). ["The GB 18030-2022 Standard"](https://ken-lunde.medium.com/the-gb-18030-2022-standard-3d0ebaeb4132). *Medium*. Retrieved 7 August 2022.
12. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-13) ["Letter Database"](http://www.eki.ee/letter/chardata.cgi?ucode=e000-f8ff). Eki.ee. [Archived](https://web.archive.org/web/20180521182103/http://www.eki.ee/letter/chardata.cgi?ucode=e000-f8ff) from the original on 2018-05-21. Retrieved 2013-04-11.
13. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-14) ["Character Sets: East Asian Characters: Alternative Unicode Mappings for MARC 21 Characters Assigned to the Private Use Area (PUA): MARC 21 Specifications for Record Structure, Character Sets, and Exchange Media"](https://www.loc.gov/marc/specifications/specchar.pua.html). Library of Congress. 2004-09-02. [Archived](https://web.archive.org/web/20130819180025/http://www.loc.gov/marc/specifications/specchar.pua.html) from the original on 2013-08-19. Retrieved 2013-04-11.
14. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-15) ["tunerfc.tn.nic.in"](https://web.archive.org/web/20100729194712/http://www.tunerfc.tn.nic.in/). tunerfc.tn.nic.in. Archived from [the original](https://www.tunerfc.tn.nic.in) on 2010-07-29. Retrieved 2013-04-11.
15. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-16) ["Unicode Corporate Use Subarea as used by Adobe Systems"](https://web.archive.org/web/20021009225850/http://partners.adobe.com/asn/developer/type/corporateuse.txt). October 22, 1998. Archived from [the original](https://partners.adobe.com/asn/tech/type/corporateuse.txt) on October 9, 2002. Retrieved May 12, 2021.
16. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-17) ["NSOpenStepUnicodeReservedBase - Apple Developer Documentation"](https://developer.apple.com/documentation/foundation/nsopenstepunicodereservedbase). Apple Inc. [Archived](https://web.archive.org/web/20201106115702/https://developer.apple.com/documentation/foundation/nsopenstepunicodereservedbase) from the original on 2020-11-06. Retrieved 2020-10-16.
17. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-PUA_CORPCHAR_18-0) Apple Computer, Inc. (2005) \[1994\]. ["CORPCHAR.TXT - Registry (external version) of Apple use of Unicode corporate-zone characters"](https://www.unicode.org/Public/MAPPINGS/VENDORS/APPLE/CORPCHAR.TXT). c03. [Unicode Consortium](https://en.wikipedia.org/wiki/Unicode_Consortium). [Archived](https://web.archive.org/web/20201030195128/https://unicode.org/Public/MAPPINGS/VENDORS/APPLE/CORPCHAR.TXT) from the original on 2020-10-30. Retrieved 2020-10-16.
18. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-19) ["WGL4 Unicode Range U+2013 through U+FB02"](https://web.archive.org/web/20140717022830/http://www.microsoft.com/typography/otspec/wgl4e.htm). *[Microsoft](https://en.wikipedia.org/wiki/Microsoft)*. Archived from [the original](http://www.microsoft.com/typography/otspec/WGL4E.HTM) on 2014-07-17.
19. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-20) ["SFM Converts Macintosh HFS Filenames to NTFS Unicode"](https://web.archive.org/web/20160527200113/https://support.microsoft.com/en-us/kb/117258). *Microsoft Support*. February 24, 2014. Archived from [the original](https://support.microsoft.com/en-us/kb/117258) on May 27, 2016.
20. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-21) ["ntfs.util.c"](https://github.com/apple-oss-distributions/ntfs/blob/ntfs-91.50.2/util/ntfs.util.c). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*. 2008. Invalid NTFS filename characters are encodeded \[*[sic](https://en.wikipedia.org/wiki/Sic)*\] using the SFM (Services for Macintosh) private use Unicode characters.
21. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-22) ["The range of characters between U+F020 and U+F0FF in the Private Use Area of Unicode is mapped to symbol fonts in Richedit 4.1"](https://web.archive.org/web/20121022095705/http://support.microsoft.com/kb/897872). *Microsoft Knowledge Base*. Archived from [the original](http://support.microsoft.com/kb/897872) on 2012-10-22.
22. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-23) ["Handling of PUA Characters in Microsoft Software"](https://web.archive.org/web/20150511005915/http://scripts.sil.org/cms/scripts/page.php?site%5Fid=nrsi&item%5Fid=PUACharsInMSSotware). *SIL International*. 2003-04-25. Archived from [the original](http://scripts.sil.org/cms/SCRIPTs/page.php?site%5Fid=nrsi&item%5Fid=PUACharsInMSSotware) on 2015-05-11. Retrieved 2014-03-04.
23. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-24) ["Comment #8 : Bug #651606 (circle-of-friends) : Bugs : Ubuntu Font Family"](https://bugs.launchpad.net/ubuntu-font-family/+bug/651606/comments/8/+index). *Launchpad*. 5 October 2010. [Archived](https://web.archive.org/web/20201017022723/https://bugs.launchpad.net/ubuntu-font-family/+bug/651606/comments/8/+index) from the original on 2020-10-17. Retrieved 2020-10-17.
24. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-25) ["Comment #2 : Bug #853855 : Bugs : Ubuntu Font Family"](https://bugs.launchpad.net/ubuntu-font-family/+bug/853855/comments/2/+index). *Launchpad*. 26 September 2011. [Archived](https://web.archive.org/web/20201017213250/https://bugs.launchpad.net/ubuntu-font-family/+bug/853855/comments/2/+index) from the original on 2020-10-17. Retrieved 2020-10-17.
25. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-26) Li, Renzhi (2019-08-23). ["Proposal to add additional characters into the Graphics for Legacy Computing block of the UCS"](https://www.unicode.org/L2/L2019/19068r2-powerline-syms.pdf) (PDF). *Unicode*. Retrieved 2023-07-31.
26. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-27) ["Installation"](https://powerline.readthedocs.io/en/latest/installation.html#fonts-installation). *Powerline beta documentation*. Powerline. Fonts installation. Retrieved 21 April 2025. The used application (e.g. terminal emulator) must also either be configured to use patched fonts (in some cases even support it because custom glyphs live in private use area which some applications reserve for themselves) or support fontconfig for powerline to work properly with powerline-specific glyphs.
27. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-LMB-EXCP_28-0) ["lmb-excp.ucm"](https://github.com/unicode-org/icu/blob/master/icu4c/source/data/mappings/lmb-excp.ucm). *[GitHub](https://en.wikipedia.org/wiki/GitHub)*. Unicode, Inc. 2000-02-10. [Archived](https://web.archive.org/web/20220125034059/https://github.com/unicode-org/icu/blob/main/icu4c/source/data/mappings/lmb-excp.ucm) from the original on 2022-01-25. Retrieved 2020-04-23.
28. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-Lotus_1989_RM31_29-0) "Anhang 2. Der Lotus Multibyte Zeichensatz (LMBCS)" \[Appendix 2. The Lotus Multibyte Character Set (LMBCS)\]. *Lotus 1-2-3 Version 3.1 Referenzhandbuch* \[*Lotus 1-2-3 Version 3.1 Reference Manual*\] (in German) (1 ed.). Cambridge, Massachusetts, US: [Lotus Development Corporation](https://en.wikipedia.org/wiki/Lotus_Development_Corporation). 1989. pp. A2–1 – A2–13. 302168.
29. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-30) ["CPGID 01445 (chart)"](https://public.dhe.ibm.com/software/globalization/gcoc/attachments/CP01445.pdf) (PDF). *REGISTRY: Graphic Character Sets and Code Pages*. 2012 \[2011\]. C-H 3-3220-050. The area shown in the chart above represents only 254 bytes of row FF in plane 0F.
30. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-31) ["CPGID 01445: IBM AFP PUA No. 1"](https://public.dhe.ibm.com/software/globalization/gcoc/attachments/CP01445.txt). *REGISTRY: Graphic Character Sets and Code Pages*. 2012 \[2011\]. C-H 3-3220-050. The area shown in the chart above represents only 254 bytes of row FF in plane 0F.
31. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-ibmpua_32-0) ["CPGID 01449: IBM default PUA"](https://web.archive.org/web/20150916190822/http://www-01.ibm.com/software/globalization/cp/cp01449.html). *IBM Globalization: Code page identifiers*. [IBM](https://en.wikipedia.org/wiki/IBM). Archived from [the original](http://www-01.ibm.com/software/globalization/cp/cp01449.html) on 2015-09-16. IBM has designated 195 positions from U+F83D to U+F8FF for use as IBM Corporate-zone and intends to use them consistently within IBM whenever there is a need to maintain the round-trip integrity of IBM characters.
32. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-33) [IBM](https://en.wikipedia.org/wiki/IBM) (1997). *unicode.nam: Allow the Unicode characters to be specified using either the IBM or PostScript like names*. (Included with Borgendale, Ken, [*OS/2 Codepage and Keyboard Display Tools*](http://www.borgendale.com/tools/tools.htm))
33. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-34) ["Configure character mapping for SMB file name translation on volumes"](https://docs.netapp.com/us-en/ontap/smb-admin/configure-character-mappings-file-name-translation-task.html). 9 December 2021. Retrieved 2022-10-14.
34. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-35) ["Twitter Chirp Font"](https://c.r74n.com/twitter/chirp). *Copy Paste Dump*. Retrieved 2022-02-08.
35. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-36) ["Standard ECMA-48, Fifth Edition - June 1991"](https://www.ecma-international.org/wp-content/uploads/ECMA-48_5th_edition_june_1991.pdf) (PDF). §8.2.14 Miscellaneous control functions, §8.3.100, §8.3.101.
36. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-37) [ISO/TC97/SC2](https://en.wikipedia.org/wiki/ISO/IEC_JTC_1/SC_2#History) (1983-10-01). [*C1 Control Character Set of ISO 6429*](https://itscj.ipsj.or.jp/ir/077.pdf) (PDF). ITSCJ/[IPSJ](https://en.wikipedia.org/wiki/Information_Processing_Society_of_Japan). [ISO-IR](https://en.wikipedia.org/wiki/ISO-IR)-77.
37. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-38) ["Chapter 4 Character Properties"](https://www.unicode.org/versions/Unicode14.0.0/ch04.pdf) (PDF). *The Unicode Standard Version 14.0 - Core Specification*. Unicode Consortium. September 2021. Table 4-4. [ISBN](<https://en.wikipedia.org/wiki/ISBN_(identifier)>) [978-1-936213-29-0](https://en.wikipedia.org/wiki/Special:BookSources/978-1-936213-29-0).
38. [↑](https://en.wikipedia.org/wiki/Private_Use_Areas#cite_ref-39) ["Map (external version) from Mac OS Japanese encoding to Unicode 2.1 and later"](http://ftp.unicode.org/Public/MAPPINGS/VENDORS/APPLE/JAPANESE.TXT). Unicode Consortium. [Archived](https://web.archive.org/web/20210831135118/http://ftp.unicode.org/Public/MAPPINGS/VENDORS/APPLE/JAPANESE.TXT) from the original on 2021-08-31. Retrieved 2021-10-08.
