# SQL Assistant Orchestrator

## 概述

SQL Assistant的编排器，负责协调三个A2A服务器来完成完整的SQL查询工作流。

## 架构

本编排器采用**纯A2A架构**，通过HTTP/JSONRPC 2.0与独立的A2A服务器通信：

```
User Query
    ↓
Orchestrator (本模块)
    ↓
    ├─→ SQL Generation Server (10001)     → 生成和审查SQL
    ├─→ Compliance Checker Server (10002)  → 安全合规检查
    └─→ Result Interpreter Server (10003)  → 结果解释
```

## 工作流程

1. **SQL生成阶段**
   - 接收自然语言查询
   - 调用SQL Generation Server
   - 获取经过审查的SQL查询

2. **合规检查阶段**
   - 将SQL查询发送到Compliance Checker Server
   - 检查安全和合规问题
   - 获取合规报告

3. **执行和解释阶段**
   - 在本地数据库执行SQL
   - 将结果发送到Result Interpreter Server
   - 获取业务友好的解释

## 使用方法

### 基本使用

```python
from orchestrator import run_complete_workflow

result = run_complete_workflow(
    db_path="path/to/database.sqlite",
    user_input="Show me the top 10 customers by revenue"
)

print(result['reviewed_sql'])
print(result['compliance_report'])
print(result['interpretation'])
```

### 高级选项

```python
result = run_complete_workflow(
    db_path="path/to/database.sqlite",
    user_input="Your query here",
    result_folder="./results",  # 保存执行日志
    question_metadata={          # 问题元数据
        "difficulty": "medium",
        "category": "aggregation"
    }
)
```

## 环境配置

在`.env`文件中配置A2A服务器地址：

```bash
# A2A Server URLs
SQL_GENERATION_A2A_URL=http://localhost:10001
COMPLIANCE_CHECKER_A2A_URL=http://localhost:10002
RESULT_INTERPRETER_A2A_URL=http://localhost:10003

# Retry configuration
MAX_CREW_RETRIES=2

# Langfuse (可选)
LANGFUSE_SECRET_KEY=your-secret-key
LANGFUSE_PUBLIC_KEY=your-public-key
LANGFUSE_HOST=http://localhost:3000
```

## 返回数据格式

```python
{
    "reviewed_sql": "SELECT ...",           # 审查后的SQL查询
    "compliance_report": "...",             # 合规检查报告
    "query_result": "...",                  # 查询执行结果
    "interpretation": {                     # 结果解释
        "title": "...",
        "summary": "...",
        "insights": "...",
        "recommendations": "..."
    },
    "mode": "success",                      # 执行模式
    "trace_id": "...",                      # 追踪ID
    "metadata": {...}                       # 元数据
}
```

## 错误处理

编排器实现了自动重试机制：
- 网络错误自动重试（最多2次）
- 详细的错误日志记录
- Langfuse集成的完整追踪

## 前置条件

运行orchestrator前，必须先启动所有A2A服务器：

```bash
# 使用脚本启动（推荐）
./start_a2a_servers.sh

# 或手动启动
uv run a2a_sql_generation       # 终端1
uv run a2a_compliance_checker   # 终端2
uv run a2a_result_interpreter   # 终端3
uv run mcp_server               # 终端4
```

## 测试

```bash
# 测试完整工作流
uv run python test_a2a.py

# 使用命令行运行
python src/orchestrator/orchestrator.py
```

## 与原版orchestrator的区别

| 特性 | 原版 | A2A版本（当前） |
|------|------|----------------|
| 架构 | 单进程，直接调用 | 分布式，HTTP通信 |
| 部署 | 单机 | 可跨机器部署 |
| 扩展性 | 有限 | 可水平扩展 |
| 调试 | 困难 | 每个服务独立调试 |
| 依赖 | 紧耦合 | 松耦合 |

## 文件说明

- `orchestrator.py` - 主编排逻辑（A2A版本）
- `__init__.py` - 包导出

## 相关文档

- `../../ARCHITECTURE.md` - 完整架构说明
- `../../A2A_USAGE.md` - A2A使用指南
- `../../README_A2A.md` - 项目总览

---

**版本**: 1.0.0  
**更新**: 2025-10-28
