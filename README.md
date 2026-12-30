# 分享一下做项目省 token 的一种工程思维：做分层索引，拆分文件，缩短上下文

一年前自己写 AI 的时候折腾了这么一套。后来 AI 越来越牛，我看着每次请求带的上下文也越来越长，就开始琢磨怎么省点。

最让我想不通的是，有时候它自己都说了要看函数定义、调用的地方和测试。然后读一个文件，回来想一轮，再读下一个。**你都知道要看哪几个了，咋不一起看？**

我就从两处下手。**找代码的时候少翻几个文件，干活的时候少问几轮模型。**

[看项目里的几组数据](#实际项目里试过什么) · [自己试三道题](cases/notes/README.md) · [和其他项目有什么区别](#和其他项目有什么区别)

## 我怎么改项目

先挑一个 AI 经常找错的地方，让它把这个模块现有的 MD 捋一遍。

- 根目录的 `AGENTS.md` 用我平时提问的说法，写清什么问题去哪个模块。模块里的 MD 再指到文件和函数。老要用的直接从根目录跳过去。
- 源码按平时怎么改来拆。经常一起看的函数留一起，改一行却得翻一堆无关逻辑的就拆开。拆完每次都要开五个文件，那就拆过头了。
- 知道函数名直接搜定义。目录的作用是帮忙找路，已经找到了就不用逐层翻。

我当时想的是 `100 × 100 × 100`。假设每页目录列 100 项，三层能指到 100 万个位置。每层只走一条路，选对了，最多看 3 页、300 个条目。这是拿整数打个比方，实际项目里哪个问题更常遇到，哪个入口就放近点。

比如「导出后文件名里的空格怎么变下划线了？」导入和导出各有一个 `normalize_name`，干的事正好相反。可以从[项目入口](cases/notes/src/AGENTS.md)点进[导出目录](cases/notes/src/export/INDEX.md)。要是总找错，我就在入口补这一行。

> 导出后文件名里的空格变成下划线 → [`export/filename.py` 的 `normalize_name`](cases/notes/src/export/filename.py)

## 一次模型调用能干几件事？

我在 [AGENTS.md](AGENTS.md) 里写了这么一句。

> 一次调用做一批独立工作，减少会话往返。

比如上面这个问题，定义、调用处、相关测试可以同一轮查。看完确定怎么改了，一份补丁改源码和测试。改完把互不依赖的检查一起跑。得看结果才能决定下一步时，再让模型判断。

假设已经知道要读哪 5 个文件，每轮只安排一个，就要多问模型 4 次。如果每次都带着相同的 10 万 token，光旧上下文就多算 40 万输入。工具可能照样读了 5 个文件，省的是模型往返。算钱还得看缓存。

不用装插件。想看个例子，在仓库根目录用 [Bash 和 ripgrep](tools/README.md) 一次搜两个名字，能同时看到导入、导出各自的定义和调用处。

```sh
bash tools/locate.sh cases/notes/src 'normalize_name(' 'markdown_filename('
```

## 窗口收小了，忘了怎么办？

能很快找回原文，我就敢让它做完一段压缩一次。很多时候只要留下改到哪儿、别碰什么、下一步怎么验，几句话就够了。

> 导出文件名要保留空格。看 `export/filename.py` 的 `normalize_name`，别动导入那个同名函数。改完确认导出的是 `My Note.md`。

有些活儿我把上下文从 1M 收到 150k 也够用。假设两边每轮都用掉六成，一边带 60 万，一边带 9 万，差了 6.67 倍。实际都只带 9 万就没差。下面是我自己项目里的设置。

| 我用的模型 | 我怎么开 |
| --- | --- |
| OpenAI GPT-6.3 Astra | 最早让 GPT 帮我估了下，72k 就够。后来项目大了，调到 150k，平时用 80k～150k |
| glm5.4 low | 25k～30k |
| ds4.1f low、hy4.1f low | 我一开始就得开到 1M |

### 吐字快，活儿就干得快吗？

特别点名一下 ds4.1f low。我都让它一起查了，它有时还是一轮只干一件小事，刚看过的文件又原样喂一遍，接着来一通雷霆大思考。我这个项目现在基本不用它了。

我用 ds4.1f、hy4.1f 时，感觉每秒吐出来的 token 有时能到 GPT-6.3 Astra 的 5～10 倍。可有些活儿算下来，平均每次调用消耗的 token 和整个任务的耗时，都能到 GPT 的十倍以上。这是我日常使用的粗估，没拿同一批任务、同样的设置做过对照。

我现在更关心从我说完需求，到它改完、测试通过，一共花了多久，调了几次模型，来回读了多少东西。

## 实际项目里试过什么？

| 怎么试的 | 当时看到的结果 |
| --- | --- |
| 16 个问题各跑两轮，把首页能直达的文档从 28 份增加到 89 份 | 需要补查的从 **29/32 降到 16/32**。补查集中做，每批仍是 4 次模型请求、3 次工具调用 |
| 拿 3 个脚本，手工只取目录、目标函数和依赖 | **2,779 → 728 token**，少读了约 74%。整份和选段都连跑三轮，每轮都过了同样的 12 项断言 |
| 拿一条长会话的 5,112 次常规请求做模拟回放，把压缩阈值从 256k 降到 72k | 累计输入少了约 **67%**，多压缩了 89 次。压缩完忘了东西再回去找的开销没算进去 |

这三组各测一件事。第一组补查的题少了，但按当时的权重算，成本还高了 1.81%。第二组只算选读文本。第三组没拿 1M 和 150k 做对照。[看详细记录](observations.md)

<details>
<summary>同一道题，三种写法。有时候索引也会多花 token。</summary>

公开的[便签小项目](cases/notes/README.md)用同一组函数做了三版。只计预选文件，整份导出代码 202 个 token，拆开只读文件名处理代码 38 个，再读完两层 MD 就到了 203 个。

让 Codex 从现象自己找，每版各开一个新会话试一次，都找对了。工具调用依次是 2、2、3 次。第三版先列了目录，读完入口就直接搜，没读第二层。[看三次试跑的命令](cases/notes/results.md)

</details>

## 和其他项目有什么区别？

把 `AGENTS.md` 当目录用，[OpenAI 的工程实践](https://openai.com/index/harness-engineering/)里也讲过。分层索引这块跟 DOX 挺像。我想多聊一步，**定位到函数以后，能不能少带点历史、少问几轮模型，把活干完？**

| 项目 | 它解决什么问题 | 我们的做法 |
| --- | --- | --- |
| [DOX](https://github.com/agent0ai/dox) | 用分层的 `AGENTS.md` 管理规则和索引，编辑前[沿路径读适用的说明](https://github.com/agent0ai/dox/blob/765ae4ac02cc884eefcd41a3d0f71941721adb89/AGENTS.md#L11-L21)。 | 必须遵守的规则照读。找代码用的目录按需查，知道函数在哪就直接过去。 |
| [Project Multi-level Index](https://github.com/Claudate/project-multilevel-index) | 自动维护项目索引、目录索引和源文件头。 | 先给高频问题和容易找错的函数写指引。改名或挪文件时顺手更新链接。 |
| [Aider Repo Map](https://aider.chat/docs/repomap.html) | 按代码依赖关系排序，在 token 预算内选出相关文件和符号。 | 用提问时的词指到函数。经常一起改的代码放一起，打开文件后也少读些无关内容。 |
| [OpenViking](https://github.com/volcengine/OpenViking) | 统一管理记忆、知识和技能，支持分层摘要和检索。 | 只在当前项目里找实现时，几份 MD 直接指向源码，不用额外部署服务或同步一份代码副本。 |
| [Chemical X Benchmarks](https://github.com/Chemical-X-Protocol/benchmarks) | 对比单文件和模块化代码的修改成本，[脚本先选好目标文件](https://github.com/Chemical-X-Protocol/benchmarks/blob/068d924ab9562287ed795ed775beb1003abe8544/scripts/run-benchmark.ts#L171-L186)。 | 只给现象，让 AI 自己找到文件和函数。把查找和重试的工具调用也[记下来](CONTRIBUTING.md)。 |

有站友推荐过 OpenViking。我之前做脑图工具时也试过向量检索。24 道定位题，Codex 自己查和用我的常驻工具查，最后都是 24/24，平均每题总输入只差 20 个 token。工具也能混合检索、回查原文。[这组测试](observations.md#脑图工具里试过的检索)用的是自己的工具，没测 OpenViking。

我这边还得核对上下几行才敢改，干脆让 MD 指到当前源码，省得另外同步一份。

上面几家对照的是做法，没跑过同题比拼。想看更大规模的实验，可以读这篇[关于 AGENTS.md 效果的研究](https://arxiv.org/abs/2602.11988)。

你们用的模型会一次把活安排好，还是也爱读一个文件想半天？欢迎[贴一组自己的记录](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml)，找到和没找到的都行。

---

[聊聊你的做法](https://github.com/ZWJKFLC/code-context-lab/discussions) · [出一道题](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=case.yml) · [交一组实测](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml) · [跑个小例子](cases/notes/README.md) · [贡献案例](CONTRIBUTING.md) · [原帖](https://www.nodeseek.com/post-1169271-1)
