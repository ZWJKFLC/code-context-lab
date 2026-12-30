import argparse
import ast
import tempfile
from pathlib import Path

SOURCE = Path(__file__).resolve().parent / "src"
PARTS = ("export/filename.py", "export/markdown.py", "export/tags.py")
ENTRY = ("app.py", "reader.py", "text.py")
MAPS = ("AGENTS.md", "export/INDEX.md")
READS = {
    "A": ("export.py",),
    "B": ("export/filename.py",),
    "C": (*MAPS, "export/filename.py"),
}


def layouts():
    paths = (*ENTRY, *PARTS, "export/__init__.py", *MAPS)
    indexed = {p: (SOURCE / p).read_text(encoding="utf-8") for p in paths}
    split = {p: text for p, text in indexed.items() if p.endswith(".py")}
    single = {p: indexed[p] for p in ENTRY}
    single["export.py"] = "\n\n".join(indexed[p] for p in PARTS)
    return {"A": single, "B": split, "C": indexed}


def prepare():
    variants = layouts()
    root = Path(tempfile.mkdtemp(prefix="code-context-"))
    for version, files in variants.items():
        for name, content in files.items():
            path = root / version / name
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(content.encode("utf-8"))
    return root


def definitions(files, symbol):
    for path, code in sorted(files.items()):
        if not path.endswith(".py"):
            continue
        for node in ast.parse(code).body:
            if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)) and node.name == symbol:
                yield path, node.lineno, ast.get_source_segment(code, node)


def report(with_tokens):
    encode = None
    if with_tokens:
        try:
            import tiktoken
        except ImportError:
            raise SystemExit("请先安装 tiktoken，或去掉 --tokens") from None
        encode = tiktoken.get_encoding("o200k_base").encode_ordinary

    print("文件名题 · 预先指定要读的内容，未调用模型")
    for version, files in layouts().items():
        paths = READS[version]
        texts = [files[p] for p in paths]
        size = sum(len(s.encode("utf-8")) for s in texts)
        tokens = f" · {sum(len(encode(s)) for s in texts)} tokens" if encode else ""
        print(f"{version}  {size} B{tokens}  {' + '.join(paths)}")


def main():
    parser = argparse.ArgumentParser(description="便签项目的三个版本和定位练习")
    subs = parser.add_subparsers(dest="action")
    parser.add_argument("--tokens", action="store_true", help="用 o200k_base 逐文件计数")
    subs.add_parser("prepare", help="在新的临时目录中生成三份独立项目")
    find = subs.add_parser("find", help="一次列出所有匹配的顶层 Python 函数及其源码")
    find.add_argument("symbol")
    find.add_argument("--version", choices=READS, default="C")
    args = parser.parse_args()
    if args.action == "prepare":
        print(prepare())
    elif args.action == "find":
        hits = list(definitions(layouts()[args.version], args.symbol))
        if not hits:
            raise SystemExit("没有找到这个顶层函数")
        for path, line, source in hits:
            print(f"{path}:{line}\n{source}\n")
    else:
        report(args.tokens)


if __name__ == "__main__":
    main()
