---
name: hot100-helper
description: >-
  Hot100 解题查阅助手 — 当用户询问热题 100（Hot 100）中某道题目的解法、思路、代码时，
  根据用户输入的题目标题关键词（中文、英文、编号均可）或者题目描述，快速匹配到对应的题库文档，
  提取解题思路、时间/空间复杂度，并以 ACM 竞赛格式（sys.stdin 输入 + 核心函数 + if __name__ == '__main__'）
  输出 Python 代码。同时也处理树和链表的手动构造。使用此技能的场景包括但不限于：
  用户说"帮我看看 XXX 题"、"hot100 的 XXX 怎么做"、"LeetCode XXX 的解法"等引用热题100的查询。
  注意：该技能只在用户明确引用 hot100 / 热题100 或 LeetCode 热题时触发。
---

# Hot100 解题查阅助手

## 触发条件

当用户要求查看 **Hot 100** 或 **LeetCode 热题 100** 中某道题的解法、思路、代码时触发。常见触发信号：
- 用户提到 "hot100"、"热题100"、"热题 100"、"hot 100"
- 用户说"看下 XX 题怎么做"且明显在引用该题库
- 用户输入题目标题或编号（如一串数字）并期望从题库中提取解法
- 用户输入题目描述（"两数之和"、"反转链表"、"接雨水"等）且已知属于 hot100

**注意**：如果用户只是问一道 LeetCode 题目但没有明确指向 hot100，不应触发此技能（可能是普通力扣题）。

## ⚙️ 首次使用

本技能已将 Hot 100 题库（100 道题）打包在 `references/` 目录下，开箱即用，无需额外配置。

首次使用前生成索引：

```bash
cd hot100-helper && python3 scripts/build_index.py
```

## 工作流程

### 步骤 1：理解用户输入

用户可能输入：
1. **题目标题**：中文如"两数之和"，英文如 "Two Sum"，或中英混合 "Two Sum / 两数之和"
2. **题目编号**：如 "01"、"第1题"、"第01题"
3. **题目描述**：如"求最大子数组和"、"反转一个链表"、"接雨水问题"
4. **题目类别+关键词**：如"链表的反转"、"树的遍历"

先判断用户意图，提取出查询关键词。可以多问一句让用户确认（如果匹配结果不唯一）。

### 步骤 2：匹配题目（两阶段保底策略）

采用 **"脚本匹配为主，智能体亲自翻书保底"** 的两阶段策略：

#### 阶段 A：脚本快速匹配（首选）

先使用 find_problem.py 进行模糊匹配：

```bash
python3 <skill-dir>/scripts/find_problem.py "<用户输入的查询词>"
```

其中 `<skill-dir>` 是 `hot100-helper` 技能的安装目录。

脚本匹配的优势是速度快、模糊容忍度高（支持中/英/编号/子串/分词多种匹配模式）。

#### 阶段 B：智能体翻阅保底（脚本匹配不上时的安全网）

如果脚本返回 `found: false` 或多个结果中不确定哪个是用户要的，不要放弃——**你（AI 智能体）亲自下场去 references 目录翻文件查找**。

具体做法：

**1. 快速浏览所有题目（最推荐——扫描脚本）：**
```bash
python3 <skill-dir>/scripts/scan_titles.py          # 列出所有题目
python3 <skill-dir>/scripts/scan_titles.py 链表       # 按分类/关键词筛选
python3 <skill-dir>/scripts/scan_titles.py --grep 树   # 标题 grep
```
扫描脚本会列出文件名和对应的完整标题，30 秒扫完 100 道题，配合 grep 能快速定位。

**2. 直接扫文件名列表（更快）：**
```bash
ls <skill-dir>/references/
```
文件名本身就包含序号和中文名（如 `23反转链表.md`），一眼就能定位到目标。

**3. 再用 Read 工具读文件确认：**
```bash
Read(file_path="<skill-dir>/references/23反转链表.md", limit=5)
```
只读前 5 行看标题是否匹配，确认后再完整读取。

