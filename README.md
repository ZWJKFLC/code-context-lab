# Code Context Lab

把代码按职责拆开，再加两层索引，AI 找同一个函数时会读得更少吗？用一个便签项目的三个版本试一试。

## 试一题

> 把标题为 `My Note` 的便签导出成 Markdown，文件名变成了 `My_Note.md`。哪个函数把空格换成了下划线？请给出文件名、函数名和一行代码作为证据。

在仓库根目录运行以下命令。需要 Python 3.9 或更高版本，只用标准库。

```sh
python3 cases/notes/src/app.py
python3 cases/notes/lab.py prepare
```

第一条命令的首行应为 `My_Note.md`。第二条会打印一个临时目录，里面有三个版本。

- **A** 把导出逻辑写在一个文件里。
- **B** 按文件名、正文和标签拆成三个文件。
- **C** 在 B 上加两层索引，从[便签入口](cases/notes/src/AGENTS.md)找到[导出目录](cases/notes/src/export/INDEX.md)，再按问题查文件和函数。

用同一个模型，在每个版本的目录里各开一个新会话，只问上面那道题。先[核对答案](cases/notes/README.md)，再看各自调用了几次工具、读了多少内容。

[三版各试了一次](cases/notes/results.md)，都答对了。A 和 B 各调用工具 2 次，C 调了 3 次。C 读完入口就去搜源码，跳过了第二层索引。读索引也有成本，单次结果不足以判断哪种布局更省 token。

## 在自己的项目里试

- **按职责拆分**。文件名和正文可以分开，生成文件名和添加后缀的逻辑放在一起。
- **按问题建索引**。导入和导出有同名函数时，写清各自的入口。已知位置就直接看源码。
- **同一轮安排独立查找**。按 [AGENTS.md](AGENTS.md) 的约定，一次查函数定义、调用处和相关测试。
- **缩短上下文**。保留路径、函数名和验收条件，例如「导出文件名要保留空格，导入行为不变」。如果总得重查，再调整[压缩时机](observations.md#为什么我愿意把上下文开小)。

[实测与压缩记录](observations.md) · [搜索工具](tools/README.md) · [讨论](https://github.com/ZWJKFLC/code-context-lab/discussions) · [贡献案例](CONTRIBUTING.md)

友情链接：[LINUX DO](https://linux.do/) · 许可证：[MIT](LICENSE)
