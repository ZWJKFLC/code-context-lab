# 分享一下做项目省 token 的一种工程思维：做分层索引，拆分文件，缩短上下文

看 AI 干活的时候，我发现它有时候就改两行代码，光找这两行在哪儿就花了半天。搜一遍，读一大段，没找到，换个词接着搜。后面改代码的时候，前面翻过的东西还跟着。

我就想，**要是随时都能找回来，干嘛一直带着？** 后来我试着把上下文从 1M 收到 150k，前提是压缩完还能很快找到刚才那段代码。

我把[同一个小项目写了三版](cases/notes/README.md)，拿同一道题试了试。**拆开源码能少读多少？加上索引，真的能少查几次吗？**

[直接看试跑记录](cases/notes/results.md) · [和其他项目有什么区别](#和其他项目有什么区别)

## 我怎么改项目

- **拆源码。** 看平时改什么。总是一起看的函数留在一起，互相没关系的逻辑分文件。拆完改一处要连着开五个文件，那就拆过头了。
- **用 Markdown 写索引。** 根目录的 `AGENTS.md` 写常见问题归哪个模块。模块自己的 MD 再写具体文件和函数名。高频问题从根目录直接指过去，正文只留一份。
- **知道在哪儿就跳过索引。** 知道函数名直接搜定义，知道路径就读那一段。几个独立查询一次做完。输出太多才用 [小命令](tools/README.md) 限一下目录、条数和每行长度。

不用装插件。挑一个 AI 老找错的地方，让它先把项目里现有的 MD 理一遍。然后新开个对话，只说现象，不提示文件名，看看它这回要找几次。

## 同一道题，三种写法

> 标题是 `My Note`，导出后文件名变成了 `My_Note.md`。空格在哪个函数里被换掉了？

导入和导出都有个 `normalize_name`，干的事刚好相反。从[项目入口](cases/notes/src/AGENTS.md)点进[导出模块](cases/notes/src/export/INDEX.md)，能找到 [`export/filename.py`](cases/notes/src/export/filename.py) 里的 `"_".join(words)`。

三版的函数都一样。先拆导出文件，再加两份 MD。

| 版本 | 预选文件的 token 数 | 实际工具调用次数 |
| --- | ---: | ---: |
| A · 导出逻辑写在一个文件里 | 202 | 2 |
| B · 按功能拆开 | 38 | 2 |
| C · 同 B，加上两层 MD | 203 | 3 |

假设已经知道该读哪个文件，拆开后只读文件名处理那段，202 个 token 就变成了 38 个。要是再读完两份索引，又得加 165 个。

让 Codex 自己找，我开了三个新会话，每版跑一次，都找对了。C 这次多调了一次工具。翻了记录才发现，它先列了目录，读完入口就自己搜了，压根没看第二层。

**文件变短了，找到它的过程也得算进去。** 要是老在这两个同名函数上绕路，我会在入口直接补这么一行。

> 导出后文件名里的空格变成下划线 → [`export/filename.py` 的 `normalize_name`](cases/notes/src/export/filename.py)

[看实际命令和计数方法](cases/notes/results.md) · [自己试三道题](cases/notes/README.md)

## 窗口收小了，忘了怎么办？

还是上面那个例子。压缩前留这么一句就够继续做了。

> 导出文件名里的空格要保留。看 `export/filename.py` 里的 `normalize_name`，别动导入时的同名函数。改完确认导出的是 `My Note.md`。

下轮直接读这个函数。前面搜出来的那一堆代码就可以放掉了。如果压缩完老得从头找，我会先补索引，还是不行就把窗口开大点。

下面是我自己做项目时常用的上下文设置。

| 我用的档位 | 我一般开到 |
| --- | ---: |
| ds4.1f low、hy4.1f low | 1M |
| glm5.4 low | 25k–30k |
| OpenAI GPT-6.3 Astra | 80k–150k |

GPT-6.3 Astra 我用下来比较省。具体省多少，得看同一件事做完一共用了多少 token。

差几倍是怎么来的？假设都用到窗口的六成，后面再调模型 10 次。1M 那边每次带 60 万，累计 600 万。150k 这边每次带 9 万，累计 90 万。前者是后者的 **6.67 倍**。要是两边实际都只带 9 万，就没差。算钱还得看缓存和返工。

我拿一条长会话做过[压缩阈值回放](observations.md)。同样的任务轨迹，256k 那组累计输入约为 72k 的 **3.03 倍**，但 72k 多压缩了 89 次。

## 有必要再接个向量库吗？

有朋友提到 [OpenViking](https://github.com/volcengine/OpenViking)。我之前做脑图工具时试过向量检索。后来拿 24 道定位题，让 Codex 自己查一遍，再用我的常驻工具查一遍。工具能混合检索，也能回查原文。两组最后都答对了 24 道，平均每题总输入只差 20 个 token。

我更在意的是，单拎出来一段容易漏掉前后的条件。源码一改，另外存的那份还得跟着更新。所以就我这个需求，重构一下工程，几份 MD 指到原文，够用了。[这组对照](observations.md)测的是我自己的脑图工具，OpenViking 没有参与。

## 和其他项目有什么区别？

把 `AGENTS.md` 当目录用，[OpenAI 的工程实践](https://openai.com/index/harness-engineering/)里也讲过。

**这套做法可以从一个模块试起，原来的 AI 工具照用。** 挑个经常找错的问题，先拆源码，再补一条索引。每改一次，就开个新会话，拿同一句话再问一遍。看它读了多少、查了几次、最后有没有找对函数。

| 项目 | 它解决什么问题 | 我们的做法 |
| --- | --- | --- |
| [DOX](https://github.com/agent0ai/dox) | 用分层的 `AGENTS.md` 管理规则和索引，编辑前[沿路径读适用的说明](https://github.com/agent0ai/dox/blob/765ae4ac02cc884eefcd41a3d0f71941721adb89/AGENTS.md#L11-L21)。 | 必须遵守的规则照读。找代码用的目录按需查，知道函数在哪就直接过去。 |
| [Project Multi-level Index](https://github.com/Claudate/project-multilevel-index) | 自动维护项目索引、目录索引和源文件头。 | 先给高频问题和容易找错的函数写指引。改名或挪文件时顺手更新链接。 |
| [Aider Repo Map](https://aider.chat/docs/repomap.html) | 按代码依赖关系排序，在 token 预算内选出相关文件和符号。 | 用提问时的词指到函数。经常一起改的代码放一起，打开文件后也少读些无关内容。 |
| [OpenViking](https://github.com/volcengine/OpenViking) | 统一管理记忆、知识和技能，支持分层摘要和检索。 | 只在当前项目里找实现时，几份 MD 直接指向源码，不用额外部署服务或同步一份代码副本。 |
| [Chemical X Benchmarks](https://github.com/Chemical-X-Protocol/benchmarks) | 对比单文件和模块化代码的修改成本，[脚本先选好目标文件](https://github.com/Chemical-X-Protocol/benchmarks/blob/068d924ab9562287ed795ed775beb1003abe8544/scripts/run-benchmark.ts#L171-L186)。 | 只给现象，让 AI 自己找到文件和函数。把查找和重试的工具调用也[记下来](CONTRIBUTING.md)。 |

我只对照了各家的做法，没拿这五个项目跑过同一套题。想看更大规模的实验，可以读这篇[关于 AGENTS.md 效果的研究](https://arxiv.org/abs/2602.11988)。

要是你也碰到过「写了索引反倒更慢」，欢迎[把当时的问题留下来](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=case.yml)，不用上传整个项目。

---

[聊聊你的做法](https://github.com/ZWJKFLC/code-context-lab/discussions) · [出一道题](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=case.yml) · [交一组实测](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml) · [跑个小例子](cases/notes/README.md) · [贡献案例](CONTRIBUTING.md) · [原帖](https://www.nodeseek.com/post-1169271-1)
