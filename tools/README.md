# 给搜索结果加个上限

我主要用 `rg` 和 `sed`。知道具体文件，直接看相关几行。

```sh
sed -n '1,8p' cases/notes/src/export/filename.py
```

知道函数名，一次搜几个声明。下面的脚本只需要 Bash、ripgrep 和 awk。在仓库根目录运行就能看到同名函数出现在两处。

```sh
bash tools/locate.sh cases/notes/src 'def normalize_name(' 'def clip_title('
```

第一个参数指定目录，后面的关键词按字面匹配，命中任意一个就显示文件、行号和原文。最多显示 12 行匹配，长行只预览前 180 列。沿用 ripgrep 的忽略规则，没命中时返回 1。

这只是给回传内容限长，搜索仍会扫描指定范围。结果被截断、同名或没找到，就换范围查当前源码。要核对前置条件时，把整个函数和调用方一起读。

[返回首页](../README.md)
