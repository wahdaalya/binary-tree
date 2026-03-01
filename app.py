import streamlit as st
from dataclasses import dataclass
from typing import Optional, List


# =========================
#  Binary Search Tree (BST)
# =========================
@dataclass
class Node:
    val: int
    left: Optional["Node"] = None
    right: Optional["Node"] = None


class BinaryTree:
    def __init__(self):
        self.root: Optional[Node] = None

    def insert(self, val: int) -> None:
        self.root = self._insert(self.root, val)

    def _insert(self, node: Optional[Node], val: int) -> Node:
        if node is None:
            return Node(val)
        if val < node.val:
            node.left = self._insert(node.left, val)
        elif val > node.val:
            node.right = self._insert(node.right, val)
        # kalau sama, skip (biar tidak duplicate)
        return node

    def delete(self, val: int) -> None:
        self.root = self._delete(self.root, val)

    def _delete(self, node: Optional[Node], val: int) -> Optional[Node]:
        if node is None:
            return None
        if val < node.val:
            node.left = self._delete(node.left, val)
        elif val > node.val:
            node.right = self._delete(node.right, val)
        else:
            # ketemu
            if node.left is None:
                return node.right
            if node.right is None:
                return node.left

            # 2 anak: ambil successor (min kanan)
            succ = self._min_node(node.right)
            node.val = succ.val
            node.right = self._delete(node.right, succ.val)
        return node

    def _min_node(self, node: Node) -> Node:
        cur = node
        while cur.left is not None:
            cur = cur.left
        return cur

    # Traversals
    def inorder(self) -> List[int]:
        res: List[int] = []
        self._inorder(self.root, res)
        return res

    def _inorder(self, node: Optional[Node], res: List[int]) -> None:
        if node:
            self._inorder(node.left, res)
            res.append(node.val)
            self._inorder(node.right, res)

    def preorder(self) -> List[int]:
        res: List[int] = []
        self._preorder(self.root, res)
        return res

    def _preorder(self, node: Optional[Node], res: List[int]) -> None:
        if node:
            res.append(node.val)
            self._preorder(node.left, res)
            self._preorder(node.right, res)

    def postorder(self) -> List[int]:
        res: List[int] = []
        self._postorder(self.root, res)
        return res

    def _postorder(self, node: Optional[Node], res: List[int]) -> None:
        if node:
            self._postorder(node.left, res)
            self._postorder(node.right, res)
            res.append(node.val)


# =========================
#  Graphviz Renderer
# =========================
def to_dot(root: Optional[Node]) -> str:
    """
    Bikin Graphviz DOT biar tree bisa divisualisasi di Streamlit.
    """
    lines = ["digraph BST {", "node [shape=circle, style=filled, fillcolor=\"#efe4d2\", color=\"#2b1d14\", fontname=\"Arial\", fontcolor=\"#2b1d14\"];",
             "edge [color=\"#8b5e3c\"];",
             "bgcolor=\"transparent\";"]
    if root is None:
        lines.append("empty [label=\"(kosong)\", shape=box, fillcolor=\"#f7f1e5\"];")
        lines.append("}")
        return "\n".join(lines)

    # BFS build nodes + edges, add null placeholders for nicer layout
    counter = 0

    def walk(node: Optional[Node]) -> str:
        nonlocal counter
        if node is None:
            counter += 1
            null_id = f"null{counter}"
            lines.append(f'{null_id} [label="", shape=point, width=0.15, color="#c08a5a"];')
            return null_id

        nid = f"n{node.val}_{counter}"
        lines.append(f'{nid} [label="{node.val}"];')

        left_id = walk(node.left)
        right_id = walk(node.right)

        if node.left is not None:
            lines.append(f"{nid} -> {left_id};")
        else:
            lines.append(f"{nid} -> {left_id} [style=dashed, color=\"#c08a5a\"];")

        if node.right is not None:
            lines.append(f"{nid} -> {right_id};")
        else:
            lines.append(f"{nid} -> {right_id} [style=dashed, color=\"#c08a5a\"];")

        return nid

    walk(root)
    lines.append("}")
    return "\n".join(lines)


# =========================
#  Streamlit UI
# =========================
st.set_page_config(page_title="Visualisasi Pohon Biner", page_icon="🌳", layout="wide")

# init session tree
if "tree" not in st.session_state:
    st.session_state.tree = BinaryTree()

tree: BinaryTree = st.session_state.tree

# Header
st.markdown(
    """
    <div style="padding:14px 18px; border-radius:18px; background:rgba(255,255,255,.22);
                border:1px solid rgba(43,29,20,.14); margin-bottom:14px;">
      <h1 style="margin:0; color:#2b1d14;">🌳 Visualisasi Pohon Biner (BST)</h1>
      <p style="margin:6px 0 0; color:rgba(43,29,20,.75);">
        Insert • Delete • Inorder • Preorder • Postorder — dibuat oleh <b>wahda.web</b>
      </p>
    </div>
    """,
    unsafe_allow_html=True,
)

colL, colR = st.columns([1, 1.6], gap="large")

with colL:
    st.subheader("Kontrol")
    with st.form("controls", clear_on_submit=False):
        val = st.number_input("Masukkan angka", step=1, value=10)
        action = st.radio("Aksi", ["Insert", "Delete"], horizontal=True)
        submitted = st.form_submit_button("Jalankan")

    if submitted:
        try:
            v = int(val)
            if action == "Insert":
                tree.insert(v)
                st.success(f"Berhasil insert: {v}")
            else:
                tree.delete(v)
                st.success(f"Berhasil delete (jika ada): {v}")
        except Exception as e:
            st.error(f"Error: {e}")

    st.divider()

    st.subheader("Traversal")
    tcol1, tcol2, tcol3 = st.columns(3)
    if tcol1.button("Inorder"):
        st.session_state.last_trav = ("Inorder", tree.inorder())
    if tcol2.button("Preorder"):
        st.session_state.last_trav = ("Preorder", tree.preorder())
    if tcol3.button("Postorder"):
        st.session_state.last_trav = ("Postorder", tree.postorder())

    if "last_trav" in st.session_state:
        name, arr = st.session_state.last_trav
        st.info(f"{name}: {arr}")

    st.divider()

    c1, c2 = st.columns(2)
    if c1.button("Reset Tree"):
        st.session_state.tree = BinaryTree()
        st.session_state.pop("last_trav", None)
        st.success("Tree di-reset.")
    if c2.button("Contoh Data"):
        st.session_state.tree = BinaryTree()
        for x in [50, 30, 70, 20, 40, 60, 80]:
            st.session_state.tree.insert(x)
        tree = st.session_state.tree
        st.success("Contoh data dimasukkan: 50,30,70,20,40,60,80")

with colR:
    st.subheader("Visualisasi")
    dot = to_dot(tree.root)
    st.graphviz_chart(dot, use_container_width=True)

    st.caption("Catatan: Ini BST (kiri < root < kanan). Data disimpan selama sesi berjalan (session state).")