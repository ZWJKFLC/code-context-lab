# 分享一下做项目省 token 的一种工程思维：分层索引、拆分文件、缩短上下文、减少模型调用次数

一年前自己写 AI 时整的，虽然已经有很多同类的了，还是想发一遍自己的理解。后来 AI 越来越牛，上下文也越花越多，我就突然想着省，然后搞了这么一套东西。

我看 AI 干活的时候就发现，改两行代码，光找这两行就得翻半天。好不容易找到了，它自己也说了接下来要看哪几个文件。然后读一个，回来想一下，再读一个，再回来想一下。你都知道要看哪几个了，咋不一起看？

特别点名知名 ds4.1f。我这边费半天劲把文件拆小了，想让它少读点。它倒好，刚读过的文件又给我往上下文里喂一遍，再加上一通雷霆大思考。这模型是有毒的。

## 关于让 AI 快点找到代码

我就做了分层索引、拆分文件。类似 100×100×100，三层就能索引到百万个位置。根目录的 [AGENTS.md](AGENTS.md) 指向业务模块，模块再指到具体文件和函数。一个文件几千行，我就要看其中几十行，剩下的全塞进上下文干嘛？经常一起改的函数我就放一起，省得拆完它又得挨个找。

比如这个[便签项目](cases/notes/src/AGENTS.md)，导入和导出都叫 `normalize_name`，一个把空格换成下划线，一个给你换回来。顺着[导出目录](cases/notes/src/export/INDEX.md)就能找到。要是 AI 老找错，我就在根目录多写一行。

> 导出后文件名里的空格怎么变下划线了？看 [`export/filename.py` 里的 `normalize_name`](cases/notes/src/export/filename.py)。

## 关于缩短上下文

定位方便了，上下文我也敢往小了开了。干完一段就压缩一次，很多时候前面聊了半天，真要接着干活，留几句话就够了。忘了再找就是。比如刚才这事，我就留这么几句。

> 导出文件名要保留空格。改 `export/filename.py` 的 `normalize_name`，别动导入那个同名函数。改完确认导出的是 `My Note.md`。

像 GPT-6.3 Astra，最早我让 GPT 自己看了下我的项目，72K 就够用了，后来项目大了才改成 150K。ds4.1f、hy4.1f 我一上来就得开 1M。

我拿自己项目里的同一批任务测过，粗略算了一下，ds4.1f、hy4.1f 平均每次模型调用吃掉的 token 能到 GPT-6.3 Astra 的 **10 倍以上**，整个任务花的时间也能到 GPT 的 **10 倍以上**。最搞笑的是，回头一看这俩每秒吐的 token，居然还能有 GPT 的 **5～10 倍**。

<details>
<summary>我平时开的窗口和压缩记录</summary>

