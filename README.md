# Python JSON Parser

![Language](https://img.shields.io/badge/language-Python-blue.svg)
![License](https://img.shields.io/badge/license-MIT-green.svg)

一个纯 Python 实现的 JSON 解析器与序列化库。

该项目是《编译原理》（龙书）的深度实践，旨在通过实现一个标准的 JSON Parser，展示 **词法分析 (DFA)**、**LL(1) 文法分析** 以及 **语法制导翻译 (SDT)** 的完整过程。

与直接调用 `json.loads` 不同，本项目从零构建了完整的编译前端流水线。

## ✨ 核心特性 (Features)

*   **手写 DFA 词法分析器**：
    *   不依赖正则表达式，完全基于有限状态自动机（Finite Automata）理论实现。
    *   支持 `String`, `Number`, `Boolean`, `Null` 等 Token 的精确识别。
    *   👉 **[查看 DFA 状态转移图](docs/myTokenizer.png)**
*   **严谨的 LL(1) 语法分析**：
    *   对 JSON 文法进行了教科书式的 **左递归消除** 和 **左公因子提取**。
    *   实现了基于预测分析表的递归下降分析器。
    *   👉 **[查看 LL(1) 预测分析表](docs/ParserTable.md)**
*   **即时语义动作 (On-the-fly SDT)**：
    *   **核心设计选择**：本项目采用了龙书提到的**无 AST 方案**。
    *   在解析过程中直接执行语义动作，将 JSON 文本流直接转换为 Python 原生对象 (`dict`, `list`, 等)。
    *   这与我的 [C++ ExprCalculate](https://github.com/your-username/cpp-expr-eval) 项目（专注于构建 AST）形成了对比实践。
*   **双向支持**：不仅支持反序列化（Parse），还实现了序列化（Dump）功能。

## 🛠️ 技术深度 (Technical Depth)

### 1. 语法制导翻译 (Syntax-Directed Translation)

这是本项目的核心亮点。与构建 AST 树不同，本项目在解析阶段直接执行语义动作，这在处理 JSON 这种数据交换格式时效率更高。

例如，在处理 `Object` 产生式时：
```python
# Object -> { KeyValues } {Object.s = dict(KeyValues.s)}
if self.lookahead.type == "{":
    self.Match("{")
    KeyValues_s = self.KeyValues() # 递归获取子节点属性
    self.Match("}")
    # 语义动作：直接构建字典
    return dict(KeyValues_s)
```

### 2. 文法转换 (Grammar Transformation)

为了满足 LL(1) 无回溯分析的要求，原始 JSON 文法被重写。

**原始文法 (含左递归):**
```text
NeKeyValues -> NeKeyValues , KeyValue | KeyValue
```

**消除左递归后:**
```text
NeKeyValues -> KeyValue RestKeyValues
RestKeyValues -> , KeyValue RestKeyValues | ε
```

### 3. 词法状态机

词法分析器是一个完整实现的状态机，能够高效处理状态转移，而非简单的字符串切割。

## 🚀 快速开始 (Quick Start)

### 反序列化 (Parsing)

```python
from src.parser import Parser

json_str = '{"name": "Expr", "value": 42, "list": [1, 2, 3]}'
parser = Parser(json_str)
result = parser.parse()

print(result) 
# Output: {'name': 'Expr', 'value': 42, 'list': [1, 2, 3]}
print(type(result)) 
# Output: <class 'dict'>
```

### 序列化 (Dumping)

```python
from src.myJsonDump import Start

data = {"valid": True, "count": 100}
json_str = Start(data)

print(json_str)
# Output: {"valid": true, "count": 100}
```

## 📂 项目结构

```text
.
├── docs
│   ├── ParserTable.md   # LL(1) 预测分析表
│   └── myTokenizer.png  # DFA 状态转移图
├── src
│   ├── parser.py        # 语法分析与 SDT 实现
│   ├── tokenizer.py     # DFA 词法分析器
│   ├── myJsonDump.py    # 序列化实现
│   └── main.py          # 测试入口
└── test.json            # 测试样例
```

## License

MIT License


