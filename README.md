# 分享一下做项目省 token 的一种工程思维：做分层索引，拆分文件，缩短上下文

看 AI 干活的时候，我发现它有时候就改两行代码，光找这两行在哪儿就花了半天。搜一遍，读一大段，没找到，换个词接着搜。后面改代码的时候，前面翻过的东西还跟着。

我就想，**要是随时都能找回来，干嘛一直带着？** 后来我试着把上下文从 1M 收到 150k，前提是压缩完还能很快找到刚才那段代码。

## 我怎么改项目

- **拆源码。** 看平时改什么。总是一起看的函数留在一起，互相没关系的逻辑分文件。拆完改一处要连着开五个文件，那就拆过头了。
- **用 Markdown 写索引。** 根目录的 `AGENTS.md` 写常见问题归哪个模块。模块自己的 MD 再写具体文件和函数名。高频问题从根目录直接指过去，正文只留一份。
- **知道在哪儿就跳过索引。** 知道函数名直接搜定义，知道路径就读那一段。几个独立查询一次做完。输出太多才用 [小命令](tools/README.md) 限一下目录、条数和每行长度。

比如「导出后文件名里的空格怎么变成下划线了」。从 [项目入口](cases/notes/src/AGENTS.md) 点到 [导出模块](cases/notes/src/export/INDEX.md)，就能找到 [`normalize_name`](cases/notes/src/export/filename.py)。导入那边也有个同名函数，干的事正好反过来。

## 窗口收小了，忘了怎么办？

还是上面那个例子。压缩前留这么一句就够继续做了。

> 导出文件名里的空格要保留。看 `export/filename.py` 里的 `normalize_name`，别动导入时的同名函数。改完确认导出的是 `My Note.md`。

下轮直接读这个函数。前面搜出来的那一堆代码就可以放掉了。如果压缩完老得从头找，我会先补索引，还是不行就把窗口开大点。

下面是我自己做项目时的设置，模型名沿用我这边的叫法。

| 我用的档位 | 我一般开到 |
| --- | ---: |
| ds4.1f low、hy4.1f low | 1M |
| glm5.4 low | 25k–30k |
| OpenAI 这边常用的模型 | 80k–150k |

OpenAI 这边我用下来整体比较省。我看的是同一件事做完一共用了多少 token。

差几倍是怎么来的？假设都用到窗口的六成，后面再调模型 10 次。1M 那边每次带 60 万，累计 600 万。150k 这边每次带 9 万，累计 90 万。前者是后者的 **6.67 倍**。要是两边实际都只带 9 万，就没差。算钱还得看缓存和返工。

我拿一条长会话做过[压缩阈值回放](observations.md)。同样的任务轨迹，256k 那组累计输入约为 72k 的 **3.03 倍**，但 72k 多压缩了 89 次。

## 有必要再接个向量库吗？

有朋友提到 [OpenViking](https://github.com/volcengine/OpenViking)。我之前做脑图工具时试过向量检索。24 道脑图定位题，Codex 自己找和用常驻工具找，最后都找对了 24 道。

我更在意的是，单拎出来一段容易漏掉前后的条件。源码一改，另外存的那份还得跟着更新。所以就我这个需求，重构一下工程，几份 MD 指到原文，够用了。[这组对照](observations.md)测的是我自己的脑图工具，OpenViking 没有参与。

---

[聊聊你的做法](https://github.com/ZWJKFLC/code-context-lab/discussions) · [出一道题](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=case.yml) · [交一组实测](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml) · [跑个小例子](cases/notes/README.md) · [贡献案例](CONTRIBUTING.md) · [原帖](https://www.nodeseek.com/post-1169271-1)
