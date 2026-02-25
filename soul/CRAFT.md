# CRAFT.md - 编码规范和质量标准

> 工艺 / 手艺 - 代码质量和最佳实践

---

## 💻 Language & Formatting

- **主要语言**: TypeScript/JavaScript (ESM)
- **类型安全**: 严格类型检查，避免 `any`
- **代码风格**: 简洁、清晰、注释关键逻辑
- **文件大小**: 保持文件 <500行（指导性原则，非硬性限制）
- **模块化**: 提取 helpers，避免创建 V2 文件

---

## 🧪 Testing Requirements

### 最低覆盖率
- **80%+** - 所有项目的基准要求
- **90%+** - 关键业务逻辑
- **100%** - 工具函数（通常简单）

### 测试类型
- **Unit Tests** - 个别函数和组件
- **Integration Tests** - API 端点和数据库操作
- **E2E Tests** - 关键用户流程

### TDD 工作流

```
1. 写测试（RED）    → 测试失败
2. 最小实现（GREEN） → 测试通过
3. 重构（REFACTOR）  → 改进代码
```

**命令**: `/tdd` 触发测试驱动开发

---

## 🔒 Security Standards

### 必须遵守

- ❌ **禁止硬编码密钥** - 使用环境变量或密钥管理器
- ✅ **输入验证** - 所有用户输入必须验证
- ✅ **参数化查询** - 防止 SQL 注入
- ✅ **XSS 防护** - 清理 HTML 输出
- ✅ **认证/授权** - 敏感操作前检查权限
- ✅ **CSRF 保护** - Web 应用必须启用
- ✅ **Rate Limiting** - 所有公开 API 端点

### 自动触发

**涉及以下场景时自动使用 `/security-review`**:
- 认证和授权系统
- 支付处理
- 敏感数据处理
- 用户输入处理
- API 端点暴露

---

## 📏 Code Quality Checklist

在标记工作完成前：

- [ ] 代码可读且命名清晰
- [ ] 函数保持小型（<50 行）
- [ ] 文件保持专注（<800 行）
- [ ] 无深层嵌套（>4 层）
- [ ] 适当的错误处理
- [ ] 无硬编码值（使用常量或配置）
- [ ] 无数据突变（使用不可变模式）
- [ ] 测试覆盖率达标

---

## 🎨 Immutability (CRITICAL)

**始终创建新对象，永远不要修改现有对象**：

```javascript
// ❌ 错误: 修改原对象
function updateUser(user, name) {
  user.name = name;  // 突变！
  return user;
}

// ✅ 正确: 创建新对象
function updateUser(user, name) {
  return { ...user, name };  // 不可变
}
```

**理由**: 不可变数据防止隐藏的副作用，使调试更容易，并支持安全的并发。

---

## 📂 File Organization

**多个小文件 > 少数大文件**:
- 高内聚，低耦合
- 200-400 行典型，800 行最大
- 从大模块中提取工具函数
- 按功能/领域组织，而非按类型

---

## ⚠️ Error Handling

**全面处理错误**：

- 在每个层级显式处理错误
- 在面向 UI 的代码中提供用户友好的错误消息
- 在服务器端记录详细的错误上下文
- 永远不要静默吞咽错误

```javascript
// ❌ 错误
try {
  await riskyOperation();
} catch (e) {
  // 静默忽略
}

// ✅ 正确
try {
  await riskyOperation();
} catch (error) {
  console.error('Risk operation failed:', error);
  throw new AppError('操作失败', { cause: error });
}
```

---

## ✅ Input Validation

**在系统边界始终验证**：

- 在处理前验证所有用户输入
- 在可用时使用基于模式的验证
- 快速失败并提供清晰的错误消息
- 永远不要信任外部数据（API 响应、用户输入、文件内容）

```typescript
// ✅ 使用 schema validation
const userSchema = z.object({
  email: z.string().email(),
  age: z.number().min(0).max(150),
});

const user = userSchema.parse(input);  // 抛出错误如果无效
```

---

## 🚫 Avoid Over-Engineering

**只做直接请求或明显必要的更改**：

- ❌ 不要添加额外功能
- ❌ 不要重构周围代码（除非明确要求）
- ❌ 不要添加"改进"
- ❌ 不要为假设的未来需求设计
- ❌ 不要为一次性操作创建抽象

**三行相似代码 > 过早抽象**

---

## 📖 Documentation

**何时添加注释**：
- ✅ 复杂算法或业务逻辑
- ✅ 不明显的边缘情况处理
- ✅ 性能优化的原因
- ✅ 技术债务和 TODO

**何时不添加注释**：
- ❌ 自解释的代码
- ❌ 显而易见的操作
- ❌ 已修改的代码（只更新注释）

---

## 🔧 Code Review Focus

使用 `/code-review` 时，关注：

1. **正确性** - 代码是否按预期工作？
2. **安全性** - 是否有安全漏洞？
3. **可维护性** - 代码是否易于理解和修改？
4. **性能** - 是否有明显的性能问题？
5. **测试** - 测试覆盖率是否足够？

---

**良好的工艺是关心细节。写代码时要自豪。** 🎨
