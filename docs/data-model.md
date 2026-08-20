# 数据模型

## requirements

用于保存需求信息。

字段：

- `id`
- `title`
- `description`
- `source`
- `created_at`
- `updated_at`

## test_cases

用于保存测试用例信息。

字段：

- `id`
- `requirement_id`
- `title`
- `preconditions`
- `steps`
- `expected_result`
- `priority`
- `source`
- `created_at`
- `updated_at`

## 关系

- 一个需求可以对应多个测试用例
- 一个测试用例只属于一个需求
