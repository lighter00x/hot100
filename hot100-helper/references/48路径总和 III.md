**题目**：Path Sum III / 路径总和 III

**所属类别**：树 / 前缀和 / DFS / 哈希表

**思路理解**：
将问题转化为「树上的前缀和」问题。从根到当前节点的路径和为 `cur_sum`，若存在祖先节点处的路径和为 `cur_sum - targetSum`，则中间这段路径的和恰好等于 targetSum。用哈希表 `prefix` 记录每个前缀和出现的次数（初始化 `prefix[0] = 1` 代表空前缀）。DFS 遍历时：计算当前路径和，查找 `prefix[cur_sum - targetSum]` 得到以当前节点为终点的有效路径数，然后更新前缀和计数、递归左右子树、最后回溯恢复状态。

**时间复杂度**：O(n)，每个节点访问一次
**空间复杂度**：O(n)，哈希表最多存储 n 个前缀和 + 递归栈 O(h)

**最优解分析**：
此解为最优解。前缀和 + 回溯是本题的标准且最优解法，避免了暴力枚举所有路径的 O(n^2) 复杂度。

```python
class TreeNode:
    def __init__(self, val = 0, left = None, right = None):
        self.val = val
        self.left = left
        self.right = right
def buildTree(values):
    if not values or values[0] == 'null':
        return None
    root = TreeNode(values[0])
    q = deque([root])
    i = 1
    # 这里注意要用while
    while q and i < len(values):
        # 还没建立完
        node = q.popleft()
        if values[i] != 'null':
            node.left = TreeNode(values[i])
            q.append(node.left)
        i += 1
        if i < len(values) and values[i] != 'null':
            node.right = TreeNode(values[i])
            q.append(node.right)
        i += 1
    return root
from collections import defaultdict
class Solution:
    def pathSum(self, root: Optional[TreeNode], targetSum: int) -> int:
        prefix = defaultdict(int)
        prefix[0] = 1
        def dfs(node, cur_sum):
            # cur_sum是目前为止的路径和
            # 初始的时候路径和0
            if not node:
                return 0
            cur_sum += node.val
            res = prefix[cur_sum - targetSum]
            prefix[cur_sum] += 1
            res += dfs(node.left, cur_sum)
            res += dfs(node.right, cur_sum)

            # 回溯
            prefix[cur_sum] -= 1
            return res
        return dfs(root, 0)
```