# { "Depends": "py-genlayer:test" }
from genlayer import *


class TodoApp(gl.Contract):
    """
    TodoApp — Decentralized personal task manager on GenLayer.

    Each user (wallet address) owns their own isolated task list.
    Only the task owner can add, edit, complete, or delete their tasks.

    Storage layout (flat TreeMap with composite keys):
      "{addr}::task::{id}"        → JSON string: {id, title, completed, created_at}
      "{addr}::next_id"           → stringified int (auto-increment task ID)
      "{addr}::count"             → stringified int (total tasks ever created)
      "{addr}::completed_count"   → stringified int (completed tasks)
    """

    store: TreeMap[str, str]

    def __init__(self):
        self.store = TreeMap()

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                    #
    # ------------------------------------------------------------------ #

    def _key(self, addr: Address, suffix: str) -> str:
        return f"{addr}::{suffix}"

    def _task_key(self, addr: Address, task_id: int) -> str:
        return f"{addr}::task::{task_id}"

    def _get_int(self, key: str) -> int:
        return int(self.store.get(key, "0"))

    def _set_int(self, key: str, val: int):
        self.store[key] = str(val)

    def _require_owner(self, addr: Address):
        assert gl.message.sender_address == addr, "Not authorized"

    # ------------------------------------------------------------------ #
    #  Write methods                                                       #
    # ------------------------------------------------------------------ #

    @gl.public.write
    def add_task(self, title: str) -> int:
        """Add a new task. Returns the new task's ID."""
        assert len(title) > 0, "Title must not be empty"
        assert len(title) <= 280, "Title too long (max 280 chars)"

        sender = gl.message.sender_address
        next_id_key = self._key(sender, "next_id")
        count_key = self._key(sender, "count")

        task_id = self._get_int(next_id_key)
        task_json = f'{{"id":{task_id},"title":"{title}","completed":false,"created_at":0}}'
        self.store[self._task_key(sender, task_id)] = task_json

        self._set_int(next_id_key, task_id + 1)
        self._set_int(count_key, self._get_int(count_key) + 1)

        return task_id

    @gl.public.write
    def edit_task(self, task_id: int, new_title: str):
        """Edit the title of an existing task."""
        assert len(new_title) > 0, "Title must not be empty"
        assert len(new_title) <= 280, "Title too long (max 280 chars)"

        sender = gl.message.sender_address
        key = self._task_key(sender, task_id)
        assert key in self.store, "Task not found"

        # Read existing completed state
        existing = self.store[key]
        completed = "true" if '"completed":true' in existing else "false"
        self.store[key] = f'{{"id":{task_id},"title":"{new_title}","completed":{completed},"created_at":0}}'

    @gl.public.write
    def complete_task(self, task_id: int):
        """Mark a task as completed."""
        sender = gl.message.sender_address
        key = self._task_key(sender, task_id)
        assert key in self.store, "Task not found"

        existing = self.store[key]
        assert '"completed":false' in existing, "Task already completed"

        # Parse title from existing JSON
        title_start = existing.index('"title":"') + 9
        title_end = existing.index('"', title_start)
        title = existing[title_start:title_end]

        self.store[key] = f'{{"id":{task_id},"title":"{title}","completed":true,"created_at":0}}'

        comp_key = self._key(sender, "completed_count")
        self._set_int(comp_key, self._get_int(comp_key) + 1)

    @gl.public.write
    def uncomplete_task(self, task_id: int):
        """Mark a completed task as pending again."""
        sender = gl.message.sender_address
        key = self._task_key(sender, task_id)
        assert key in self.store, "Task not found"

        existing = self.store[key]
        assert '"completed":true' in existing, "Task is not completed"

        title_start = existing.index('"title":"') + 9
        title_end = existing.index('"', title_start)
        title = existing[title_start:title_end]

        self.store[key] = f'{{"id":{task_id},"title":"{title}","completed":false,"created_at":0}}'

        comp_key = self._key(sender, "completed_count")
        current = self._get_int(comp_key)
        self._set_int(comp_key, max(0, current - 1))

    @gl.public.write
    def delete_task(self, task_id: int):
        """Delete a task permanently."""
        sender = gl.message.sender_address
        key = self._task_key(sender, task_id)
        assert key in self.store, "Task not found"

        existing = self.store[key]
        was_completed = '"completed":true' in existing

        del self.store[key]

        count_key = self._key(sender, "count")
        self._set_int(count_key, max(0, self._get_int(count_key) - 1))

        if was_completed:
            comp_key = self._key(sender, "completed_count")
            self._set_int(comp_key, max(0, self._get_int(comp_key) - 1))

    # ------------------------------------------------------------------ #
    #  View methods                                                        #
    # ------------------------------------------------------------------ #

    @gl.public.view
    def get_task(self, addr: Address, task_id: int) -> str:
        """Return a single task as a JSON string, or empty string."""
        return self.store.get(self._task_key(addr, task_id), "")

    @gl.public.view
    def get_stats(self, addr: Address) -> str:
        """Return task stats as JSON: {total, completed, pending}."""
        total = self._get_int(self._key(addr, "count"))
        completed = self._get_int(self._key(addr, "completed_count"))
        pending = total - completed
        return f'{{"total":{total},"completed":{completed},"pending":{pending}}}'

    @gl.public.view
    def get_next_id(self, addr: Address) -> int:
        """Return the next task ID (= total tasks ever created)."""
        return self._get_int(self._key(addr, "next_id"))
