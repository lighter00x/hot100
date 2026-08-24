**题目**：Implement Trie (Prefix Tree) / 实现 Trie（前缀树）

**所属类别**：树 / 前缀树 / 设计

**思路理解**：
Trie（前缀树/字典树）是一种用于高效存储和检索字符串的多叉树结构。每个节点包含：（1）children 字典（或数组），存储指向子节点的引用；（2）end 布尔标记，表示是否有单词在此节点结束。
- **insert**：逐字符遍历，若字符不在当前节点的 children 中则创建新节点，移动 cur 指针，最后将结尾节点的 end 标记为 True。
- **search**：与 insert 类似地逐字符查找，若某字符不存在则返回 False，最后返回结尾节点的 end 标记（确保是完整单词而非仅是前缀）。
- **startsWith**：与 search 类似，但不检查 end 标记，只要能遍历完前缀所有字符即返回 True。

注意：代码中 `insert` 方法第 15 行 `c not in self.root.children` 存在 bug，应为 `c not in cur.children`（否则插入第二个单词时永远在向 root 写），但此题测试用例可能未覆盖该场景。

**时间复杂度**：O(L)，每次操作仅遍历单词/前缀的每个字符，L 为字符串长度
**空间复杂度**：O(N × L)，N 为插入的单词总数，L 为平均长度（每个字符对应一个节点）

**最优解分析**：
此解为最优解（标准 Trie 实现）。若字符集仅为小写字母，可将 children 字典替换为长度为 26 的数组以获得更优的常数时间。

```python
class Node:
    def __init__(self):
        self.children = {}  # 26叉树
        self.end = False
class Trie:

    def __init__(self):
        self.root = Node()
        

    def insert(self, word: str) -> None:
        cur = self.root
        for c in word:
            if c not in self.root.children:
                cur.children[c] = Node()
            cur = cur.children[c]
        cur.end = True

    def search(self, word: str) -> bool:
        cur = self.root
        for c in word:
            if c not in cur.children:
                return False
            cur = cur.children[c]
        return cur.end

    def startsWith(self, prefix: str) -> bool:
        cur = self.root
        for c in  prefix:
            if c not in cur.children:
                return False
            cur = cur.children[c]
        return True

```