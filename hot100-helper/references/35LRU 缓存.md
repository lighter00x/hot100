**题目**：LRU Cache / LRU 缓存

**所属类别**：设计、哈希表、双向链表

**思路理解**：
实现 LRU（Least Recently Used）缓存淘汰机制，核心是"最近访问的放在最前面，最久未访问的在最后面"。使用哈希表 + 双向链表：
1. **数据结构**：自定义双向链表节点 ListNode（包含 key、value、pre、next）。用 dummy 虚拟头节点形成循环双向链表，dummy.next 是最近访问的节点，dummy.pre 是最久未访问的节点。哈希表 key_to_node 记录 key 到节点的映射。
2. **get_node(key)**：查哈希表找到节点，先调用 move_node 从链表中移除，再调用 add_node 将其插入到 dummy 之后（标记为最近访问）。若 key 不存在返回 None。
3. **move_node(node)**：从双向链表中摘除此节点（修改前后节点的指针），返回节点备用。
4. **add_node(node)**：将节点插入 dummy 之后（表头），成为最新的"最近访问"节点。
5. **get(key)**：调用 get_node，有则返回 value，无则返回 -1。
6. **put(key, value)**：先查 key 是否存在，存在则更新 value（get_node 已自动将其移到前面）。不存在则创建新节点，加入哈希表和链表头部。若 size 超出 capacity，删除 dummy.pre 对应的最久未使用节点，并从哈希表中移除。

**时间复杂度**：O(1)，get 和 put 均为常数时间
**空间复杂度**：O(capacity)，哈希表和链表存储最多 capacity 个节点

**最优解分析**：
此解为最优解。哈希表 + 双向链表是 LRU 缓存的标准实现，保证 O(1) 的读写效率。

```python
class ListNode:
    def __init__(self, key, value, pre, next):
        self.key = key
        self.value = value
        self.pre = pre
        self.next = next

class LRUCache:
    """
    维护一个双向链表和一个头指针，距离头指针最近的几个节点是最近访问的。如果没有访问的
    """
    def __init__(self, capacity: int):
        self.capacity = capacity
        self.dummy = ListNode(0, 0, None, None)
        self.dummy.pre = self.dummy
        self.dummy.next = self.dummy
        self.key_to_node = {}   # 记录key -> ListNode

    def get_node(self, key):
        if key not in self.key_to_node:
            return None
        node = self.key_to_node[key]
        # 先删再加，放到dummy后，表示最近访问
        self.move_node(node)
        self.add_node(node)
        return node
        
    def move_node(self, node:ListNode):
        # 双链表中移除此节点
        node.pre.next = node.next
        node.next.pre = node.pre
        return node # 返回备用
    
    def add_node(self, node:ListNode):
        # node插入到双链表表头
        node.pre = self.dummy
        node.next = self.dummy.next
        self.dummy.next.pre = node
        self.dummy.next = node

    def get(self, key):
        node = self.get_node(key)   # 调用类函数
        return node.value if node else -1
    
    def put(self, key:int, value:int) -> None:
        node = self.get_node(key)
        if node:
            # 返回节点即可
            node.value = value
            return
        # 需要添加新节点
        newnode = ListNode(key, value, None, None)
        self.key_to_node[key] = newnode
        self.add_node(newnode)
        if len(self.key_to_node) > self.capacity:
            # 超出容量
            # 删除dummy前面的节点
            prev = self.dummy.pre
            self.move_node(prev)
            del self.key_to_node[prev.key]
```