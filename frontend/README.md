# 萌界前端（uni-app H5）

Vue 3 + TypeScript + Vite（uni-app CLI 工程），V1 只发布 H5。框架阶段包含两个页面：
宠物房间（占位 + 创建宠物演示）与「我的」（账号信息 + 切换当前宠物）。

## 启动与检查

在 `frontend/` 目录执行：

```bash
npm install                 # 或用 --registry=https://registry.npmmirror.com
npm run dev:h5              # H5 开发服务器，默认 5173
npm run build:h5            # 生产构建到 dist/build/h5
npm run lint                # ESLint 9 flat config
npm run lint:fix
npm run type-check          # vue-tsc --noEmit
npm run test                # Vitest（单次）
npm run test:watch
npm run format              # Prettier
```

依赖版本已锁定：`@dcloudio/*` 全部为 `3.0.0-5030920261208003`，`vite` 为 `5.2.8`。
不要用 `@latest` 安装 uni-app 包（会装到 alpha 版）。

## 目录约定

| 目录                 | 职责                                                       |
| -------------------- | ---------------------------------------------------------- |
| `src/api/request.ts` | `uni.request` 封装：前缀、令牌、响应解包、错误码、401 回调 |
| `src/api/modules/`   | 按领域分组的接口函数：auth / users / pets                  |
| `src/stores/`        | Pinia：auth（游客令牌）、pet（列表与当前宠物）             |
| `src/types/`         | 与后端 schemas 同名字段的类型定义                          |
| `src/utils/`         | 本地存储、时间格式化、日志                                 |
| `src/config/`        | 环境变量、存储键名、错误码常量                             |
| `src/components/`    | 通用组件（框架阶段只有 AppStatus）                         |
| `src/pages/`         | 页面路由；`pages.json` 中注册                              |
| `src/styles/`        | 设计变量与全局样式                                         |
| `tests/`             | Vitest 纯逻辑测试                                          |

## 调用约定

- 页面与组件只调用 `stores`，`stores` 调用 `api/modules/*`，不在页面里直接 `uni.request`；
- 接口返回体由 `request.ts` 解包：业务成功直接得到 `data`，失败抛出 `ApiError`
  （含 `code`、`message`、`status`）；
- 401 会清除本地令牌并触发 auth store 的回调；重建游客由启动链路决定；
- 后端接口前缀来自 `VITE_API_BASE_URL`，本地值见 `.env.development`。

## 新增页面或接口

1. 在 `src/pages/` 新建目录与 `.vue` 文件，并在 `src/pages.json` 注册路径；
2. 在 `src/api/modules/` 增加接口函数，使用 `get` / `post` / `put` 包装；
3. 在 `src/stores/` 暴露给页面调用；后端字段变化时同步 `src/types/models.ts`；
4. 用户可见文案写死在页面或 `src/config/`，通过后运行合规检查。
