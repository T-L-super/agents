# BestieU RAG 问答系统

基于 BestieU 帮助文档的智能问答服务，采用混合检索策略（BM25 + 向量检索）和 RAG 技术构建。

## 功能特性

- **混合检索**: 结合 BM25 关键词检索与向量语义检索，使用 RRF (Reciprocal Rank Fusion) 融合结果
- **多级缓存**: Embedding 缓存、检索缓存、答案缓存，显著提升响应速度
- **流式响应**: 支持 SSE (Server-Sent Events) 流式输出，实时返回答案
- **上下文管理**: 支持对话历史，实现多轮问答
- **意图检测**: 智能判断用户输入是否需要回复
- **查询改写**: 自动优化用户查询，提升检索效果
- **链接扩展**: 自动补充相关文档链接
- **RAGAS 评估**: 支持 RAG 系统效果评估

## 效果展示

**智能问答**：用户提问后，系统基于知识库生成结构化的 Markdown 回答，支持流式输出，实时展示解答步骤。

![智能问答](docs/images/demo_qa_answer.png)

**回答内容**：答案自动渲染为标题、列表、加粗等格式，并附带相关帮助文档的原文链接，方便用户深入查看。

![回答内容与链接](docs/images/demo_answer_links.png)

**来源文档**：每条回答可展开查看命中的来源文档，标注检索来源（`hybrid` / `bm25` / `vector`）、相关度得分及关联截图，答案可溯源。

![来源文档](docs/images/demo_sources.png)

## 技术栈

- **Web 框架**: FastAPI + Uvicorn
- **LLM 框架**: LangChain
- **向量数据库**: ChromaDB
- **关键词检索**: BM25 (rank-bm25) + jieba 分词
- **Embedding**: OpenAI / DashScope API
- **评估**: RAGAS

## 项目结构

```
rag-demo-bestieU/
├── app/
│   ├── api/
│   │   └── routes.py          # API 路由
│   ├── cache/
│   │   └── cache_manager.py   # 缓存管理
│   ├── core/
│   │   ├── embeddings.py      # Embedding 模型
│   │   ├── retriever.py       # 混合检索器
│   │   ├── generator.py       # 答案生成
│   │   ├── context_manager.py # 上下文管理
│   │   ├── intent_detector.py # 意图检测
│   │   ├── query_rewriter.py  # 查询改写
│   │   └── reranker.py        # LLM 精排
│   │   └── link_expander.py   # 链接扩展
│   ├── evaluation/
│   │   └── ragas_eval.py      # RAGAS 评估
│   ├── models/
│   │   └── schemas.py         # 数据模型
│   ├── static/
│   │   └── index.html         # 前端页面
│   ├── utils/
│   │   └── logger.py          # 日志工具
│   ├── config.py              # 配置管理
│   └── main.py                # 应用入口
├── data/
│   ├── chroma_db/             # ChromaDB 向量数据库
│   ├── index/
│   │   ├── bm25_index.pkl     # BM25 索引
│   │   └── chunk_metadata.json # 文档元数据
│   ├── enriched/              # 增强后的文档
│   ├── chunks/                # 分块后的文档
│   └── final/                 # 最终处理后的文档
├── scripts/
│   ├── build_vectordb.py      # 构建向量数据库
│   └── run_eval.py            # 运行评估
├── requirements.txt           # 依赖列表
├── .env.example               # 配置示例
└── README.md                  # 项目说明
```

## 快速开始

### 1. 安装依赖

```bash
pip install -r requirements.txt
```

### 2. 配置环境变量

复制 `.env.example` 为 `.env` 并填写配置：

```bash
cp .env.example .env
```

编辑 `.env` 文件，填入你的 API Key：

```env
# LLM 配置
LLM_PROVIDER=deepseek
LLM_MODEL=deepseek-chat
LLM_API_KEY=your-api-key-here
LLM_BASE_URL=https://api.deepseek.com
LLM_TEMPERATURE=0.3

# Embedding 配置
EMBEDDING_PROVIDER=openai
EMBEDDING_MODEL=text-embedding-3-small
EMBEDDING_API_KEY=your-api-key-here
EMBEDDING_BASE_URL=https://api.openai.com/v1

# 向量数据库
VECTOR_DB=chroma
CHROMA_PATH=./data/chroma_db

# 检索配置
RETRIEVAL_TOP_K=5
RRF_K=60

# 缓存配置
CACHE_TTL=3600
CACHE_MAX_SIZE=1000

# 数据路径
DATA_DIR=./data
```

### 3. 启动服务

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080
```

或使用热重载模式：

```bash
uvicorn app.main:app --host 0.0.0.0 --port 8080 --reload
```

### 4. 访问服务

- 前端界面: http://localhost:8080/static/index.html
- API 文档: http://localhost:8080/docs
- 健康检查: http://localhost:8080/api/health

## API 接口

### 问答接口

**POST /api/query**

请求体：
```json
{
  "question": "如何使用 BestieU？",
  "top_k": 5,
  "use_cache": true,
  "include_sources": true,
  "session_id": "optional-session-id",
  "check_intent": false
}
```

响应：
```json
{
  "answer": "BestieU 是一个...",
  "sources": [
    {
      "chunk_id": "xxx",
      "title": "文档标题",
      "content": "文档内容片段",
      "score": 0.95,
      "source": "hybrid"
    }
  ],
  "cached": false,
  "latency_ms": 1234,
  "need_reply": true,
  "context_used": false
}
```

### 流式问答接口

**POST /api/query/stream**

返回 SSE 格式的流式数据：
- `event: token` - 答案片段
- `event: sources` - 来源文档
- `event: done` - 完成信号

### 健康检查

**GET /api/health**

响应：
```json
{
  "status": "ok",
  "version": "0.1.0"
}
```

### 缓存统计

**GET /api/cache/stats**

### RAG 评估

**POST /api/evaluate**

## 数据准备

### 构建向量数据库

```bash
python scripts/build_vectordb.py
```

这将：
1. 加载 `data/enriched/` 目录下的文档
2. 对文档进行分块处理
3. 生成 Embedding 并存入 ChromaDB
4. 构建 BM25 索引

## 配置说明

### LLM 配置

支持多种 LLM 提供商：
- `deepseek`: DeepSeek API
- `openai`: OpenAI API
- 其他兼容 OpenAI 接口的服务

### Embedding 配置

默认使用 OpenAI Embedding，也支持 DashScope (千问) Embedding：

```env
EMBEDDING_PROVIDER=qwen
EMBEDDING_MODEL=text-embedding-v3
EMBEDDING_API_KEY=your-dashscope-api-key
EMBEDDING_BASE_URL=https://dashscope.aliyuncs.com/compatible-mode/v1
```

### 检索配置

- `RETRIEVAL_TOP_K`: 检索返回的文档数量
- `RRF_K`: RRF 融合参数，默认 60

## 开发指南

### 添加新的检索源

在 `app/core/retriever.py` 中扩展 `HybridRetriever` 类。

### 自定义 Prompt

在 `app/core/generator.py` 中修改 Prompt 模板。

### 扩展评估指标

在 `app/evaluation/ragas_eval.py` 中添加自定义评估指标。

## 许可证

MIT License

## 联系方式

如有问题或建议，请提交 Issue。