GPT-6.3 Astra 平时用 80K～150K，glm5.4 low 用 25K～30K，ds4.1f low、hy4.1f low 用 1M。窗口开到 1M，每轮实际带了多少还得看请求。之前还拿一段长会话[换了几个压缩时机试算](observations.md#为什么我愿意把上下文开小)。

</details>

## 关于让 AI 少磨蹭

我就往 [AGENTS.md](AGENTS.md) 里加了一句「一次调用做一批独立工作，减少会话往返」。比如函数定义、调用的地方、对应的测试，一次模型调用就能安排它一起查。知道怎么改了，几个文件一起改，能一起跑的检查一起跑。少问几轮模型，前面那堆上下文也就少喂几遍。

这个办法有个很大的局限，它得听啊。我现在手头又没几个自己都搞不懂的 bug 需要 AI 帮忙想。很多时候我连怎么改都跟它说了，就等它动手。结果指令不听，又慢又费 token，你说这时候每秒吐得再快有啥用？就干我这些活儿，ds4.1f low 我是真觉得挺垃圾的，现在项目里基本不用了。

## 和其他项目有什么区别？

后来发现 [DOX](https://github.com/agent0ai/dox) 也在做分层的 `AGENTS.md`，[Aider](https://aider.chat/docs/repomap.html) 有代码依赖索引，还有站友推荐了 [OpenViking](https://github.com/volcengine/OpenViking)。我之前自己做脑图工具时也折腾过向量检索。拿 [24 道题](observations.md#脑图工具里试过的检索)试了一下，Codex 自己查和用我那套工具查，两边都全对，平均每题总输入才差 20 个 token。我还得惦记着同步，想想算了。

所以我觉得，很多时候有这个工程思维就够了。让 AI 把项目里那几个大文件拆一下，捋一捋现有的 MD，哪块业务去哪里找写清楚，就能解决大部分问题。连工具都不用装。

<details>
<summary>展开看五个项目各自怎么做</summary>

| 项目 | 它解决什么问题 | 我们的做法 |
| --- | --- | --- |
| [DOX](https://github.com/agent0ai/dox) | 用分层的 `AGENTS.md` 管理规则和索引，编辑前[沿路径读适用的说明](https://github.com/agent0ai/dox/blob/765ae4ac02cc884eefcd41a3d0f71941721adb89/AGENTS.md#L11-L21)。 | 必须遵守的规则照读。找代码用的目录按需查，知道函数在哪就直接过去。 |
| [Project Multi-level Index](https://github.com/Claudate/project-multilevel-index) | 自动维护项目索引、目录索引和源文件头。 | 先给高频问题和容易找错的函数写指引。改名或挪文件时顺手更新链接。 |
| [Aider Repo Map](https://aider.chat/docs/repomap.html) | 按代码依赖关系排序，在 token 预算内选出相关文件和符号。 | 用提问时的词指到函数。经常一起改的代码放一起，打开文件后也少读些无关内容。 |
| [OpenViking](https://github.com/volcengine/OpenViking) | 统一管理记忆、知识和技能，支持分层摘要和检索。 | 只在当前项目里找实现时，几份 MD 直接指向源码，不用额外部署服务或同步一份代码副本。 |
| [Chemical X Benchmarks](https://github.com/Chemical-X-Protocol/benchmarks) | 对比单文件和模块化代码的修改成本，[脚本先选好目标文件](https://github.com/Chemical-X-Protocol/benchmarks/blob/068d924ab9562287ed795ed775beb1003abe8544/scripts/run-benchmark.ts#L171-L186)。 | 只给现象，让 AI 自己找到文件和函数。把查找和重试的工具调用也[记下来](CONTRIBUTING.md)。 |

[OpenAI 的工程实践](https://openai.com/index/harness-engineering/)也聊过把 `AGENTS.md` 当目录用。想继续看这类实验，还有一篇[关于 AGENTS.md 效果的研究](https://arxiv.org/abs/2602.11988)。

</details>

## 实际项目里试过什么？

我把[以前的测试记录](observations.md)翻出来了。还拿便签的导出功能做了三版，分别是写在一个文件里、按功能拆开、拆开再加两层 MD。可以[拿同一道题问三次](cases/notes/README.md)，也可以直接看[我当时怎么跑的](cases/notes/results.md)。

<details>
<summary>一次查几个地方，能少问几轮模型？</summary>

比如找上面提到的两个同名函数和调用它们的地方，在仓库根目录跑这一条就行，用的是 [Bash、ripgrep 和 awk](tools/README.md)。

```sh
bash tools/locate.sh cases/notes/src 'normalize_name(' 'markdown_filename('
```

假设有 5 个已知文件要读，每轮只安排一个，就得多问 4 次模型。每轮要是都带着同样的 10 万 token，光旧上下文就多算 40 万输入。工具可能照样读了 5 个文件，省的是模型往返，算钱还得看缓存。

</details>

说了这么多，建个库放点测试案例和数据，欢迎[一起交流](https://github.com/ZWJKFLC/code-context-lab/discussions)。也欢迎[出一道题](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=case.yml)或者[贴一组实测](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml)，越改越费 token 的例子我也想看。

[贡献案例](CONTRIBUTING.md) · [NodeSeek 原帖](https://www.nodeseek.com/post-1169271-1)
