# MovieRec（第 1 周快照）

**项目题目：** 基于协同过滤的电影个性化推荐系统  
**对应章节：** 第一章 需求与方案（第 1 周 11.23—11.27）  
**本仓库范围：** 需求分析、技术选型、5 张表数据模型、12 个接口路径设计、Flask 骨架、健康检查。

> 这是**第一周阶段的真实代码快照**。协同过滤算法、前端页面、接口业务实现、测试与部署配置均**不在本周范围内**，将在后续周提交。过程记录册中“算法尚未编码，前端页面未开始”的描述与本快照一致。

## 1. 本周完成了什么

| 类别 | 内容 | 对应文件 |
|------|------|----------|
| 需求指标 | N1—N5 可测指标 | `docs/week1/第一章_需求与方案.md` |
| 技术选型 | Flask + SQLite/SQLAlchemy + Vue 3 CDN + NumPy 自研；含否决理由 | `docs/week1/第一章_需求与方案.md` |
| 数据模型 | users / movies / ratings / tags / recommend_logs 五张表 | `app/models.py` |
| 接口设计 | 4 组 12 个 REST 接口 + `/health` | `app/api/` |
| 运行环境 | Python 3.13.14 / Flask 3.1.3 / SQLAlchemy 2.1.9 | `evidence/week1/env/env_version.txt` |
| 过程证据 | 环境版本、Git 记录模板、打卡截图目录 | `evidence/week1/` |

## 2. 快速启动

```bash
# 1. 安装依赖（建议虚拟环境）
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt

# 2. 启动服务
python run.py
```

验证：

```bash
curl http://127.0.0.1:5000/health
curl http://127.0.0.1:5000/
curl http://127.0.0.1:5000/api/movies/list
```

- `/health` 返回 `status: ok`、`stage: week1-skeleton`、5 张表名。
- `/` 返回项目与阶段说明。
- 已设计的业务接口返回 **501**，这是第一周占位响应，表示“路径已登记、实现未开始”。

## 3. 接口清单（本周只登记路径）

| 分组 | 方法 | 路径 | 第二周实现内容 |
|------|------|------|----------------|
| 认证 | POST | `/api/auth/register` | 注册，密码哈希 |
| 认证 | POST | `/api/auth/login` | 登录，Session |
| 认证 | POST | `/api/auth/logout` | 登出 |
| 电影 | GET | `/api/movies/list` | 分页、类型筛选 |
| 电影 | GET | `/api/movies/detail/<id>` | 详情与标签 |
| 电影 | GET | `/api/movies/search?q=` | 标题搜索 |
| 评分 | POST | `/api/ratings/submit` | 新增评分 |
| 评分 | POST | `/api/ratings/update` | 覆盖更新 |
| 评分 | GET | `/api/ratings/me` | 我的评分 |
| 推荐 | GET | `/api/recommend/personalized?n=` | Top-N 推荐 |
| 推荐 | GET | `/api/recommend/popular?n=` | 热门兜底 |
| 推荐 | POST | `/api/recommend/feedback` | 推荐日志 |

## 4. 目录结构

```
MovieRec_week1_github/
├── app/
│   ├── api/            # 4 组接口蓝图（本周只登记路径，返回 501）
│   ├── __init__.py     # 应用工厂、健康检查
│   ├── extensions.py   # SQLAlchemy 实例
│   └── models.py       # 5 张表数据模型
├── data/               # SQLite 运行目录（.db 已忽略）
├── docs/week1/         # 第一章过程记录与上传回填说明
├── evidence/week1/     # 环境版本 / Git 记录模板 / 打卡截图目录
├── config.py
├── requirements.txt
└── run.py
```

## 5. 上传 GitHub 后必须做的一件事

过程记录册 `1.5 过程证据` 中的“提交次数与最新哈希”**不要凭空填写**。上传完成后执行：

```bash
git log --pretty=format:'%h | %ad | %s' --date=iso-strict
```

把真实输出覆盖到 `evidence/week1/env/git_log.txt`，并同步回填 Word 文档 `1.5` 的对应单元格。平台打卡截图由本人从实训平台截取后放入 `evidence/week1/checkin/`。详见 `docs/week1/上传与回填说明.md`。
