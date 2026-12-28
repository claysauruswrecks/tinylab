---
source_url: https://news.ycombinator.com/item?id=30262745
ingested: 2026-12-28
kind: web-capture
sha256: a48c4211e51bcb0d6e9ed260dc6dc7feb7e67cfdcfe62b9d37c3474c46afe8ca
---
<table id="hnmain" data-border="0" data-cellpadding="0" data-cellspacing="0" width="85%" data-bgcolor="#f6f6ef">
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr>
<td data-bgcolor="#ff6600"><table data-border="0" data-cellpadding="0" data-cellspacing="0" width="100%" style="padding:2px">
<tbody>
<tr>
<td style="width: 18px; padding-right: 4px"><a href="https://news.ycombinator.com"><img src="y18.svg" style="border:1px white solid; display:block" width="18" height="18" /></a></td>
<td style="line-height: 12pt; height: 10px"><span class="pagetop"><strong><a href="news">Hacker News</a></strong><a href="newest">new</a> | <a href="front">past</a> | <a href="newcomments">comments</a> | <a href="ask">ask</a> | <a href="show">show</a> | <a href="jobs">jobs</a> | <a href="submit" rel="nofollow">submit</a></span></td>
<td style="text-align: right; padding-right: 4px;"><span class="pagetop"><a href="login?goto=item%3Fid%3D30262745">login</a></span></td>
</tr>
</tbody>
</table></td>
</tr>
<tr style="height:10px">
<td></td>
</tr>
<tr id="bigbox">
<td><table class="fatitem" data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr id="30262745" class="athing">
<td class="ind"></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30262745&amp;how=up&amp;goto=item%3Fid%3D30262745#30262745" id="up_30262745"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=junon">junon</a> <span class="age" title="2022-02-08T18:54:08"><a href="item?id=30262745">on Feb 8, 2022</a></span> <span id="unv_30262745"></span><span class="navs"> | <a href="item?id=30260170">parent</a> | <a href="item?id=30259097#30262745" rel="nofollow">context</a> | <a href="fave?id=30262745">favorite</a><span class="onstory"> | on: <a href="item?id=30259097" title="How UTF-8 Works">How UTF-8 Works</a></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c88">
There are (a few) very good reasons not to use UTF-8. It's a great encoding but not suitable for all cases.
<p>For example, constant time subscripting, or improved length calculations, are made possible by encodings other than utf-8.</p>
<p>But when performance isn't critical, utf-8 should be the default. I don't see a reason for any other encoding.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table>
<br />
&#10;<table class="comment-tree" data-border="0">
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr id="30262864" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="0"><img src="s.gif" width="0" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30262864&amp;how=up&amp;goto=item%3Fid%3D30262745#30262864" id="up_30262864"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=ninkendo">ninkendo</a> <span class="age" title="2022-02-08T19:02:04"><a href="item?id=30262864">on Feb 8, 2022</a></span> <span id="unv_30262864"></span><span class="navs"> | <a href="#30262836" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30262864" class="togg clicky" data-n="10">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
Constant time subscripting is a myth. There's nothing(*) useful to be obtained by adding a fixed offset to the base of your string, in <em>any</em> unicode encoding, including UTF-32.
<p>If you're hoping that a fixed offset gives you a user-percieved character boundary, then you're not handling composed characters or zero-width-joiners or any number of other things that may cause a grapheme cluster to be composed of multiple UTF code points.</p>
<p>The "fixed" size of code points in encodings like UTF-32 are just that: code points. Whether a code point corresponds with anything useful, like the boundary of a visible character, will always require linear-time indexing of the string, in any encoding.</p>
<p>(*) Approximately nothing. If you're in a position where you've somehow already vetted that the text is of a subset of human languages where you're guaranteed to never have grapheme clusters that occupy more than a single code point, then you maybe have a use case for this, but I'd argue you really just have a bunch of bugs waiting to happen.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30269309" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="1"><img src="s.gif" width="40" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30269309&amp;how=up&amp;goto=item%3Fid%3D30262745#30269309" id="up_30269309"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=junon">junon</a> <span class="age" title="2022-02-09T05:40:53"><a href="item?id=30269309">on Feb 9, 2022</a></span> <span id="unv_30269309"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">parent</a> | <a href="#30263626" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30269309" class="togg clicky" data-n="2">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
Getting tired of people calling things "useless". Clearly I have a usecase for fixed width text encodings.
<p>Source code manipulation is frequently Unicode aware but doesn't care about combinations or things outside of a strict subset of Unicode to modify lexing control flow.</p>
<p>Being able to store (and later refer to) character offsets in the source code is a plus because they'll only ever occur in places where the strict subset is enforced.</p>
<p>This is especially true of languages with line-only comments, etc, where different writing systems being used won't affect the error message information.</p>
<p>Like I said, there are <em>a few</em> useful cases where having a fixed width encoding is beneficial. It's less helpful to the discussion to assert you know better for every case, ever.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30271514" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="2"><img src="s.gif" width="80" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30271514&amp;how=up&amp;goto=item%3Fid%3D30262745#30271514" id="up_30271514"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=account42">account42</a> <span class="age" title="2022-02-09T11:38:52"><a href="item?id=30271514">on Feb 9, 2022</a></span> <span id="unv_30271514"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30269309" class="clicky" aria-hidden="true">parent</a> | <a href="#30263626" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30271514" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
&gt; Being able to store (and later refer to) character offsets in the source code is a plus
<p>It doesn't add anything over storing byte offsets into an UTF-8 string.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30263626" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="1"><img src="s.gif" width="40" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30263626&amp;how=up&amp;goto=item%3Fid%3D30262745#30263626" id="up_30263626"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=irq-1">irq-1</a> <span class="age" title="2022-02-08T19:51:35"><a href="item?id=30263626">on Feb 8, 2022</a></span> <span id="unv_30263626"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">parent</a> | <a href="#30269309" class="clicky" aria-hidden="true">prev</a> | <a href="#30268667" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30263626" class="togg clicky" data-n="4">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
&gt; Constant time subscripting is a myth. There's nothing(*) useful to be obtained by adding a fixed offset to the base of your string, in any unicode encoding, including UTF-32.
<p>What about UTF-256? Maybe not today, maybe not tomorrow, but someday...</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30263710" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="2"><img src="s.gif" width="80" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30263710&amp;how=up&amp;goto=item%3Fid%3D30262745#30263710" id="up_30263710"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=ts4z">ts4z</a> <span class="age" title="2022-02-08T19:58:21"><a href="item?id=30263710">on Feb 8, 2022</a></span> <span id="unv_30263710"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30263626" class="clicky" aria-hidden="true">parent</a> | <a href="#30263802" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30263710" class="togg clicky" data-n="2">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
I know you're kidding, but I want to note that UTF-256 isn't enough. There's an Arabic ligature that decomposes into 20 codepoints. That was already in Unicode 20 years ago. You can probably do something even crazier with the family emoji. These make "single characters" that do not have precomposed forms.
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30264016" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="3"><img src="s.gif" width="120" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30264016&amp;how=up&amp;goto=item%3Fid%3D30262745#30264016" id="up_30264016"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=pjscott">pjscott</a> <span class="age" title="2022-02-08T20:18:55"><a href="item?id=30264016">on Feb 8, 2022</a></span> <span id="unv_30264016"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30263710" class="clicky" aria-hidden="true">parent</a> | <a href="#30263802" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30264016" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
Also, if you want O(1) indexing by grapheme cluster you can get that with less memory overhead by precomputing a lookup table of the location in the string where you can find every k-th grapheme cluster, for some constant k &gt;= 1. (This requires a single O(n) pass through the string to build the index, but you were always going to have do make at least one such pass through the string for other reasons.)
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30263802" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="2"><img src="s.gif" width="80" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30263802&amp;how=up&amp;goto=item%3Fid%3D30262745#30263802" id="up_30263802"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=wizzwizz4">wizzwizz4</a> <span class="age" title="2022-02-08T20:03:54"><a href="item?id=30263802">on Feb 8, 2022</a></span> <span id="unv_30263802"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30263626" class="clicky" aria-hidden="true">parent</a> | <a href="#30263710" class="clicky" aria-hidden="true">prev</a> | <a href="#30268667" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30263802" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
Some characters are longer than 32 codepoints.
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30268667" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="1"><img src="s.gif" width="40" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30268667&amp;how=up&amp;goto=item%3Fid%3D30262745#30268667" id="up_30268667"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=nirvdrum">nirvdrum</a> <span class="age" title="2022-02-09T04:04:30"><a href="item?id=30268667">on Feb 9, 2022</a></span> <span id="unv_30268667"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">parent</a> | <a href="#30263626" class="clicky" aria-hidden="true">prev</a> | <a href="#30262836" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30268667" class="togg clicky" data-n="3">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c88">
I see this mentioned periodically in discussions about UTF-8 and it just doesn't seem to match reality. Very often you can be certain you're not operating with multi-codepoint grapheme clusters. Whether through string literals, conversion from other types (e.g., numeric to string), restrictions on identifiers, specification for file formats, company-policy on language for source files, conversion from strings with an ASCII charset, etc., you very often can be certain about the contents of that string. And optimizing around that information is considerably faster than a naive linear scan for the string, constantly rediscovering properties about that string.
<p>E.g., Ruby runtimes scan the bytes in a string and then cache data about them in value called a code range. Knowing the code range, you can optimize many operations to not require additional linear scans of the string. Knowing a UTF-8 string consists only of ASCII characters can allow operations to be just as fast as if the string truly were ASCII-only (Ruby supports 100+ string encodings). And that fact is used throughout the core library to provide fast implementations of many operations (upcase, downcase, capitalize, gsub, substring, and so on). Moreover, a JIT can generate extremely tight code in those situations. Having to take a linear pass through the string to discover codepoint boundaries incurs a huge performance cost. While all strings could be treated uniformly and use Unicode tables for case mapping and such, the extra overhead is brutal. It has a measurable impact on string-heavy applications, such as template rendering and text processing.</p>
<p>In the most general case, yes, you know nothing about the string and can't make any assumptions. You can't even be sure the byte sequence is valid UTF-8. But, very often you do know properties of those strings. And you can manage boundaries where strings with known properties are joined with strings with unknown properties (e.g., variable interpolation in a template file).</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30268800" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="2"><img src="s.gif" width="80" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30268800&amp;how=up&amp;goto=item%3Fid%3D30262745#30268800" id="up_30268800"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=ninkendo">ninkendo</a> <span class="age" title="2022-02-09T04:25:19"><a href="item?id=30268800">on Feb 9, 2022</a></span> <span id="unv_30268800"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30268667" class="clicky" aria-hidden="true">parent</a> | <a href="#30262836" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30268800" class="togg clicky" data-n="2">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
&gt; Whether through string literals, conversion from other types (e.g., numeric to string), restrictions on identifiers, specification for file formats, company-policy on language for source files, conversion from strings with an ASCII charset, etc., you very often can be certain about the contents of that string.
<p>With the exception of conversion from numbers (which has its own optimizations that are likely equally applicable in UTF8 since Arabic numbers are just ASCII anyway), I’d say all of your examples sound like bugs waiting to happen.</p>
<p>Why shouldn’t string literals be allowed to contain complex emoji? Why should identifiers disallow them? Why should there be a company policy around putting complex emoji places?</p>
<p>Just saying “let’s just declare things such that strings aren’t allowed to have multi-code point grapheme clusters” sounds great until you accidentally let that assumption leak into a place where a user wants to use an emoji and can’t make it match their skin tone.</p>
<p>I’d also say that such restrictions are putting the cart before the horse; the typical reasons for restricting the allowed character set, are precisely <em>because</em> you want to make lazy assumptions about things like string offsets. Saying that such assumptions are a good thing because you have these restrictions in place, seems like circular logic to me.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30269189" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="3"><img src="s.gif" width="120" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30269189&amp;how=up&amp;goto=item%3Fid%3D30262745#30269189" id="up_30269189"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=nirvdrum">nirvdrum</a> <span class="age" title="2022-02-09T05:24:18"><a href="item?id=30269189">on Feb 9, 2022</a></span> <span id="unv_30269189"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">root</a> | <a href="#30268800" class="clicky" aria-hidden="true">parent</a> | <a href="#30262836" class="clicky" aria-hidden="true">next</a> <a href="javascript:void(0)" id="30269189" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
&gt; Why shouldn’t string literals be allowed to contain complex emoji?
<p>I didn't say they shouldn't, just that many do not and you know that at parse time.</p>
<p>&gt; Why should identifiers disallow them?</p>
<p>I don't write the language specs. Many languages don't allow classes, methods, variables, etc. to have complex grapheme clusters in them.</p>
<p>&gt; Why should there be a company policy around putting complex emoji places?</p>
<p>Performance. Code sanity. Indexing. Ease of typing. Again, I'm not the one writing the policies. But, they exist.</p>
<p>&gt; Just saying “let’s just declare things such that strings aren’t allowed to have multi-code point grapheme clusters” sounds great until you accidentally let that assumption leak into a place where a user wants to use an emoji and can’t make it match their skin tone.</p>
<p>I'm making a clear distinction between situations where you have user-supplied data and data under control of the language runtime, developer-created files, or those just adhering well-defined file formats. These are all strings and commonly consist of simple codepoints; indeed, many times they're just ASCII characters.</p>
<p>I addressed user-supplied values when I wrote "And you can manage boundaries where strings with known properties are joined with strings with unknown properties (e.g., variable interpolation in a template file)." TruffleRuby, for example, uses ropes as its underlying structure, so if you have a template written using all ASCII characters (rather common) and interpolate a user-supplied value, you can put the user string in one rope, the template in others and link them all together into a tree with ConcatRopes. The template ropes still know they only have simple codepoints and operations on those parts can be fast. The user variable only knows it's a generic UTF-8 string and operations on that string, if any, can go down the slower path. Oftentimes, there are no operations to perform on that user string other than to display it. Its mere presence doesn't need to adversely affect the rest of the template.</p>
<p>&gt; I’d also say that such restrictions are putting the cart before the horse; the typical reasons for restricting the allowed character set, are precisely because you want to make lazy assumptions about things like string offsets. Saying that such assumptions are a good thing because you have these restrictions in place, seems like circular logic to me.</p>
<p>I'm not making any assumptions. I've spent an awful lot of time optimizing string performance in the context of a Ruby runtime and your initial claim of constant-time subscripting being a myth doesn't match my experience. Ruby allows as complex of a string as you want, but the reality is there are many situations where strings, by either by restrictions or de facto, will not have multi-codepoint grapheme clusters. In many situations you'll have strings with all the codepoints in the ASCII range. If the only information the runtime records when parsing a string is that "this is a UTF-8" string and then operates on all UTF-8 strings uniformly, you leave a lot of performance on the table. The best performing situation is when you don't have to deal with variable-width codepoints in a UTF-8 string. UTF-16 and UTF-32 aren't terribly common in Ruby, but they exist as valid encodings (well, UTF-16BE/UTF-16LE and UTF-32BE/UTF-32LE) and have simpler execution paths than UTF-8 for many use cases.</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
<tr id="30262836" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="0"><img src="s.gif" width="0" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=30262836&amp;how=up&amp;goto=item%3Fid%3D30262745#30262836" id="up_30262836"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=jfk13">jfk13</a> <span class="age" title="2022-02-08T19:00:47"><a href="item?id=30262836">on Feb 8, 2022</a></span> <span id="unv_30262836"></span><span class="navs"> | <a href="#30262864" class="clicky" aria-hidden="true">prev</a> <a href="javascript:void(0)" id="30262836" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
&gt; For example, constant time subscripting, or improved length calculations, are made possible by encodings other than utf-8.
<p>Assuming you mean different encoding forms of Unicode (rather than entirely different and far less comprehensive character sets, such as ASCII or Latin-1), there are very few use cases where "subscripting" or "length calculations" would benefit significantly from using a different encoding form, because it is rare that individual Unicode code points are the most appropriate units to work with.</p>
<p>(If you're happy to sacrifice support for most of the world's writing systems in favour of raw performance for a limited subset of scripts and text operations, that's different.)</p>
</div>
<div class="reply">
&#10;</div>
</div></td>
</tr>
</tbody>
</table></td>
</tr>
</tbody>
</table>
<br />
<br />
</td>
</tr>
<tr>
<td><img src="s.gif" width="0" height="10" />
<table width="100%" data-cellspacing="0" data-cellpadding="1">
<tbody>
<tr>
<td data-bgcolor="#ff6600"></td>
</tr>
</tbody>
</table>
<br />
&#10;<a href="https://www.ycombinator.com/apply/">Consider applying for YC's Spring 2027 batch! <u>Applications</u> are open till February 22.</a>
<br />
&#10;<span class="yclinks"><a href="newsguidelines.html">Guidelines</a> | <a href="newsfaq.html">FAQ</a> | <a href="lists">Lists</a> | <a href="https://github.com/HackerNews/API">API</a> | <a href="security.html">Security</a> | <a href="https://www.ycombinator.com/legal/">Legal</a> | <a href="https://www.ycombinator.com/apply/">Apply to YC</a> | <a href="mailto:hn@ycombinator.com">Contact</a></span><br />
<br />
&#10;Search:</td>
</tr>
</tbody>
</table>
