---
source_url: https://news.ycombinator.com/item?id=49595152
ingested: 2026-12-28
kind: web-capture
sha256: a1126a43d954c2cd8fa3848ea3232dc7e116f8053829fa8814ba9d9a70e4a6db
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
<td style="text-align: right; padding-right: 4px;"><span class="pagetop"><a href="login?goto=item%3Fid%3D49595152">login</a></span></td>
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
<tr id="49595152" class="athing submission">
<td class="title" style="text-align: right;" data-valign="top"><span class="rank"></span></td>
<td class="votelinks" data-valign="top"><a href="vote?id=49595152&amp;how=up&amp;goto=item%3Fid%3D49595152" id="up_49595152"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="title"><span class="titleline"><a href="https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf" rel="nofollow">Outrageously Small Neural Networks: 6,616 tok/s on One Intel AMX Core [pdf]</a><span class="sitebit comhead"> (<a href="from?site=huggingface.co"><span class="sitestr">huggingface.co</span></a>)</span></span></td>
</tr>
<tr>
<td colspan="2" style="text-align: right;"></td>
<td class="subtext"><span class="subline"><span id="score_49595152" class="score">2 points</span> by <a href="user?id=gdiamos">gdiamos</a> <span class="age" title="2026-09-07T07:37:18"><a href="item?id=49595152">3 months ago</a></span> <span id="unv_49595152"></span> | <a href="https://hn.algolia.com/?query=Outrageously%20Small%20Neural%20Networks%3A%206%2C616%20tok%2Fs%20on%20One%20Intel%20AMX%20Core&amp;type=story&amp;dateRange=all&amp;sort=byDate&amp;storyText=false&amp;prefix&amp;page=0" class="hnpast">past</a> | <a href="fave?id=49595152">favorite</a> | <a href="item?id=49595152">1 comment</a></span></td>
</tr>
<tr>
<td colspan="2" style="text-align: right;"></td>
<td><div class="toptext">
&#10;</div></td>
</tr>
</tbody>
</table>
<br />
&#10;<table class="comment-tree" data-border="0">
<colgroup>
<col style="width: 100%" />
</colgroup>
<tbody>
<tr id="49595153" class="athing comtr">
<td><table data-border="0">
<colgroup>
<col style="width: 33%" />
<col style="width: 33%" />
<col style="width: 33%" />
</colgroup>
<tbody>
<tr>
<td class="ind" data-indent="0"><img src="s.gif" width="0" height="1" /></td>
<td class="votelinks" data-valign="top"><a href="vote?id=49595153&amp;how=up&amp;goto=item%3Fid%3D49595152#49595153" id="up_49595153"></a>
<div class="votearrow" title="upvote">
&#10;</div></td>
<td class="default"><div style="margin-top:2px; margin-bottom:-10px;">
<span class="comhead"><a href="user?id=gdiamos">gdiamos</a> <span class="age" title="2026-09-07T07:37:18"><a href="item?id=49595153">3 months ago</a></span> <span id="unv_49595153"></span><span class="navs"> <a href="javascript:void(0)" id="49595153" class="togg clicky" data-n="1">[–]</a><span class="onstory"></span></span></span>
</div>
<br />
&#10;<div class="comment">
<div class="commtext c00">
I think we should revisit outrageously small neural nets.
<p>I needed a cheap model that runs at over 10k token/sec on a single CPU core for some data processing. So I gave Anthropic claude code a pile of tokens to build one.</p>
<p>It made three discoveries that I thought were interesting:</p>
<p>1) One Intel AMX core can train a 3M active parameter MoE foundation model at 6,616 tok/s on 4.91B NVIDIA Nemotron tokens in a few days.</p>
<p>2) That model shows emergent in-context copying, positional analogies, and basic arithmetic after about 250M tokens.</p>
<p>3) The foundation model gives large gains in downstream SFT, and the training &amp; eval loss keep going down all the way through 4.91B (and likely beyond).</p>
<p>Claude is not as good as a great MLE at debugging MoE. It made a bunch of bone headed mistakes, but it got there in the end.</p>
<p>I asked it to write a paper about it's work, and it produced this.</p>
<p>Claude Co-Authored Paper: <a href="https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blob/main/paper.pdf" rel="nofollow">https://huggingface.co/gdiamos/amx-reasoning-v1-instruct/blo...</a></p>
<p>I read through it and it sounds a bit LLMy, but the main points and experiment results are correct.</p>
<p>Some of the models are published on HF: <a href="https://huggingface.co/gdiamos/amx-reasoning-v1-instruct" rel="nofollow">https://huggingface.co/gdiamos/amx-reasoning-v1-instruct</a></p>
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
