# Hot100 Helper — LeetCode Hot 100 解题查阅助手 🚀

一个 Claude Code 技能，用于快速查阅 **LeetCode 热题 100（Hot 100）** 的解题思路和 ACM 竞赛格式的 Python 参考代码。

---

## 📦 包含内容（题库已内置）

```
hot100-helper/
├── SKILL.md                     # 技能主指令 —— Claude Code 的行为指南
├── references/                  # 📚 内置的 100 道 Hot 100 题解文档
│   ├── 01两数之和.md
│   ├── 02字母异位词分组.md
│   └── ... (共 100 题)
├── scripts/
│   ├── find_problem.py          # 🔑 模糊匹配引擎（中/英/编号/关键词）
│   ├── build_index.py           # 索引构建工具
│   └── problems_index.json      # 预构建的 100 题索引
├── README.md
└── LICENSE
```

**开箱即用** — 题库已全部打包在 `references/` 目录内，无需额外配置或下载。

---

## 🚀 快速开始

### 安装

```bash
# 解压 skill 包
unzip hot100-helper.skill -d ~/my-skills/

# 进入目录
cd ~/my-skills/hot100-helper

# 生成索引（首次使用必需）
python3 scripts/build_index.py

# 测试匹配
python3 scripts/find_problem.py "两数之和"
python3 scripts/find_problem.py "two sum"
python3 scripts/find_problem.py "反转链表"
```

### 在 Claude Code 中使用

直接询问任意 Hot 100 题目：

> *"hot100 的两数之和怎么做？"*
> *"帮我看看反转链表的 ACM 格式代码"*
> *"hot100 的接雨水解题思路和代码"*
> *"看下 hot100 里二叉树的中序遍历"*

技能会自动匹配题目、提取内容，并返回格式化的解题思路 + 复杂度分析 + ACM 格式 Python 代码。

---

## 🎯 输出示例

```
## Two Sum / 两数之和

### 解题思路
使用哈希表存储已访问元素，遍历时检查 target - num 是否在表中，
若存在则找到答案。一次遍历 O(n)，查询和插入均为 O(1)。

### 复杂度分析
- 时间复杂度：O(n)
- 空间复杂度：O(n)

### 参考代码
```python
import sys

class Solution:
    def twoSum(self, nums: list[int], target: int) -> list[int]:
        table = {}
        for i, num in enumerate(nums):
            if target - num in table:
                return [table[target - num], i]
            table[num] = i
        return []

if __name__ == "__main__":
    data = sys.stdin.read().strip().split()
    nums = list(map(int, data[:-1]))
    target = int(data[-1])
    s = Solution()
    result = s.twoSum(nums, target)
    print(result[0], result[1])
```

### 优化方向
此解为最优解。哈希表将暴力 O(n²) 降到 O(n)，空间换时间。
```

---

## 针对不同题型的代码生成

| 题目类型 | 自动包含的内容 |
|---------|-------------|
| **一般题目** | `import sys` → 解析输入 → `Solution` 类 → `if __name__ == "__main__"` |
| **链表题目** | `ListNode` 类定义 + `build_linkList()` 构造函数 |
| **树题目** | `TreeNode` 类定义 + `buildTree()` 构造函数（支持 `null` 空节点） |

> 代码直接从题解文档的 Solution 类提取核心算法，不修改逻辑，确保与文档一致。

---

## 🧪 命令行工具

```bash
# 列出所有题目
python3 scripts/find_problem.py --list

# 按分类搜索
python3 scripts/find_problem.py --category 链表

# 模糊搜索
python3 scripts/find_problem.py "反转"
python3 scripts/find_problem.py "二叉树"
python3 scripts/find_problem.py "two sum"
```

---

## 📝 添加/更新题库

如果需要替换或更新题库内容，直接修改 `references/` 下的 .md 文件，然后重新生成索引：

```bash
python3 scripts/build_index.py
```

每个题解文档需遵循以下结构才能被正确解析：

```markdown
**题目**：Two Sum / 两数之和
**所属类别**：哈希表
**思路理解**：（解题思路）
**时间复杂度**：O(n)
**空间复杂度**：O(n)
**最优解分析**：（可选）
```python
class Solution:
    def twoSum(self, nums, target):
        ...
```

---

## 📜 License

MIT
