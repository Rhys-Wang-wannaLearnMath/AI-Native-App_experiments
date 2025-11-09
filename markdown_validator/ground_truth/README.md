# Ground Truth 数据集

本目录包含所有测试用例的预期验证结果（ground truth），用于验证系统的准确性。

## 📁 文件结构

每个测试用例对应一个JSON文件，文件名与`test_cases/`中的测试文件匹配：
```
test_cases/01_headings.md  →  ground_truth/01_headings.json
test_cases/02_horizontal_rules.md  →  ground_truth/02_horizontal_rules.json
...
```

## 📄 JSON 格式

每个ground truth文件包含：

```json
{
  "issues": [
    {
      "line": 行号(整数),
      "column": 列号(整数),
      "description": "问题描述",
      "severity": "error",
      "rule_id": "规则ID (如 MD022)",
      "rule_name": "规则名称"
    }
  ],
  "summary": "整体摘要"
}
```

### 字段说明

- **issues**: 问题列表
  - `line`: 问题所在行号
  - `column`: 问题所在列号
  - `description`: 问题的详细描述
  - `severity`: 严重程度（通常为 "error"）
  - `rule_id`: PyMarkdown规则ID（如 MD022, MD041）
  - `rule_name`: 规则的完整名称

- **summary**: 问题的总结性描述
  - 无问题时：`"No markdown validation issues found."`
  - 单个问题：`"Found 1 issue: [规则名] violation."`
  - 多个问题：`"Found N issues: X rule1, Y rule2."`

## 🔧 生成方式

Ground truth文件由`generate_ground_truth.py`脚本自动生成：

```bash
uv run python generate_ground_truth.py
```

该脚本使用PyMarkdownApi直接扫描测试文件，确保ground truth的准确性。

## 📊 统计信息

- **总文件数**: 60个
- **测试覆盖范围**: 
  - 基础Markdown语法（标题、列表、代码块等）
  - 复杂嵌套结构
  - 综合测试用例
  - 真实世界文档示例

## 🎯 用途

1. **单元测试**: 比对系统输出与ground truth
2. **性能评估**: 计算准确率、召回率等指标
3. **回归测试**: 确保代码更新不破坏现有功能
4. **持续集成**: 自动化验证流程

## ⚠️ 注意事项

- Ground truth基于PyMarkdown的默认规则配置
- 某些复杂的嵌套结构可能触发PyMarkdown的bug（已在生成过程中处理）
- 如果更新测试用例，需要重新生成对应的ground truth

## 🔄 更新流程

当测试用例更新时：

1. 修改或添加测试文件到`test_cases/`
2. 运行生成脚本：`uv run python generate_ground_truth.py`
3. 验证生成的ground truth文件
4. 提交更新

## 📖 相关文件

- `../test_cases/`: 测试用例源文件
- `../generate_ground_truth.py`: Ground truth生成脚本
- `../test.py`: 批量测试脚本
