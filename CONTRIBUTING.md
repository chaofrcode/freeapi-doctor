# Contributing / 参与贡献

Issues and pull requests are welcome. 欢迎提 issue 和 PR。

- Keep it zero-dependency: Python 3.9+ standard library only. 保持零依赖。
- Official provider endpoints only; never add aggregators or keyless gateways.
  只用官方接口，不加聚合中转。
- Never print or store a full API key. 永不打印或保存完整 key。
- Run tests before a PR: `python3 -m unittest discover -s tests`
