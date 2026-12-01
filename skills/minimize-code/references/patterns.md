# 模式与反例

先检查能否缩短整个实现，再处理局部分支。删除依据来自当前项目的需求、契约和数据流。

## 整体结构

| 结构 | 更少代码的方向 | 必须核实 |
| --- | --- | --- |
| 固定用途的工厂、实例和转发链 | 合并为直接完成任务的函数 | 没有其他支持实现、独立状态或公开扩展契约 |
| 重复保存集合及其数量、完成标志等 | 从已有数据推导，删除初始化和同步代码 | 不承担历史快照、缓存或独立业务状态 |
| 多处重复算法和转换 | 直接复用已有能力，或抽取真正共用部分 | 加上辅助函数和所有调用后总代码更少 |
| 手写语言或标准库已有的操作 | 用对应操作替换整段流程 | 错误、求值、顺序、精度及性能满足原要求 |
| 为未来用途增加配置、注册器和策略层 | 删除当前需求不需要的能力及其参数传递 | 已确认支持范围，不把当前未调用视为无用途的充分证据 |

例如，仅支持字符串数组去除首尾空格，且只有 `normalizeNames` 是公开入口时：

```javascript
const createMapper = transform => ({
  run: values => values.map(transform),
});
const trim = value => value.trim();
const mapper = createMapper(trim);
export const normalizeNames = names => mapper.run(names);
```

直接表达整个功能：

```javascript
export const normalizeNames = names =>
  names.map(name => name.trim());
```

工厂 → 实例 → 转发 → 遍历，简化为函数 → 遍历。统计删掉的工厂及其调用；不要另建一个工具文件收纳同样的结构。

## 局部语义反例目录

1. 局部构造已经保证结果
2. 默认值在多个内部层重复出现
3. 空集合与合法零值
4. 相同分支仍可能有副作用
5. 吞异常和原样抛出要分别处理
6. 旧兼容与能力探测
7. 状态变化后的检查
8. 包装并不总是多余
9. 不可达代码的静态作用

## 1. 局部构造已经保证结果

```python
def enabled_names(records):
    names = [record.name for record in records if record.enabled]
    if names is None:
        return []
    if not isinstance(names, list):
        return []
    if len(names) == 0:
        return []
    return names
```

在标准内置类型未被重绑定、局部列表没有被暴露的条件下，简化为：

```python
def enabled_names(records):
    return [record.name for record in records if record.enabled]
```

不要把这个结论迁移到仅有 `list[...]` 注解的外部实参；注解本身没有完成解析和验证。

## 2. 默认值在多个内部层重复出现

```typescript
// 既有边界已将外部数据解析为 items 必为数组的独立内部对象。
function total(order: NormalizedOrder): number {
  return (order?.items ?? []).reduce(
    (sum, item) => sum + (item?.price ?? 0),
    0,
  );
}
```

只有当所有受支持调用路径都经过该边界，`order/items/item/price` 的实际值受到保证，且期间没有破坏这些保证的变化时，才能简化为：

```typescript
function total(order: NormalizedOrder): number {
  return order.items.reduce((sum, item) => sum + item.price, 0);
}
```

保留边界对未知输入的验证。`JSON.parse(text) as NormalizedOrder` 不是验证；接口声明也不能证明网络数据符合它。

## 3. 空集合与合法零值

```python
# 若 rows 已是一个普通列表，且循环不会重绑定 rows，则这个条件多余。
if len(rows) > 0:
    for row in rows:
        consume(row)
```

直接循环即可。不要把 `if rows is not None` 同样删除，除非已证明 `None` 不在这里的支持状态中。

`limit = supplied_limit or 20` 会把 `0` 当成缺失；`suppliedLimit || 20` 还会合并其他假值。若 `0` 表示禁用，它可能是错误的默认逻辑，而非可机械去掉的冗余。遵循既有产品语义，必要时改为明确缺失判断。也不要把 `??` 和 `||` 随意互换。

## 4. 相同分支仍可能有副作用

```python
if record_probe():
    return cached_result
else:
    return cached_result
```

若 `record_probe()` 必须记录一次请求且返回普通布尔值，保留调用再返回即可。若返回值可能有自定义真值转换行为，还须保留该求值，例如 `bool(record_probe())`。不要只保留返回语句。若条件是纯局部布尔值且访问无副作用，可直接删除整个条件。

同样检查 Python 属性/真值协议、JavaScript getter/proxy、C# 属性 getter 与重载运算符。不要为每个普通变量臆造风险；仅在相关对象语义成立时进一步调查。

## 5. 吞异常和原样抛出要分别处理

```python
try:
    return load_required_config(path)
except Exception:
    return {}
```

若契约要求配置必须加载成功，空字典会掩盖故障，应按已有错误策略传播或转换异常，并明确这是错误路径变化。若项目支持配置缺失时使用默认配置，则保留该能力，可只捕获允许恢复的具体异常。不能仅凭 `except Exception` 就删除故障隔离、事务回滚、资源释放或有效降级。

```python
try:
    return compute()
except Exception:
    raise
```

无其他作用时可直接返回 `compute()`。不要把 `finally`、上下文管理器、错误记录、重试或异常翻译一起删掉；有额外行为的捕获不属于这个例子。

## 6. 旧兼容与能力探测

```python
if hasattr(engine, "run"):
    return engine.run(job)
return engine.execute(job)
```

当创建路径只使用已锁定且保证 `run` 的内部实现，并且支持矩阵不包含旧实现时，可直接调用 `run`。如果 `engine` 是插件接口、可选依赖或公共 SDK 输入，能力探测可能承担真实兼容工作。

查找不到静态调用不等于没有调用；同时考虑路由注册、反射、配置引用、序列化字段、旧存档和外部消费者。不要凭一个测试场景移除其他支持平台。

## 7. 状态变化后的检查

```typescript
if (state.active) {
  await refresh();
  if (state.active) {
    render();
  }
}
```

检查 `refresh` 以及并发任务是否会改变 `state.active`。第二次读取可能是必要的。类似地，文件存在检查不能保证稍后打开成功；不能因此删除真正处理打开失败的代码。

```csharp
// target 为 UnityEngine.Object 派生对象，协程等待期间可能已被销毁。
if (target == null) yield break;
yield return wait;
if (target == null) yield break;
Use(target);
```

不要只凭首次判断或 C# 非空标注删除后续检查，也不要把 Unity 对象的 `== null` 机械替换成 `is null` 或 `?.`。检查实际对象生命周期与引擎的空值语义；一般 C# 引用也可能受事件、异步或释放流程影响。

## 8. 包装并不总是多余

```python
def run_job(job):
    return engine.run(job)
```

若是仅供内部使用、没有额外语义且不承担稳定接口的无效转发，可内联并删除。若是公共 API、插件入口、资源作用域、稳定替换点或必要的测试接口，则保留。不要为了减少一个函数把重复逻辑散布到多个调用者。

## 9. 不可达代码的静态作用

Python 函数中出现 `yield` 会影响其生成器身份，即使它在不可达分支中；赋值会影响局部作用域。TypeScript 的穷尽性检查也可能保护将来新增的联合类型分支。先保留这些契约，再决定能否简化表示；不要只看代码是否在一次运行中执行。

## 语言语义参考

- [TypeScript 类型断言](https://www.typescriptlang.org/docs/handbook/2/everyday-types.html#type-assertions)
- [Unity 对象相等比较](https://docs.unity3d.com/6000.0/Documentation/ScriptReference/Object-operator_eq.html)
- [Python 语句、断言与 yield](https://docs.python.org/3.12/reference/simple_stmts.html)
