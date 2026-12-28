# Muse 主动学习 Skill

让 Muse 遇到不会的事时主动去学，而不是直接说做不到：先查记忆，没有适用方法就按需搜索，说明推荐理由和限制，经你确认后试用，验收满意才记进方法库。同一方法用满 5 次、改进过 2 次后，Muse 会提议升级为独立 skill，等你批准再处理。

## 特点

本仓库在主动学习流程之上，补了三件要紧的事：

1. **验收清单**：交付物亲自打开/运行验证、证据齐全、偏差明说、同一修法失败两次就停。没有验收，不算学会。
2. **遗忘规则**：错方法连条目带衍生记录一起删；按来源隔离记录，要求不记忆的对话整包不写入；纠正后旧说法被明确取代，不冒充现状。
3. **评价外部项目的标准**：功能是否齐全、是否真能免费/自托管、数据是否过第三方、维护是否活跃——先判断再推荐，不看星数下单。

## 安装

1. 把 `skills/muse-active-learning/` 整个文件夹复制到 Muse 的 skills 目录。
2. 把 `skills/muse-active-learning/templates/AGENTS-snippet.md` 的内容加进全局的 `AGENTS.md`。
3. （可选）如果 `memory/方法.md` 尚不存在，把 `skills/muse-active-learning/templates/方法.md` 复制到 `memory/方法.md`，作为方法库的起点。

也可以直接把本仓库链接发给 Muse，让它自己安装：

> 请安装这个 skill：https://github.com/wdafgda/muse-active-learning-v2 ，并把 AGENTS-snippet.md 的规则写进全局 AGENTS.md

## 目录结构

```
skills/muse-active-learning/
├── SKILL.md                 # skill 本体：流程、验收清单、遗忘规则、升级条件
└── templates/
    ├── AGENTS-snippet.md    # 加进 AGENTS.md 的强制路由规则
    └── 方法.md               # 记忆方法库模板
examples/
└── 方法库示例.md             # 一条填好的方法记录长什么样
docs/
├── 可借鉴清单.md             # Mem0/Hindsight/Cognee 等仓库能用到的点全收在这里
├── 记忆设计.md               # 分层、合并、时间、实体、检索、隔离与遗忘
├── 生图学习.md               # 提示词分段、身材用数字、姿势防漂移、验图、代码修改
├── 代码修复.md               # 先复现、读文件、最小改动、真跑验证、开服务器规矩
├── 节点搭建.md               # 入口/出口/订阅、平台合适度、逐国验真、交付标准
└── 自我吸收.md               # 看到就学、吸收不是复制、越用越强、修复标准
scripts/
├── prompt_lint.py           # 生图提示词检查：分段/姿势/数字/成年
├── crop_check.py            # 验图裁切放大：上/中/下三段拼检查图
├── repo_check.py            # 仓库自检：语法、JSON、疑似密钥扫描
└── node_check.py            # 节点入口检查：DNS + 端口连通 + 延迟
```

## 致谢

验收与遗忘部分参考了 Cognee 等记忆框架的 forget 设计；各仓库的可用点见 docs/可借鉴清单.md。

## License

MIT
