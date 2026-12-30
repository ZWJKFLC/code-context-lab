# 一道题的三次试跑

[第一题](README.md)要求找出导出文件名时替换空格的函数。三个独立 Codex 会话各看一个目录，每个版本只跑一次。都找到了正确的 `normalize_name` 和那行 `"_".join(words)`。

| 版本 | 实际工具调用 | 回放命令的标准输出字节数 | 回放输出 token |
| --- | ---: | ---: | ---: |
| A · 一个导出文件 | 2 | 555 | 156 |
| B · 按功能拆开 | 2 | 734 | 203 |
| C · 拆开并加两层索引 | 3 | 1,027 | 289 |

C 列了一次目录，读了入口又自己搜索，最后再打开目标文件。它没有继续读二级索引。每组搜索词和返回行数不同，换个会话也可能换条路。单凭这三次不能判断哪个方案普遍更好。

每次发起终端工具调用计一次，一条命令里有管道或 `&&` 也算一次。下面是按会话报告复跑的命令。输出按 UTF-8 统计字节，用 tiktoken 0.14.0 的 `o200k_base` 对每次标准输出分别编码求和。未统计系统提示、工具包装、历史、自动加载的文件和回答。不同环境下 ripgrep 的顺序或显示格式可能不同。

<details>
<summary>查看三组命令</summary>

在 A 目录

```sh
rg -n -i 'export.*(md\b|markdown)|(md\b|markdown).*export|\.md[`"\x27]' --glob '!*.md' --glob '!*.lock' --max-columns 200 | head -80
rg -n -A 5 'def normalize_name\('
```

在 B 目录

```sh
rg -n -i 'export.*markdown|markdown.*export|\.md["`\x27]' -g '!*.md' -g '!*.lock' -g '!*.json' -g '!*.map' -g '!*.min.*' | head -80
rg -n -A 6 'def normalize_name|def markdown_filename|import normalize_name' -g '*.py'
```

在 C 目录

```sh
ls -a
cat AGENTS.md && rg -n 'replace\(|\.md|^def ' export app.py text.py
cat -n export/filename.py
```

</details>

## 只算读文件会怎样？

回到 `cases/notes`，运行 `python3 lab.py`，默认仅统计文件内容的 UTF-8 字节数。想看 token 列，可选装 `tiktoken` 后运行 `python3 lab.py --tokens`，首次使用可能需要下载编码表。

| 假设已选好要读的文件 | 字节 | token |
| --- | ---: | ---: |
| A · 整份导出代码 | 816 | 202 |
| B · 直接读文件名处理代码 | 167 | 38 |
| C · 两层索引和文件名处理代码 | 727 | 203 |

这次只是把指定文件分别计数再相加，不调用模型。只读目标文件确实很省，但得先知道它在哪儿。小项目里，两份 MD 加起来就有 165 个 token。拿这道题来说，能从入口直接跳到函数更划算。

[聊聊这个反例](https://github.com/ZWJKFLC/code-context-lab/discussions/1) · [自己试试](README.md)