**4. 如果文件名不够明确（如用户说的是题目描述而非标题），读取多几个文件的标题行，比对后找到最匹配的那个：**

```bash
head -1 <skill-dir>/references/*.md | grep -i "关键词"
```

或者逐个读取文件名接近的文档的标题行：
```bash
Read(file_path="<skill-dir>/references/xxx.md", limit=3)
```

**阶段 B 的适用场景举例：**
- 用户描述了题目内容而非标题（如"给一个数组找三个数和为0" → 三数之和）
- 脚本返回了多个模糊匹配，需要你来判断哪个最符合
- 脚本因特殊字符或格式问题匹配失败
- 用户说的是一个题目的"变体"或"别称"

> **核心原则**：不要因为脚本返回空就告诉用户"没找到"——你是 AI，你有理解能力，references 目录就在那里，亲自翻一遍找出最匹配的题是保底方案。只有你翻完 references 里所有文件名、读了几个候选文件的内容后仍确定没有，才能说没找到。

### 步骤 3：读取匹配到的文档

匹配成功后，使用 Read 工具读取对应的 md 文件：

```bash
Read(file_path="<匹配到的文件路径>")
```

文件路径已经由 find_problem.py 返回的 `filepath` 字段提供，直接使用即可。

### 步骤 4：提取并组织内容

从文档中提取以下内容：

#### 解题思路
从 **思路理解** 部分提取。用简洁通顺的中文解释解题的核心思路，抓住关键洞察（key insight），不要逐字照搬，可以适当重组但保留原意。

例如：
- "使用哈希表存储已访问元素，遍历时检查 target - num 是否在表中，若存在则找到答案。"
- "使用双指针法，维护左右指针从两端向中间移动，每次移动较短的板，面积由短边决定。"

#### 时间复杂度
从 **时间复杂度** 部分提取，保持原样。

#### 空间复杂度
从 **空间复杂度** 部分提取，保持原样。

#### Python 代码（ACM 竞赛格式）

**这是最关键的输出部分**，必须严格遵循以下规则：

**通用规则：**
1. 使用 `import sys` 来读取输入（如果需要的话）
2. 使用核心函数（从文档的 Solution 类中提取，保持核心逻辑不变）
3. 使用 `if __name__ == "__main__":` 块处理输入输出
4. 代码要完整、可运行
5. 保留文档中已有的 import 语句

**处理一般题目（数组、字符串、哈希表等）：**
- 用 `sys.stdin.read()` 或 `sys.stdin.readline()` 读取输入
- 按题目要求解析输入
- 调用核心函数
- 打印结果

**处理链表题目：**
链表题目包含 `ListNode` 类和构建链表的辅助函数（如 `build_linkList`、`build_list` 等），**必须包含这些构造代码**，否则代码无法运行。

```python
class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def build_linkList(arr):
    dummy = ListNode(0)
    cur = dummy
    for num in arr:
        cur.next = ListNode(num)
        cur = cur.next
    return dummy.next
```

**处理树题目：**
树题目包含 `TreeNode` 类和构建树的辅助函数（如 `buildTree`、`build_tree` 等），**必须包含这些构造代码**，否则代码无法运行。

```python
class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def buildTree(values):
    if not values or values[0] == "null":
        return None
    root = TreeNode(int(values[0]))
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if values[i] != "null":
            node.left = TreeNode(int(values[i]))
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] != "null":
            node.right = TreeNode(int(values[i]))
            q.append(node.right)
        i += 1
    return root
```

**ACM 格式示例（一般题目）：**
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
    # 解析输入…
    # 调用 Solution
    # 输出结果
```

**ACM 格式示例（链表题目）：**
```python
import sys

class ListNode:
    def __init__(self, val=0, next=None):
        self.val = val
        self.next = next

