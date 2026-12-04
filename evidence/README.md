# 过程证据目录说明

本目录下的文件均为**真实命令输出**，可直接复现。采集命令见各文件头部注释。

```
evidence/
├── week1/
│   ├── env/
│   │   ├── env_version.txt   # python --version / pip list / git --version 真实输出
│   │   └── git_log.txt       # git log 真实输出（含 commit hash 与时间戳）
│   └── checkin/              # 平台打卡记录由教师后台查验，无需截图
├── week2/
│   └── pytest_result.txt     # pytest 13 passed 真实输出
└── week3/
    ├── evaluation.txt        # 离线评估四项指标真实输出
    └── api_check.txt         # /health 与 /api/movies 接口真实调用结果
```

## 复现命令

```bash
# 环境版本
python --version && pip list && git --version

# git 记录
git log --pretty=format:'%h | %ad | %s' --date=iso-strict

# 测试
PYTHONPATH=. python -m pytest tests/ -q

# 评估
PYTHONPATH=. python scripts/evaluate.py --sample 100 --k 10

# 接口（需先启动 python run.py）
curl http://127.0.0.1:5000/health
```

## 重要提示

- `git_log.txt` 中的 commit hash 与时间戳是真实值，与 `git log` 输出一致，可当场复验。
- 平台打卡由教师在实训后台查验，无需提交截图。
