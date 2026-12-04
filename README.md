# MovieRec - 基于协同过滤的电影个性化推荐系统

一个完整的电影推荐 Web 应用：Flask REST API + NumPy 自研协同过滤算法 + Vue 3 单页前端 + SQLite 数据存储。

## 功能特性

- **用户系统**：注册 / 登录 / 登出，Session 鉴权，密码使用 werkzeug 安全哈希
- **电影浏览**：分页列表、标题搜索、类型筛选、电影详情
- **评分交互**：1—5 星评分，新增或修改，实时更新电影均分
- **个性化推荐**：UserCF + ItemCF 混合推荐，附带可解释性说明
- **冷启动兜底**：评分充足走混合算法，评分数不足走 ItemCF+热门融合，零评分返回全局热门
- **缓存加速**：相似度矩阵优先缓存到 Redis，不可用时自动降级为内存缓存
- **离线评估**：Precision@K / Recall@K / RMSE 指标脚本

## 技术栈

| 层次 | 技术 |
|------|------|
| 后端 | Python 3 + Flask 2.3 + Flask-SQLAlchemy |
| 算法 | NumPy 向量化的余弦相似度、UserCF、ItemCF、混合推荐 |
| 前端 | Vue 3 (CDN) 单页应用 |
| 存储 | SQLite（开发）/ MySQL（生产可选） |
| 缓存 | Redis（可选，降级内存缓存） |
| 部署 | Gunicorn + Nginx + Docker Compose |

## 快速启动

```bash
# 1. 安装依赖
pip install -r requirements.txt

# 2. 生成示例数据（1000 用户 / 1000 电影 / 约 5.6 万评分）
python scripts/generate_data.py

# 3. 初始化数据库
PYTHONPATH=. python scripts/init_db.py

# 4. 启动服务
python run.py
```

浏览器打开 <http://127.0.0.1:5000>，演示账号 `user1` ~ `user1000`，密码统一 `123456`。

## 算法说明

评分矩阵 `R[u][i]` 缺失值填 0，另用 mask 记录真实评分位置，避免缺失评分被当作 0 分参与相似度计算。

- **相似度**：余弦相似度 + shrinkage 平滑 `sim = cos * co/(co+λ)`，共同评分数低于阈值（默认 3）时置 0
- **UserCF**：`pred(u,i) = mean(u) + Σ sim(u,v)·(r(v,i) - mean(v)) / Σ|sim(u,v)|`
- **ItemCF**：对用户已评分电影的相似物品加权求和
- **混合**：`pred = α·UserCF + (1-α)·ItemCF`，α 默认 0.5
- **冷启动三级兜底**：混合推荐 → ItemCF+热门 → 全局热门

所有相似度矩阵离线预计算并缓存，评分变更后触发失效重建。

## 项目结构

```
MovieRec/
├── app/
│   ├── algorithms/     # 相似度、UserCF、ItemCF、混合推荐
│   ├── api/            # REST API 蓝图（认证/电影/评分/推荐）
│   ├── services/       # 缓存层、推荐服务
│   ├── models.py       # 数据模型
│   └── static/         # Vue 3 前端
├── scripts/            # 数据生成、DB 初始化、离线评估
├── tests/              # 算法与 API 测试
├── deploy/             # Docker / Nginx 部署配置
└── config.py           # 环境配置
```

## 运行测试

```bash
PYTHONPATH=. python -m pytest tests/ -v
```

## Docker 部署

```bash
cd deploy
docker compose up -d --build
```
