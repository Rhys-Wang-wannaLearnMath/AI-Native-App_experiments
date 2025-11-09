# Ground Truth 使用指南

## 📋 概述

已成功为60个测试用例生成ground truth JSON文件。

## ✅ 生成结果

- **总文件数**: 60个
- **格式**: JSON
- **内容**: PyMarkdown原始验证结果

## 📊 Ground Truth vs 系统输出对比

### 格式差异

**Ground Truth格式** (PyMarkdown原始输出):
```json
{
  "issues": [
    {
      "line": 1,
      "column": 1,
      "description": "Headings should be surrounded by blank lines.",
      "severity": "error",
      "rule_id": "MD022",
      "rule_name": "blanks-around-headings,blanks-around-headers"
    }
  ],
  "summary": "Found 10 issues: all blanks-around-headings violations."
}
```

**系统输出格式** (Agent处理后):
```json
{
  "issues": [
    {
      "line": 1,
      "column": 1,
      "description": "Heading should be surrounded by blank lines.",
      "severity": "error"
    }
  ],
  "summary": "Multiple headings are missing required blank lines around them, violating MD022."
}
```

### 主要差异

| 特性 | Ground Truth | 系统输出 | 说明 |
|------|-------------|---------|------|
| **rule_id** | ✅ 包含 | ❌ 缺失 | Agent简化了输出 |
| **rule_name** | ✅ 包含 | ❌ 缺失 | Agent简化了输出 |
| **description** | 原始文本 | LLM改写 | 措辞可能不同 |
| **summary** | 结构化统计 | 自然语言 | LLM生成的摘要 |
| **问题数量** | 可能更多 | 可能合并 | PyMarkdown可能重复报告同一行的前后问题 |

## 🎯 Ground Truth 用途

### 1. **PyMarkdown行为基准**
Ground truth代表PyMarkdown库的原始行为，用于：
- 验证工具调用是否正确
- 确保底层验证引擎正常工作
- 作为最小可接受标准

### 2. **Agent输出评估**
对比系统输出与ground truth可以：
- 评估Agent的信息提取准确性
- 检查是否漏检问题
- 验证问题定位的准确性（行号、列号）

### 3. **回归测试**
确保代码更新不影响核心功能：
- PyMarkdown版本升级后对比
- 工具代码修改后验证
- Agent prompt调整后测试

## 🔧 使用方法

### 自动对比
使用提供的对比脚本：
```bash
uv run python compare_with_ground_truth.py
```

### 手动对比
1. 运行单个测试：
   ```bash
   uv run src/markdown_validator/main.py test_cases/01_headings.md
   ```

2. 查看结果：
   ```bash
   cat test_results/<timestamp>_01_headings/validation_result.json
   ```

3. 对比ground truth：
   ```bash
   cat ground_truth/01_headings.json
   ```

### 评估标准

**严格匹配**（不推荐）：
- 要求JSON完全相同
- Agent的自然语言改写会导致失败
- 仅适用于验证工具层

**核心信息匹配**（推荐）：
- 对比行号、列号、规则类型
- 允许描述文字差异
- 评估问题检出率
- 计算Precision、Recall、F1

## 📈 质量指标

### 推荐的评估指标

1. **问题定位准确率**
   - 行号是否准确
   - 列号是否准确
   
2. **问题检出率 (Recall)**
   - 检出的问题数 / Ground truth问题数
   - 目标: ≥ 95%

3. **误报率 (False Positive)**
   - 误报问题数 / 总报告问题数
   - 目标: ≤ 5%

4. **规则覆盖度**
   - 检出的规则类型 / Ground truth规则类型
   - 目标: 100%

## ⚠️ 注意事项

### 1. Ground Truth的局限性

- **PyMarkdown本身可能有bug**: 某些复杂嵌套结构会触发异常
- **规则配置依赖**: 默认配置下的结果，配置变化会影响结果
- **不是"绝对真理"**: 仅代表PyMarkdown的判断

### 2. Agent输出的特点

- **智能简化**: Agent会合并相似问题
- **自然语言**: 描述更易读但不精确
- **上下文感知**: 可能基于文档整体给出建议

### 3. 对比时的考虑

- 不应期望100%字符串匹配
- 关注核心信息（行号、规则类型）
- 允许合理的语义等价
- Agent的增值在于更好的用户体验，而非机械复制

## 🔄 维护

### 何时更新Ground Truth

1. PyMarkdown版本升级
2. 添加新测试用例
3. 修改测试用例内容
4. 规则配置变更

### 更新命令
```bash
uv run python generate_ground_truth.py
```

## 📚 相关资源

- [PyMarkdown文档](https://github.com/jackdewinter/pymarkdown)
- [Markdown规则参考](https://github.com/DavidAnson/markdownlint/blob/main/doc/Rules.md)
- 项目README: `../README-zh.md`
