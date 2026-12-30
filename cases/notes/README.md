# 便签项目 · 三道找代码的题

需要 Python 3.9 或更高版本。生成项目和查找函数只用标准库。

```sh
git clone https://github.com/ZWJKFLC/code-context-lab.git
cd code-context-lab/cases/notes
python3 lab.py prepare
```

打印的临时目录里有 A、B、C 三份代码。A 把导出逻辑放在一个文件里，B 按功能拆开，C 在 B 上加了两层 Markdown 索引。进入任意一个，执行 `python3 app.py`，可以看到导出文件名、正文和预览标题。

每次只把一道题给一个新会话，要求返回文件、函数、一行证据，找到就停，不改代码。对照时尽量用同一个模型、工具和权限。记录自动读入的说明文件，别把它们当成零成本。

### 1 · 只描述现象

> 把标题为 My Note 的便签导出成 Markdown，文件名变成 My_Note.md。空格具体在哪个函数被替换？

### 2 · 已经知道函数名

> 找到 clip_title 的定义。默认最多显示多少个字符？超过时，省略号算在这个限额里吗？

### 3 · 两处逻辑都很像

> 导入 My_Note.md，正文没有一级标题，预览里却显示 My Note。哪一步把下划线变回了空格？

<details>
<summary>做完再看答案</summary>

1. A 在 `export.py`，B 和 C 在 [export/filename.py](src/export/filename.py)。`normalize_name` 拆词后用下划线连接。只答调用它的 `markdown_filename` 还差一步。
2. 三版都在 [text.py](src/text.py) 的 `clip_title`。默认上限 24 个字符，超长时取前 23 个再加省略号。限定只查导出模块会漏掉它。
3. [reader.py](src/reader.py) 的 `read_note` 没读到标题时调用同文件的 `normalize_name`。它把下划线换成空格，方向和第 1 题相反。

</details>

### 已经知道名字时

在 `cases/notes` 目录下试下面两条命令。脚本解析示例项目的 Python 语法树，一次列出匹配的顶层函数、行号和源码。默认查 C，可以加 `--version A` 切换。

```sh
python3 lab.py find clip_title
python3 lab.py find normalize_name
```

第一条只命中一处。第二条返回两处，要用题目里说的「导入」或「导出」判断。这个小工具只查本例中的顶层函数。

[看试跑记录](results.md) · [交一组结果](https://github.com/ZWJKFLC/code-context-lab/issues/new?template=result.yml) · [返回首页](../../README.md)
