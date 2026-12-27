import time
from dataclasses import dataclass, asdict
from typing import Optional, List, Any

@dataclass
class ItemRecord:
    item_id: str
    name: str
    category: str
    description: str
    location: str
    date: str          # YYYY-MM-DD
    report_type: str   # "lost" or "found"
    status: str        # "active", "claimed", "returned"

    def to_dict(self):
        return asdict(self)


# ==========================================
# F1: SINGLY LINKED LIST (Active Records)
# ==========================================
class ListNode:
    def __init__(self, data: ItemRecord):
        self.data = data
        self.next: Optional['ListNode'] = None


class ItemLinkedList:
    def __init__(self):
        self.head: Optional[ListNode] = None
        self.size = 0

    def append(self, item: ItemRecord):
        new_node = ListNode(item)
        if not self.head:
            self.head = new_node
        else:
            curr = self.head
            while curr.next:
                curr = curr.next
            curr.next = new_node
        self.size += 1

    def get_all(self) -> List[ItemRecord]:
        items = []
        curr = self.head
        while curr:
            items.append(curr.data)
            curr = curr.next
        return items

    def find_by_id(self, item_id: str) -> Optional[ItemRecord]:
        curr = self.head
        while curr:
            if curr.data.item_id == item_id:
                return curr.data
            curr = curr.next
        return None

    def update(self, item_id: str, updated_fields: dict) -> bool:
        item = self.find_by_id(item_id)
        if not item:
            return False
        for key, value in updated_fields.items():
            if hasattr(item, key) and key != "item_id":
                setattr(item, key, value)
        return True

    def delete(self, item_id: str) -> Optional[ItemRecord]:
        if not self.head:
            return None
        if self.head.data.item_id == item_id:
            removed = self.head.data
            self.head = self.head.next
            self.size -= 1
            return removed
        curr = self.head
        while curr.next:
            if curr.next.data.item_id == item_id:
                removed = curr.next.data
                curr.next = curr.next.next
                self.size -= 1
                return removed
            curr = curr.next
        return None


# ==========================================
# F2 & F4: HASH TABLE (Separate Chaining)
# ==========================================
class HashTable:
    def __init__(self, capacity: int = 31):
        self.capacity = capacity
        self.buckets: List[List[tuple]] = [[] for _ in range(capacity)]
        self.collisions = 0

    def _hash(self, key: str) -> int:
        # Polynomial rolling hash
        h = 0
        for ch in key.lower().strip():
            h = (h * 31 + ord(ch)) % self.capacity
        return h

    def insert(self, key: str, value: Any):
        norm_key = key.lower().strip()
        idx = self._hash(norm_key)
        bucket = self.buckets[idx]
        if len(bucket) > 0:
            self.collisions += 1
        bucket.append((norm_key, value))

    def get(self, key: str) -> List[Any]:
        norm_key = key.lower().strip()
        idx = self._hash(norm_key)
        return [val for k, val in self.buckets[idx] if k == norm_key]

    def remove(self, key: str, item_id: str):
        norm_key = key.lower().strip()
        idx = self._hash(norm_key)
        self.buckets[idx] = [
            (k, v) for k, v in self.buckets[idx]
            if not (k == norm_key and getattr(v, "item_id", None) == item_id)
        ]

    def clear(self):
        self.buckets = [[] for _ in range(self.capacity)]
        self.collisions = 0


# ==========================================
# F5: CLAIM QUEUE (FIFO)
# ==========================================
class QueueNode:
    def __init__(self, data: dict):
        self.data = data
        self.next: Optional['QueueNode'] = None


class ClaimQueue:
    def __init__(self):
        self.front: Optional[QueueNode] = None
        self.rear: Optional[QueueNode] = None
        self.size = 0

    def enqueue(self, claim: dict):
        node = QueueNode(claim)
        if not self.rear:
            self.front = self.rear = node
        else:
            self.rear.next = node
            self.rear = node
        self.size += 1

    def dequeue(self) -> Optional[dict]:
        if not self.front:
            return None
        removed = self.front.data
        self.front = self.front.next
        if not self.front:
            self.rear = None
        self.size -= 1
        return removed

    def get_all(self) -> List[dict]:
        res = []
        curr = self.front
        while curr:
            res.append(curr.data)
            curr = curr.next
        return res


# ==========================================
# F6: UNDO STACK (LIFO)
# ==========================================
class StackNode:
    def __init__(self, data: ItemRecord):
        self.data = data
        self.next: Optional['StackNode'] = None


class UndoStack:
    def __init__(self):
        self.top: Optional[StackNode] = None
        self.size = 0

    def push(self, item: ItemRecord):
        node = StackNode(item)
        node.next = self.top
        self.top = node
        self.size += 1

    def pop(self) -> Optional[ItemRecord]:
        if not self.top:
            return None
        removed = self.top.data
        self.top = self.top.next
        self.size -= 1
        return removed

    def peek_all(self) -> List[ItemRecord]:
        res = []
        curr = self.top
        while curr:
            res.append(curr.data)
            curr = curr.next
        return res


