先讀 [CLAUDE.md](CLAUDE.md)，所有開發規則都在那裡。

最重要的一條：**不要整份讀 `index.html`**（約 9 萬 token）。一律用 `tools/peek.py`：

```bash
python3 tools/peek.py --list warg          # 找函式名稱與行號
python3 tools/peek.py hitWargs tripWarg    # 只印這些函式
python3 tools/peek.py --grep 'e\.kneel'    # 找用到的地方，自動截短
```

文件也只讀和任務有關的那一份，對照表在 CLAUDE.md。