def build_linkList(arr):
    dummy = ListNode(0)
    cur = dummy
    for num in arr:
        cur.next = ListNode(num)
        cur = cur.next
    return dummy.next

class Solution:
    def reverseList(self, head):
        pre = None
        cur = head
        while cur:
            nxt = cur.next
            cur.next = pre
            pre = cur
            cur = nxt
        return pre

if __name__ == "__main__":
    arr = list(map(int, sys.stdin.readline().strip().split()))
    head = build_linkList(arr)
    result = Solution().reverseList(head)
    while result:
        print(result.val)
        result = result.next
```

**ACM 格式示例（树题目）：**
```python
import sys
from collections import deque

class TreeNode:
    def __init__(self, val=0, left=None, right=None):
        self.val = val
        self.left = left
        self.right = right

def buildTree(values):
    if not values or values[0] == "null":
        return None
    root = TreeNode(int(values[0]))
    q = deque([root])
    i = 1
    while q and i < len(values):
        node = q.popleft()
        if i < len(values) and values[i] != "null":
            node.left = TreeNode(int(values[i]))
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] != "null":
            node.right = TreeNode(int(values[i]))
            q.append(node.right)
        i += 1
    return root

class Solution:
    def inorderTraversal(self, root):
        if not root:
            return []
        stack, cur, ans = [], root, []
        while cur or stack:
            if cur:
                stack.append(cur)
                cur = cur.left
            else:
                cur = stack.pop()
                ans.append(cur.val)
                cur = cur.right
        return ans

if __name__ == "__main__":
    data = sys.stdin.read().strip().split()
    root = buildTree(data)
    result = Solution().inorderTraversal(root)
    print(" ".join(map(str, result)))
```

**关键提醒：**
- 对于树的输入，'null' 表示空节点（层序遍历序列），要正确处理
- 对于链表的输入，直接用数组转链表
- 如果文档中已有的 `if __name__` 块使用了简单的测试数据（hardcoded），不要直接照搬——要根据题意改为从 `sys.stdin` 读取输入
- 保留文档中 Solution 类的核心算法逻辑不变，不要"优化"或改动算法
- TreeNode 和 ListNode 的构造函数参数名称可能有细微差别（有些用 val，有些用 x），保持和文档一致

#### 优化方向（如果有）

从 **最优解分析** 部分提取关键信息。如果文档有这部分内容，就附在最后；如果文档中没有"最优解分析"或类似的优化建议，**就不要加这一部分**。

内容包括：
- 该解法是否已是最优解
- 是否还有其他实现方式（如递归 vs 迭代、DFS vs BFS 等）
- 如果有进一步提升空间，指出方向

### 步骤 5：格式化输出

最终输出的格式如下：

```
## [题目标题]

### 解题思路
（在此处写解题思路）

### 复杂度分析
- 时间复杂度：O(?)
- 空间复杂度：O(?)

### 参考代码
（Python 代码块）

### 优化方向
（如果有就写，没有就省略）
```

## 注意事项

1. **不要遗漏构造代码**：树和链表题必须包含 ListNode/TreeNode 类定义和相应构造函数
2. **不要修改核心算法**：从文档提取的 Solution 保持原样
3. **对没有 ACM 格式的文档，要主动构造 ACM 格式**：有些文档只有 Solution 类，需要在 `if __name__` 块中补充 `sys.stdin` 输入解析
4. **处理输入要合理**：根据题目类型决定输入格式（数组用空格分隔、树用层序遍历序列等）
5. **如果匹配到多个结果**，让用户选择确认是哪一个
6. **如果脚本匹配不到结果，不要直接放弃**：先尝试换关键词再跑一次脚本，如果还是不行，启动**阶段 B 保底机制**——亲自去 references 目录翻文件名、读标题行，你必须确认 references 里确实没有才说找不到
7. **优先级：脚本匹配 > 扫描脚本 > 读标题行 > 问用户确认**，效率优先，但准确率至上
