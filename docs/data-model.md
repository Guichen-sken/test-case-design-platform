# 数据模型

## requirements（需求）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | Integer | 主键 |
| title | String(200) | 需求标题 |
| description | Text | 需求描述 |
| source | String(100) | 来源（默认手动录入） |
| created_at / updated_at | DateTime | 创建/更新时间 |

关系：一个需求下有多个 `modules`、`rules`、`cases`。

## modules（功能模块）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | Integer | 主键 |
| requirement_id | FK | 所属需求 |
| name | String(200) | 模块名称，如：注册表单 |
| description | Text | 模块说明 |
| sort_order | Integer | 排序 |

关系：一个模块下有多个 `fields`。

## fields（字段）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | Integer | 主键 |
| module_id | FK | 所属模块 |
| name | String(200) | 字段名，如：用户名 |
| field_type | String(50) | 类型：文本/数字/整数/小数/日期/日期时间/布尔/枚举/邮箱/手机号/密码/长文本 |
| required | Boolean | 是否必填 |
| min_value | Float | 最小值 / 最短长度 |
| max_value | Float | 最大值 / 最大长度 |
| enum_values | Text(JSON) | 枚举选项（JSON 数组） |
| placeholder | String(200) | 占位提示 |
| description | Text | 字段说明/校验规则 |
| sort_order | Integer | 排序 |

## rules（业务规则）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | Integer | 主键 |
| requirement_id | FK | 所属需求 |
| content | Text | 规则描述，如：密码至少 8 位且含字母数字 |
| created_at | DateTime | 创建时间 |

## test_cases（测试用例）

| 字段 | 类型 | 说明 |
| --- | --- | --- |
| id | Integer | 主键 |
| requirement_id | FK | 所属需求 |
| category | String(30) | 分类：positive/reverse/divergent/boundary/exception |
| title | String(200) | 用例标题 |
| preconditions | Text | 前置条件 |
| steps | Text | 执行步骤 |
| expected_result | Text | 预期结果 |
| priority | String(20) | 优先级 P1/P2/P3 |
| source | String(50) | 来源：规则引擎/手动创建/LLM |
| created_at / updated_at | DateTime | 创建/更新时间 |

## 用例分类（Category）

| 值 | 含义 | 覆盖目标 |
| --- | --- | --- |
| positive | 正向场景 | 主流程、关键字段合法输入 |
| reverse | 反向场景 | 违反规则、格式错误、必填缺失、越界 |
| divergent | 发散场景 | 枚举各值、布尔分支、组合、重复提交 |
| boundary | 边界场景 | 临界值、极值、长度边界、日期极端 |
| exception | 异常场景 | 注入攻击、超长轰炸、连点、并发、中断、畸形输入 |
