# GenTask — Decentralized Todo App on GenLayer

A fully on-chain personal task manager built with a GenLayer Intelligent Contract + vanilla React frontend.

---

## Project Structure

```
genlayer-todo/
├── contracts/
│   └── todo_contract.py     ← GenLayer smart contract
└── frontend/
    └── index.html           ← React SPA (single file, no build step)
```

---

## Step 1 — Deploy the Contract

1. Open [GenLayer Studio](https://studio.genlayer.com)
2. Create a new contract and paste the contents of `contracts/todo_contract.py`
3. Click **Deploy**
4. Copy the deployed **contract address** (e.g. `0xAbc123...`)

---

## Step 2 — Configure the Frontend

Open `frontend/index.html` and update the `CONFIG` block near the top:

```js
const CONFIG = {
  CONTRACT_ADDRESS: "0xYOUR_DEPLOYED_CONTRACT_ADDRESS",  // ← paste here
  GENLAYER_RPC:     "https://studio.genlayer.com/api",
  CHAIN_ID:         61999,
};
```

---

## Step 3 — Run the Frontend

No build tools needed. Just open `index.html` in your browser:

```bash
# Option A: directly open the file
open frontend/index.html

# Option B: serve locally (avoids CORS issues)
npx serve frontend
# or
python3 -m http.server 3000 --directory frontend
```

---

## Step 4 — Connect MetaMask

1. Install [MetaMask](https://metamask.io) browser extension
2. Add GenLayer testnet to MetaMask:
   - **Network Name**: GenLayer Testnet
   - **RPC URL**: `https://studio.genlayer.com/api`
   - **Chain ID**: `61999`
   - **Currency Symbol**: `GL`
3. Click **CONNECT WALLET** in the app

---

## Contract Methods Reference

| Method | Type | Description |
|--------|------|-------------|
| `add_task(title)` | write | Create a new task, returns task ID |
| `edit_task(id, title)` | write | Update task title |
| `complete_task(id)` | write | Mark task as done |
| `uncomplete_task(id)` | write | Revert task to pending |
| `delete_task(id)` | write | Permanently remove task |
| `get_task(addr, id)` | view | Fetch single task as JSON |
| `get_stats(addr)` | view | `{total, completed, pending}` |
| `get_next_id(addr)` | view | Next task ID / count ever created |

---

## Features

- ✅ Wallet-based authentication (MetaMask)
- ✅ Per-user isolated task storage on-chain
- ✅ Add, edit, complete, uncomplete, delete tasks
- ✅ Task stats (total / completed / pending)
- ✅ Completion progress bar
- ✅ Filter by All / Active / Completed
- ✅ Loading skeletons + TX status banner
- ✅ Toast notifications
- ✅ Demo mode (no wallet required to preview)
- ✅ Responsive (mobile + desktop)
- ✅ Dark cyberpunk glassmorphism UI

---

## Demo Mode

If you open the app without MetaMask or before deploying the contract, it automatically enters **Demo Mode** with sample tasks so you can preview the UI immediately.