# ==========================================
# F2, F3: SEARCH & SORT ALGORITHMS
# ==========================================
def linear_search(items: List[ItemRecord], query: str, field: str = "name"):
    q = query.lower().strip()
    comparisons = 0
    matches = []
    start = time.perf_counter()
    for item in items:
        comparisons += 1
        val = getattr(item, field, "").lower()
        if q in val:
            matches.append(item)
    elapsed_ms = (time.perf_counter() - start) * 1000
    return matches, comparisons, round(elapsed_ms, 4)


def bubble_sort(items: List[ItemRecord], key: str = "name"):
    arr = items.copy()
    n = len(arr)
    comparisons = 0
    swaps = 0
    start = time.perf_counter()
    for i in range(n):
        for j in range(0, n - i - 1):
            comparisons += 1
            if getattr(arr[j], key).lower() > getattr(arr[j + 1], key).lower():
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swaps += 1
    elapsed_ms = (time.perf_counter() - start) * 1000
    return arr, comparisons, swaps, round(elapsed_ms, 4)


def insertion_sort(items: List[ItemRecord], key: str = "name"):
    arr = items.copy()
    comparisons = 0
    shifts = 0
    start = time.perf_counter()
    for i in range(1, len(arr)):
        current = arr[i]
        curr_val = getattr(current, key).lower()
        j = i - 1
        while j >= 0:
            comparisons += 1
            if getattr(arr[j], key).lower() > curr_val:
                arr[j + 1] = arr[j]
                shifts += 1
                j -= 1
            else:
                break
        arr[j + 1] = current
    elapsed_ms = (time.perf_counter() - start) * 1000
    return arr, comparisons, shifts, round(elapsed_ms, 4)


# ==========================================
# UNIFIED DSA ENGINE
# ==========================================
class CampusFindEngine:
    def __init__(self):
        self.linked_list = ItemLinkedList()
        self.id_table = HashTable(capacity=61)
        self.name_table = HashTable(capacity=61)
        self.found_by_category = HashTable(capacity=31)
        self.claim_queue = ClaimQueue()
        self.undo_stack = UndoStack()

    def add_item(self, item: ItemRecord):
        self.linked_list.append(item)
        self.id_table.insert(item.item_id, item)
        self.name_table.insert(item.name, item)
        if item.report_type == "found" and item.status != "returned":
            self.found_by_category.insert(item.category, item)

    def rebuild_indexes(self):
        self.id_table.clear()
        self.name_table.clear()
        self.found_by_category.clear()
        for item in self.linked_list.get_all():
            self.id_table.insert(item.item_id, item)
            self.name_table.insert(item.name, item)
            if item.report_type == "found" and item.status != "returned":
                self.found_by_category.insert(item.category, item)

    def delete_item(self, item_id: str) -> Optional[ItemRecord]:
        removed = self.linked_list.delete(item_id)
        if removed:
            self.undo_stack.push(removed)
            self.rebuild_indexes()
        return removed

    def undo_delete(self) -> Optional[ItemRecord]:
        restored = self.undo_stack.pop()
        if restored:
            self.add_item(restored)
        return restored

    def find_matches(self, lost_item: ItemRecord) -> List[dict]:
        candidates = self.found_by_category.get(lost_item.category)
        suggestions = []
        lost_words = set(lost_item.name.lower().split())

        for cand in candidates:
            if cand.status == "returned":
                continue
            reasons = []
            score = 0
            cand_words = set(cand.name.lower().split())
            overlap = lost_words & cand_words
            if overlap:
                score += 2
                reasons.append(f"Similar name ({', '.join(sorted(overlap))})")
            if lost_item.location.lower() == cand.location.lower():
                score += 2
                reasons.append(f"Same location ({cand.location})")
            if lost_item.date <= cand.date:
                score += 1
                reasons.append(f"Found on/after lost date ({cand.date})")
            if score > 0:
                suggestions.append({
                    "item": cand.to_dict(),
                    "score": score,
                    "reasons": reasons
                })
        return suggestions

    def benchmark(self, sizes=(50, 100, 500)):
        results = []
        base_items = self.linked_list.get_all()
        if not base_items:
            return results
        for n in sizes:
            sample = [
                ItemRecord(
                    item_id=f"BM{i}",
                    name=base_items[i % len(base_items)].name,
                    category=base_items[i % len(base_items)].category,
                    description="Benchmark",
                    location=base_items[i % len(base_items)].location,
                    date=base_items[i % len(base_items)].date,
                    report_type=base_items[i % len(base_items)].report_type,
                    status="active"
                )
                for i in range(n)
            ]
            _, ls_comp, ls_ms = linear_search(sample, "Wallet", "name")
            _, bs_comp, _, bs_ms = bubble_sort(sample, "name")
            _, is_comp, _, is_ms = insertion_sort(sample, "name")
            results.append({
                "n": n,
                "linear_search_ms": ls_ms,
                "linear_search_comp": ls_comp,
                "bubble_sort_ms": bs_ms,
                "bubble_sort_comp": bs_comp,
                "insertion_sort_ms": is_ms,
                "insertion_sort_comp": is_comp,
            })
        return results
