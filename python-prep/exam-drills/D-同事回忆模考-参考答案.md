# 模考卷 D · 参考答案（先自己做再看）

---

## 第一题 · 连续值最大距离

### 思路

值 `v` 与 `v+1` 若都出现过，用各自**任意出现下标的最小/最大**可拼出最大跨度；更简单：对每个值记录所有下标，对每个出现的 `v`，若存在 `v+1`，用 `v` 的下标集合与 `v+1` 的下标集合两两比 `|i-j|` 取最大。  
`n≤100`，暴力完全足够：枚举所有下标对，检查值差为 1，更新答案。

### 参考代码

```python
def max_adjacent_distance(numbers: list[int]) -> int:
    n = len(numbers)
    ans = 0
    for i in range(n):
        for j in range(i + 1, n):
            if abs(numbers[i] - numbers[j]) == 1:
                ans = max(ans, j - i)
    return ans
```

或按下标字典（有重复时要存列表）：

```python
def max_adjacent_distance(numbers: list[int]) -> int:
    from collections import defaultdict
    pos = defaultdict(list)
    for i, v in enumerate(numbers):
        pos[v].append(i)
    ans = 0
    for v, idxs in pos.items():
        if v + 1 not in pos:
            continue
        for i in idxs:
            for j in pos[v + 1]:
                ans = max(ans, abs(i - j))
    return ans
```

### 样例核对

- `[4,3,2,5,8,7,1,6]` → `4`
- `[1,3,5]` → `0`
- `[10,11]` → `1`

---

## 第二题 · 应用空间管理

### 思路

维护：

- `remain`：剩余容量  
- `apps[app_id] = (user_id, size)`  
- `usage[user_id] = 当前占用`

`get_top_user`：在占用 `>0` 的用户里，按 `(-占用, user_id)` 取最优。

### 参考代码

```python
class AppSpaceManager:
    def __init__(self, cap: int) -> None:
        self.remain = cap
        self.apps = {}          # app_id -> (user_id, size)
        self.usage = {}         # user_id -> total size

    def install_app(self, user_id: int, app_id: int, size: int) -> bool:
        if size <= 0 or app_id in self.apps or size > self.remain:
            return False
        self.apps[app_id] = (user_id, size)
        self.remain -= size
        self.usage[user_id] = self.usage.get(user_id, 0) + size
        return True

    def uninstall_app(self, app_id: int) -> bool:
        if app_id not in self.apps:
            return False
        user_id, size = self.apps.pop(app_id)
        self.remain += size
        self.usage[user_id] -= size
        if self.usage[user_id] == 0:
            del self.usage[user_id]
        return True

    def get_top_user(self) -> int:
        best_uid, best_use = -1, 0
        for uid, use in self.usage.items():
            if use > best_use or (use == best_use and (best_uid == -1 or uid < best_uid)):
                if use > 0:
                    best_uid, best_use = uid, use
        return best_uid
```

更短的 top：

```python
def get_top_user(self) -> int:
    cands = [(u, s) for u, s in self.usage.items() if s > 0]
    if not cands:
        return -1
    cands.sort(key=lambda x: (-x[1], x[0]))
    return cands[0][0]
```

---

## 第三题 · 等距线

### 思路

1. 把矩形转成 `(r1,c1,r2,c2)`。  
2. 重叠：行投影交且列投影交。  
3. 仅行交 → 水平距离；仅列交 → 垂直距离；两投影都不交 → 跳过。  
4. 用字典 `dist → count`，筛 `count≥2`，按 dist 降序输出。

### 参考代码

```python
def equal_distance_lines(cards: list[list[int]], new_card: list[int]) -> list[list[int]]:
    def box(card):
        r, c, w, h = card
        return r, c, r + h, c + w

    def overlap(a, b):
        return a[0] < b[2] and b[0] < a[2] and a[1] < b[3] and b[1] < a[3]

    def row_proj(a, b):
        return a[0] < b[2] and b[0] < a[2]

    def col_proj(a, b):
        return a[1] < b[3] and b[1] < a[3]

    def dist_to(a, b):
        if overlap(a, b):
            return None
        ds = []
        if row_proj(a, b):
            if a[3] <= b[1]:
                ds.append(b[1] - a[3])
            elif b[3] <= a[1]:
                ds.append(a[1] - b[3])
        if col_proj(a, b):
            if a[2] <= b[0]:
                ds.append(b[0] - a[2])
            elif b[2] <= a[0]:
                ds.append(a[0] - b[2])
        if not ds:
            return None
        return min(ds)

    A = box(new_card)
    cnt = {}
    for card in cards:
        d = dist_to(A, box(card))
        if d is None:
            continue
        cnt[d] = cnt.get(d, 0) + 1

    res = [[d, c] for d, c in cnt.items() if c >= 2]
    res.sort(key=lambda x: -x[0])
    return res
```

### 样例核对

- 样例 1 → `[[1, 2]]`
- 样例 2（`cards=[[0,0,2,2],[4,0,2,2]]`）→ `[[0, 2]]`
- 样例 3 → `[]`
- 样例 4 → `[]`

---

## 难度回顾

| 题 | 定位 |
|----|------|
| 1 | 易～中，数组/枚举 |
| 2 | 中，类状态（浅于内存池） |
| 3 | 中难，几何细节（不低于内存池的「规则密度」） |
